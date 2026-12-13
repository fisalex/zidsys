"""ZIDSYS automated content ingestion pipeline.
Sources: RSS/Atom feeds (incl. arXiv API Atom) and the PubMed E-utilities API.
Flow: fetch -> dedupe -> AI classify + original summary (Gemini 3 Flash) -> store -> recompute trends.
Safeguards: request timeouts, per-source & per-entry error isolation, duplicate
prevention, source attribution preserved, never stores full source articles."""
import os
import re
import json
import socket
import asyncio
import hashlib
import logging
from datetime import datetime, timezone

import requests
import feedparser
from emergentintegrations.llm.chat import LlmChat, UserMessage

from trends import recompute_trends
from image_library import TAGS, smart_image

logger = logging.getLogger("zidsys.ingest")

MODEL_PROVIDER = "gemini"
MODEL_NAME = "gemini-3-flash-preview"
MAX_ENTRIES_PER_SOURCE = 4
FEED_TIMEOUT = 15
EXCERPT_LIMIT = 600
UA = "ZIDSYS/1.0 (+https://zidsys.me; responsible science aggregation)"

_running = False


def slugify(text: str) -> str:
    text = re.sub(r"[^a-z0-9\s-]", "", (text or "").lower()).strip()
    return re.sub(r"\s+", "-", text)[:80] or "article"


def _hash(title: str) -> str:
    return hashlib.md5((title or "").strip().lower().encode()).hexdigest()


def _clean(raw: str) -> str:
    if not raw:
        return ""
    text = re.sub(r"<[^>]+>", " ", raw)
    return re.sub(r"\s+", " ", text).strip()[:EXCERPT_LIMIT]


def _extract_json(text: str) -> dict:
    if not text:
        raise ValueError("empty response")
    t = text.strip()
    if "```" in t:
        t = re.sub(r"```(?:json)?", "", t).strip("` \n")
    start, end = t.find("{"), t.rfind("}")
    if start == -1 or end == -1:
        raise ValueError("no json object")
    return json.loads(t[start:end + 1])


# ---------- Source fetchers (return normalized entry dicts) ----------
def _fetch_rss(url: str) -> list:
    socket.setdefaulttimeout(FEED_TIMEOUT)
    feed = feedparser.parse(url, agent=UA)
    out = []
    for e in (getattr(feed, "entries", []) or [])[:MAX_ENTRIES_PER_SOURCE]:
        out.append({
            "title": (e.get("title") or "").strip(),
            "link": (e.get("link") or "").strip(),
            "summary": e.get("summary") or e.get("description") or "",
            "published_parsed": getattr(e, "published_parsed", None),
        })
    return out


def _fetch_pubmed(source: dict) -> list:
    base = source.get("api_url") or "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
    term = source.get("query") or "science"
    headers = {"User-Agent": UA}
    es = requests.get(base + "esearch.fcgi", headers=headers, timeout=FEED_TIMEOUT, params={
        "db": "pubmed", "term": term, "retmax": MAX_ENTRIES_PER_SOURCE,
        "sort": "date", "retmode": "json",
    })
    ids = es.json().get("esearchresult", {}).get("idlist", [])
    if not ids:
        return []
    su = requests.get(base + "esummary.fcgi", headers=headers, timeout=FEED_TIMEOUT, params={
        "db": "pubmed", "id": ",".join(ids), "retmode": "json",
    })
    res = su.json().get("result", {})
    out = []
    for pid in ids:
        item = res.get(pid)
        if not item:
            continue
        title = (item.get("title") or "").strip().rstrip(".")
        journal = item.get("fulljournalname") or item.get("source") or ""
        if not title:
            continue
        out.append({
            "title": title,
            "link": f"https://pubmed.ncbi.nlm.nih.gov/{pid}/",
            "summary": f"Peer-reviewed article in {journal}." if journal else "",
            "published_parsed": None,
        })
    return out


async def _get_entries(source: dict) -> list:
    kind = source.get("kind", "rss")
    if kind == "pubmed":
        return await asyncio.to_thread(_fetch_pubmed, source)
    if source.get("rss_url"):
        return await asyncio.to_thread(_fetch_rss, source["rss_url"])
    return []


async def classify_and_summarize(title, excerpt, source_name, categories):
    key = os.environ["EMERGENT_LLM_KEY"]
    cat_list = ", ".join(f'{c["slug"]} ({c["name"]})' for c in categories)
    valid = {c["slug"] for c in categories}
    system = (
        "You are ZIDSYS's senior science editor. You write ORIGINAL, concise summaries in your "
        "own words and NEVER copy or closely paraphrase source text. Never fabricate specifics "
        "beyond what the title/excerpt support. Output STRICT JSON only, no prose, no code fences."
    )
    prompt = f"""A science/technology item was published by {source_name}.
Title: {title}
Short source excerpt (may be brief or empty): {excerpt or "(none)"}

Write an ORIGINAL editorial summary (do not copy the excerpt wording).
Choose the single best category slug from: {cat_list}

Return ONLY JSON with keys:
- category_slug (one slug above)
- topics (array of 1-4 short Title Case tags)
- tldr (one sentence)
- what_happened, why_it_matters, the_science, what_comes_next, limitations (2-3 sentences each; accessible but technically credible)
- reading_time (integer 2-8)
- image_tag (the single best-fitting visual theme from: {", ".join(TAGS)})"""
    chat = LlmChat(api_key=key, session_id=f"ingest-{_hash(title)[:10]}", system_message=system).with_model(MODEL_PROVIDER, MODEL_NAME)
    resp = await chat.send_message(UserMessage(text=prompt))
    data = _extract_json(resp if isinstance(resp, str) else str(resp))
    if data.get("category_slug") not in valid:
        data["category_slug"] = None
    try:
        data["reading_time"] = max(2, min(8, int(data.get("reading_time", 4))))
    except (TypeError, ValueError):
        data["reading_time"] = 4
    data["topics"] = [str(t)[:40] for t in (data.get("topics") or [])][:4]
    return data


