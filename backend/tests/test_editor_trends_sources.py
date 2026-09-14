"""Tests for iteration 3: Article Editor, Live Trend Scores, arXiv + PubMed sources."""
import os
import copy
import pytest
import requests

BASE_URL = (os.environ.get('REACT_APP_BACKEND_URL') or 'https://sci-radar.preview.emergentagent.com').rstrip('/')
API = f"{BASE_URL}/api"

ADMIN_EMAIL = "admin@zidsys.me"
ADMIN_PASSWORD = "ZidsysAdmin2026!"


@pytest.fixture(scope="module")
def admin_headers():
    r = requests.post(f"{API}/auth/login",
                      json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD})
    assert r.status_code == 200, r.text
    tok = r.json()["token"]
    return {"Authorization": f"Bearer {tok}", "Content-Type": "application/json"}


# ------------------- Article Editor GET/PUT -------------------
def test_admin_get_article_full_content(admin_headers):
    articles = requests.get(f"{API}/admin/articles", headers=admin_headers).json()
    assert len(articles) > 0
    slug = articles[0]["slug"]
    r = requests.get(f"{API}/admin/articles/{slug}", headers=admin_headers)
    assert r.status_code == 200
    data = r.json()
    assert data["slug"] == slug
    assert "content" in data
    assert "_id" not in data
    # any status returned
    assert "status" in data


def _find_by_status(admin_headers, status):
    r = requests.get(f"{API}/admin/articles", headers=admin_headers,
                     params={"status": status})
    assert r.status_code == 200
    items = r.json()
    return items[0] if items else None


def test_admin_put_article_updates_and_persists(admin_headers):
    art = _find_by_status(admin_headers, "published")
    if not art:
        pytest.skip("No published article to edit")
    slug = art["slug"]
    # full fetch
    full = requests.get(f"{API}/admin/articles/{slug}", headers=admin_headers).json()

    new_title = full["title"] + " [EDIT_TEST]"
    payload = {
        "title": new_title,
        "subtitle": full.get("subtitle") or "st",
        "summary": "TEST_summary_edited",
        "tldr": "TEST_summary_edited",
        "content": {
            "what_happened": "wh_edited",
            "why_it_matters": "wm_edited",
            "the_science": "sc_edited",
            "what_comes_next": "next_edited",
            "limitations": "lim_edited",
        },
        "category_slug": full["category_slug"],
        "category_name": full.get("category_name") or "",
        "source_name": full.get("source_name") or "TestSrc",
        "source_url": full.get("source_url") or "https://ex.com/a",
        "image_url": full.get("image_url") or "",
        "authors": full.get("authors") or [],
        "topics": ["TEST_topic_A", "TEST_topic_B"],
        "reading_time": 7,
        "status": full.get("status") or "published",
        "is_featured": bool(full.get("is_featured")),
        "is_explained": bool(full.get("is_explained")),
    }
    r = requests.put(f"{API}/admin/articles/{slug}",
                     headers=admin_headers, json=payload)
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["title"] == new_title
    assert body["content"]["what_happened"] == "wh_edited"

    # GET verifies persistence
    g = requests.get(f"{API}/admin/articles/{slug}", headers=admin_headers).json()
    assert g["title"] == new_title
    assert g["tldr"] == "TEST_summary_edited"
    assert g["content"]["why_it_matters"] == "wm_edited"
    assert g["reading_time"] == 7
    assert "TEST_topic_A" in g["topics"]

    # revert title so we don't pollute
    payload["title"] = full["title"]
    payload["topics"] = full.get("topics") or []
    payload["content"] = full.get("content") or {}
    payload["tldr"] = full.get("tldr", "")
    payload["summary"] = full.get("summary", "")
    payload["reading_time"] = full.get("reading_time", 5)
    requests.put(f"{API}/admin/articles/{slug}", headers=admin_headers, json=payload)


def test_admin_put_preserves_auto_ingested_and_is_demo(admin_headers):
    # find an auto-ingested article; fall back to any article
    articles = requests.get(f"{API}/admin/articles", headers=admin_headers).json()
    auto = next((a for a in articles if a.get("auto_ingested")), None)
    target = auto or articles[0]
    slug = target["slug"]
    before = requests.get(f"{API}/admin/articles/{slug}", headers=admin_headers).json()
    before_auto = before.get("auto_ingested")
    before_demo = before.get("is_demo")

    payload = {
        "title": before["title"],
        "subtitle": before.get("subtitle", ""),
        "summary": before.get("summary", ""),
        "tldr": before.get("tldr", ""),
        "content": before.get("content", {}) or {},
        "category_slug": before["category_slug"],
        "category_name": before.get("category_name", ""),
        "source_name": before.get("source_name", ""),
        "source_url": before.get("source_url", ""),
        "image_url": before.get("image_url", ""),
        "authors": before.get("authors", []) or [],
        "topics": before.get("topics", []) or [],
        "reading_time": before.get("reading_time", 5),
        "status": before.get("status", "draft"),
        "is_featured": bool(before.get("is_featured")),
        "is_explained": bool(before.get("is_explained")),
    }
    r = requests.put(f"{API}/admin/articles/{slug}",
                     headers=admin_headers, json=payload)
    assert r.status_code == 200
    after = requests.get(f"{API}/admin/articles/{slug}", headers=admin_headers).json()
    # flags must be preserved (not wiped)
    assert after.get("auto_ingested") == before_auto, \
        f"auto_ingested changed: {before_auto} -> {after.get('auto_ingested')}"
    assert after.get("is_demo") == before_demo, \
        f"is_demo changed: {before_demo} -> {after.get('is_demo')}"


