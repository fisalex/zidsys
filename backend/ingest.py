"""ZIDSYS automated content ingestion pipeline.
RSS/API fetch -> dedupe -> AI classify + original summary (Gemini 3 Flash) -> store.
Safeguards: request timeouts, per-source & per-entry error isolation, duplicate
prevention, source attribution preserved, never stores full source content."""
import os
import re
import json
import socket
import asyncio
import hashlib
import logging
from datetime import datetime, timezone

import feedparser
from emergentintegrations.llm.chat import LlmChat, UserMessage

logger = logging.getLogger("zidsys.ingest")

MODEL_PROVIDER = "gemini"
MODEL_NAME = "gemini-3-flash-preview"
MAX_ENTRIES_PER_SOURCE = 4      # rate/cost safeguard
FEED_TIMEOUT = 15               # seconds
EXCERPT_LIMIT = 600             # only a short excerpt is ever sent to the model

_running = False  # simple in-process lock to avoid overlapping runs


def slugify(text: str) -> str:
    text = re.sub(r"[^a-z0-9\s-]", "", (text or "").lower()).strip()
    return re.sub(r"\s+", "-", text)[:80] or "article"


def _hash(title: str) -> str:
    return hashlib.md5((title or "").strip().lower().encode()).hexdigest()


def _clean_html(raw: str) -> str:
    if not raw:
        return ""
    text = re.sub(r"<[^>]+>", " ", raw)
    text = re.sub(r"\s+", " ", text).strip()
    return text[:EXCERPT_LIMIT]


def _parse_feed(url: str):
    socket.setdefaulttimeout(FEED_TIMEOUT)
    return feedparser.parse(url, agent="ZIDSYS/1.0 (+https://zidsys.me; science aggregation)")


def _extract_json(text: str) -> dict:
    if not text:
        raise ValueError("empty response")
    t = text.strip()
    if "```" in t:
        t = re.sub(r"```(?:json)?", "", t).strip("` \n")
    start, end = t.find("{"), t.rfind("}")
    if start == -1 or end == -1:
        raise ValueError("no json object in response")
    return json.loads(t[start:end + 1])


async def classify_and_summarize(title: str, excerpt: str, source_name: str, categories: list) -> dict:
    key = os.environ["EMERGENT_LLM_KEY"]
    cat_list = ", ".join(f'{c["slug"]} ({c["name"]})' for c in categories)
    valid_slugs = {c["slug"] for c in categories}

    system = (
        "You are ZIDSYS's senior science editor. You write ORIGINAL, concise summaries in your "
        "own words and NEVER copy or paraphrase source text closely. You never fabricate specific "
        "claims beyond what the title/excerpt support. Output STRICT JSON only, no prose, no code fences."
    )
    prompt = f"""A science/technology item was published by {source_name}.
Title: {title}
Short source excerpt (may be brief or empty): {excerpt or "(none)"}

Produce an ORIGINAL editorial summary. Do not copy the excerpt wording.
Choose the single best category slug from: {cat_list}

Return ONLY a JSON object with these keys:
- category_slug: string (one of the slugs above)
- topics: array of 1-4 short Title Case tags
- tldr: one sentence
- what_happened: 2-3 sentences
- why_it_matters: 2-3 sentences
- the_science: 2-3 sentences, technically credible but accessible
- what_comes_next: 2-3 sentences
- limitations: 2-3 sentences (uncertainties / caveats)
- reading_time: integer minutes between 2 and 8"""

    chat = LlmChat(
        api_key=key,
        session_id=f"ingest-{_hash(title)[:10]}",
        system_message=system,
    ).with_model(MODEL_PROVIDER, MODEL_NAME)

    resp = await chat.send_message(UserMessage(text=prompt))
    data = _extract_json(resp if isinstance(resp, str) else str(resp))

    if data.get("category_slug") not in valid_slugs:
        data["category_slug"] = None  # caller will fall back
    try:
        data["reading_time"] = max(2, min(8, int(data.get("reading_time", 4))))
    except (TypeError, ValueError):
        data["reading_time"] = 4
    if not isinstance(data.get("topics"), list):
        data["topics"] = []
    data["topics"] = [str(t)[:40] for t in data["topics"][:4]]
    return data