async def _ingest_source(db, source, categories, cat_by_name, run):
    try:
        entries = await _get_entries(source)
    except Exception as e:
        run["errors"].append(f"{source['name']}: fetch failed ({type(e).__name__})")
        await db.sources.update_one({"id": source["id"]}, {"$set": {"last_error": str(e)[:200]}})
        return

    now_iso = datetime.now(timezone.utc).isoformat()
    await db.sources.update_one({"id": source["id"]}, {"$set": {"last_checked": now_iso, "last_error": ""}})
    if not entries:
        run["errors"].append(f"{source['name']}: no entries")
        return

    for entry in entries:
        title, link = entry["title"], entry["link"]
        if not title or not link:
            continue
        run["fetched"] += 1
        h = _hash(title)
        if await db.articles.find_one({"$or": [{"source_url": link}, {"dedupe_hash": h}]}):
            run["skipped"] += 1
            continue

        excerpt = _clean(entry.get("summary", ""))
        try:
            ai = await classify_and_summarize(title, excerpt, source["name"], categories)
        except Exception as e:
            run["errors"].append(f"{source['name']}: AI failed '{title[:35]}' ({type(e).__name__})")
            continue

        cat_slug = ai.get("category_slug")
        if not cat_slug:
            fb = cat_by_name.get(source.get("category", ""))
            cat_slug = fb["slug"] if fb else categories[0]["slug"]
        cat = next((c for c in categories if c["slug"] == cat_slug), categories[0])

        pub = now_iso
        if entry.get("published_parsed"):
            try:
                pub = datetime(*entry["published_parsed"][:6], tzinfo=timezone.utc).isoformat()
            except Exception:
                pub = now_iso

        slug = slugify(title)
        if await db.articles.find_one({"slug": slug}):
            slug = f"{slug}-{h[:6]}"

        status = "published" if source.get("auto_publish") else "pending"
        image_tag, image_url = await smart_image(db, cat["slug"], title, ai.get("topics"), ai.get("image_tag"))
        await db.articles.insert_one({
            "id": slug, "slug": slug, "title": title,
            "subtitle": ai.get("tldr", ""), "summary": ai.get("tldr", ""), "tldr": ai.get("tldr", ""),
            "content": {
                "what_happened": ai.get("what_happened", ""), "why_it_matters": ai.get("why_it_matters", ""),
                "the_science": ai.get("the_science", ""), "what_comes_next": ai.get("what_comes_next", ""),
                "limitations": ai.get("limitations", ""),
            },
            "category_slug": cat["slug"], "category_name": cat["name"],
            "source_name": source["name"], "source_url": link,
            "image_url": image_url, "image_tag": image_tag,
            "authors": [], "topics": ai.get("topics", []),
            "published_at": pub, "discovered_at": now_iso, "reading_time": ai.get("reading_time", 4),
            "relevance_score": 70, "scientific_importance": 60, "novelty_score": 55, "trend_score": 50,
            "status": status, "is_featured": False, "is_explained": False,
            "is_demo": False, "auto_ingested": True, "dedupe_hash": h,
            "created_at": now_iso, "updated_at": now_iso,
        })
        run["created"] += 1
        await asyncio.sleep(0.4)


async def run_ingestion(db, trigger="manual"):
    global _running
    if _running:
        return {"status": "already_running"}
    _running = True
    started = datetime.now(timezone.utc)
    run = {"id": f"run-{int(started.timestamp())}", "trigger": trigger,
           "started_at": started.isoformat(), "fetched": 0, "created": 0,
           "skipped": 0, "errors": [], "sources_processed": 0}
    try:
        categories = await db.categories.find({}, {"_id": 0}).sort("order", 1).to_list(100)
        if not categories:
            run["errors"].append("no categories configured")
            return run
        cat_by_name = {c["name"]: c for c in categories}
        sources = await db.sources.find({"active": True}, {"_id": 0}).to_list(200)
        for s in sources:
            if s.get("kind") != "pubmed" and not s.get("rss_url"):
                continue  # prepared-but-inactive feed
            run["sources_processed"] += 1
            try:
                await _ingest_source(db, s, categories, cat_by_name, run)
            except Exception as e:
                run["errors"].append(f"{s.get('name')}: {type(e).__name__}: {e}")
        try:
            await recompute_trends(db)
        except Exception as e:
            run["errors"].append(f"trend recompute failed: {type(e).__name__}")
    finally:
        run["finished_at"] = datetime.now(timezone.utc).isoformat()
        run["error_count"] = len(run["errors"])
        try:
            await db.ingestion_runs.insert_one({**run})
            run.pop("_id", None)
        except Exception:
            pass
        _running = False
    logger.info("Ingestion complete: %s", {k: run[k] for k in ("created", "skipped", "fetched", "error_count")})
    return run