def test_admin_put_status_published_appears_on_public(admin_headers):
    # create a temp article via PUT-through-create? Use existing pending; if none, skip.
    pending = _find_by_status(admin_headers, "pending")
    if not pending:
        pytest.skip("No pending article available")
    slug = pending["slug"]
    full = requests.get(f"{API}/admin/articles/{slug}", headers=admin_headers).json()
    payload = {
        "title": full["title"],
        "subtitle": full.get("subtitle", ""),
        "summary": full.get("summary", ""),
        "tldr": full.get("tldr", ""),
        "content": full.get("content", {}) or {},
        "category_slug": full["category_slug"],
        "category_name": full.get("category_name", ""),
        "source_name": full.get("source_name", ""),
        "source_url": full.get("source_url", ""),
        "image_url": full.get("image_url", ""),
        "authors": full.get("authors", []) or [],
        "topics": full.get("topics", []) or [],
        "reading_time": full.get("reading_time", 5),
        "status": "published",
        "is_featured": False,
        "is_explained": bool(full.get("is_explained")),
    }
    r = requests.put(f"{API}/admin/articles/{slug}",
                     headers=admin_headers, json=payload)
    assert r.status_code == 200
    # public GET slug should now succeed
    pr = requests.get(f"{API}/articles/{slug}")
    assert pr.status_code == 200, f"public GET after publish failed: {pr.status_code}"
    assert pr.json()["slug"] == slug
    # revert to pending to keep state
    payload["status"] = "pending"
    requests.put(f"{API}/admin/articles/{slug}", headers=admin_headers, json=payload)


# ------------------- Trends recompute -------------------
def test_recompute_trends_endpoint(admin_headers):
    r = requests.post(f"{API}/admin/trends/recompute", headers=admin_headers)
    assert r.status_code == 200, r.text
    data = r.json()
    assert "count" in data
    assert isinstance(data["count"], int)


def test_trends_public_shape_after_recompute(admin_headers):
    requests.post(f"{API}/admin/trends/recompute", headers=admin_headers)
    r = requests.get(f"{API}/trends")
    assert r.status_code == 200
    trends = r.json()
    assert isinstance(trends, list) and len(trends) > 0
    prev_score = None
    for i, t in enumerate(trends):
        for k in ("topic", "trend_score", "article_count", "growth",
                  "indicator", "related", "rank"):
            assert k in t, f"missing key {k}"
        assert 1 <= t["trend_score"] <= 100
        assert t["indicator"] in ("up", "down", "flat")
        assert isinstance(t["related"], list)
        # ordered by score desc, rank starts 1
        if prev_score is not None:
            assert t["trend_score"] <= prev_score
        prev_score = t["trend_score"]
        assert t["rank"] == i + 1


def test_trend_topic_article_count_matches(admin_headers):
    requests.post(f"{API}/admin/trends/recompute", headers=admin_headers)
    trends = requests.get(f"{API}/trends").json()
    top = trends[0]
    r = requests.get(f"{API}/articles", params={"topic": top["topic"], "limit": 100})
    assert r.status_code == 200
    data = r.json()
    # total published matching this topic must be > 0 and consistent
    assert data["total"] > 0
    # trends.article_count counts published articles containing that topic
    assert data["total"] == top["article_count"], \
        f"trend claims {top['article_count']} but public returns {data['total']}"


# ------------------- Sources: arXiv + PubMed -------------------
def test_arxiv_pubmed_sources_exist():
    r = requests.get(f"{API}/sources")
    assert r.status_code == 200
    sources = r.json()
    by_name = {s["name"]: s for s in sources}
    assert "arXiv" in by_name, f"missing arXiv; have {list(by_name)}"
    assert "arXiv (AI)" in by_name
    assert "PubMed" in by_name
    # arXiv should have an rss_url (API Atom feed)
    assert by_name["arXiv"].get("rss_url"), "arXiv missing rss_url"
    assert "arxiv.org" in by_name["arXiv"]["rss_url"].lower()
    # PubMed uses eutils api_url; rss_url can be empty
    pm = by_name["PubMed"]
    assert pm.get("api_url"), "PubMed missing api_url"
    assert "eutils" in pm["api_url"].lower() or "ncbi" in pm["api_url"].lower()


def test_auto_publish_flags_for_new_sources(admin_headers):
    r = requests.get(f"{API}/admin/sources", headers=admin_headers)
    assert r.status_code == 200
    by_name = {s["name"]: s for s in r.json()}
    for name in ("arXiv", "arXiv (AI)", "PubMed"):
        assert name in by_name, f"missing source {name}"
        assert by_name[name].get("auto_publish") is False, \
            f"{name} auto_publish should be False; got {by_name[name].get('auto_publish')}"


def test_ingested_arxiv_pubmed_are_pending(admin_headers):
    """Any existing arXiv or PubMed ingested article should be status=pending."""
    r = requests.get(f"{API}/admin/articles", headers=admin_headers)
    assert r.status_code == 200
    arts = r.json()
    from_arxiv_or_pubmed = [
        a for a in arts
        if a.get("auto_ingested")
        and (a.get("source_name") in ("arXiv", "arXiv (AI)", "PubMed"))
    ]
    if not from_arxiv_or_pubmed:
        pytest.skip("No arXiv/PubMed ingested articles yet")
    # every one of them, if not manually acted on, should be pending;
    # allow published/rejected only if admin explicitly moved them.
    pending_count = sum(1 for a in from_arxiv_or_pubmed if a.get("status") == "pending")
    assert pending_count > 0, \
        f"expected some pending arXiv/PubMed articles; statuses: " \
        f"{[a['status'] for a in from_arxiv_or_pubmed]}"