async def _ingest_source(db, source, categories, cat_by_name, run):
    url = source.get("rss_url")
    if not url:
        return
    try:
        feed = await asyncio.to_thread(_parse_feed, url)
    except Exception as e:
        run["errors"].append(f"{source['name']}: feed fetch failed ({type(e).__name__})")
        await db.sources.update_one({"id": source["id"]}, {"$set": {"last_error": str(e)[:200]}})
        return

    entries = getattr(feed, "entries", []) or []
    if not entries:
        run["errors"].append(f"{source['name']}: no entries / unreachable")

    now_iso = datetime.now(timezone.utc).isoformat()
    await db.sources.update_one({"id": source["id"]}, {"$set": {"last_checked": now_iso, "last_error": ""}})

    for entry in entries[:MAX_ENTRIES_PER_SOURCE]:
        title = (entry.get("title") or "").strip()
        link = (entry.get("link") or "").strip()
        if not title or not link:
            continue
        run["fetched"] += 1
        h = _hash(title)

        exists = await db.articles.find_one({"$or": [{"source_url": link}, {"dedupe_hash": h}]})
        if exists:
            run["skipped"] += 1
            continue

        excerpt = _clean_html(entry.get("summary") or entry.get("description") or "")
        try:
            ai = await classify_and_summarize(title, excerpt, source["name"], categories)
        except Exception as e:
            run["errors"].append(f"{source['name']}: AI failed for '{title[:40]}' ({type(e).__name__})")
            continue

        cat_slug = ai.get("category_slug")
        if not cat_slug:
            fallback = cat_by_name.get(source.get("category", ""))
            cat_slug = fallback["slug"] if fallback else categories[0]["slug"]
        cat = next((c for c in categories if c["slug"] == cat_slug), categories[0])

        pub = now_iso
        if getattr(entry, "published_parsed", None):
            try:
                pub = datetime(*entry.published_parsed[:6], tzinfo=timezone.utc).isoformat()
            except Exception:
                pub = now_iso

        slug = slugify(title)
        if await db.articles.find_one({"slug": slug}):
            slug = f"{slug}-{h[:6]}"

        status = "published" if source.get("auto_publish") else "pending"
        doc = {
            "id": slug, "slug": slug, "title": title,
            "subtitle": ai.get("tldr", ""), "summary": ai.get("tldr", ""), "tldr": ai.get("tldr", ""),
            "content": {
                "what_happened": ai.get("what_happened", ""),
                "why_it_matters": ai.get("why_it_matters", ""),
                "the_science": ai.get("the_science", ""),
                "what_comes_next": ai.get("what_comes_next", ""),
                "limitations": ai.get("limitations", ""),
            },
            "category_slug": cat["slug"], "category_name": cat["name"],
            "source_name": source["name"], "source_url": link,
            "image_url": source.get("default_image", "https://images.unsplash.com/photo-1451187580459-43490279c0fa?w=1600&q=80"),
            "authors": [], "topics": ai.get("topics", []),
            "published_at": pub, "discovered_at": now_iso,
            "reading_time": ai.get("reading_time", 4),
            "relevance_score": 70, "scientific_importance": 60, "novelty_score": 55, "trend_score": 50,
            "status": status, "is_featured": False, "is_explained": False,
            "is_demo": False, "auto_ingested": True, "dedupe_hash": h,
            "created_at": now_iso, "updated_at": now_iso,
        }
        await db.articles.insert_one(doc)
        run["created"] += 1
        await asyncio.sleep(0.4)  # gentle pacing between AI calls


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
        sources = await db.sources.find(
            {"active": True, "rss_url": {"$nin": ["", None]}}, {"_id": 0}).to_list(200)
        for s in sources:
            run["sources_processed"] += 1
            try:
                await _ingest_source(db, s, categories, cat_by_name, run)
            except Exception as e:
                run["errors"].append(f"{s.get('name')}: {type(e).__name__}: {e}")
    finally:
        run["finished_at"] = datetime.now(timezone.utc).isoformat()
        run["error_count"] = len(run["errors"])
        try:
            await db.ingestion_runs.insert_one({**run})
            run.pop("_id", None)
        except Exception:
            pass
        _running = False
    logger.info("Ingestion run complete: %s", {k: run[k] for k in ("created", "skipped", "fetched", "error_count")})
    return run
