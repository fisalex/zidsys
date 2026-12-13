"""Server-rendered HTML snapshots for crawlers (bots get full content without running JS)."""
import os
import json
from html import escape

SECTION_LABELS = [
    ("what_happened", "What Happened", "In Simple Terms"),
    ("why_it_matters", "Why It Matters", "Why It Matters"),
    ("the_science", "The Science", "The Technical Detail"),
    ("what_comes_next", "What Comes Next", "Current State of Knowledge"),
    ("limitations", "Limitations", "Open Questions"),
]
STATIC_PAGES = {
    "/latest": ("Latest", "The newest science and technology developments, summarised and sourced."),
    "/discoveries": ("Discoveries", "Breakthrough research findings explained with original context."),
    "/explained": ("Science Explained", "Complex science explained simply and technically."),
    "/trending": ("Science Radar", "Topics gaining momentum across ingested research."),
    "/topics": ("Topics", "Browse every topic tracked by ZIDSYS."),
    "/sources": ("Sources", "Credible publishers and research databases ZIDSYS monitors."),
    "/about": ("About", "ZIDSYS is a science and technology intelligence platform."),
    "/contact": ("Contact", "Get in touch with the ZIDSYS team."),
}
DEFAULT_DESC = "Discover what changed. Understand why. See what's next."
F = {"_id": 0}


def _site():
    return os.environ["SITE_URL"].rstrip("/")


def _path(a):
    return f"/explained/{a['slug']}" if a.get("is_explained") else f"/discoveries/{a['slug']}"


def _page(title, desc, path, body, jsonld, image=None, og_type="website"):
    site = _site()
    full = f"{title} — ZIDSYS" if title else "ZIDSYS — Science & Technology Intelligence"
    t, d, u = escape(full), escape(desc or DEFAULT_DESC), escape(site + path)
    img = f'<meta property="og:image" content="{escape(image)}"><meta name="twitter:image" content="{escape(image)}">' if image else ""
    ld = json.dumps(jsonld).replace("</", "<\\/")
    return (
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        f'<title>{t}</title><meta name="description" content="{d}"><link rel="canonical" href="{u}">'
        f'<meta property="og:site_name" content="ZIDSYS"><meta property="og:title" content="{t}">'
        f'<meta property="og:description" content="{d}"><meta property="og:type" content="{og_type}">'
        f'<meta property="og:url" content="{u}"><meta name="twitter:card" content="summary_large_image">'
        f'<meta name="twitter:title" content="{t}"><meta name="twitter:description" content="{d}">{img}'
        f'<script type="application/ld+json">{ld}</script></head><body>'
        f'<header><a href="{escape(site)}/">ZIDSYS</a> — <nav><a href="{escape(site)}/latest">Latest</a> '
        f'<a href="{escape(site)}/discoveries">Discoveries</a> <a href="{escape(site)}/explained">Explained</a> '
        f'<a href="{escape(site)}/trending">Trending</a> <a href="{escape(site)}/topics">Topics</a></nav></header>'
        f'<main>{body}</main><footer><p>ZIDSYS — {escape(DEFAULT_DESC)}</p></footer></body></html>'
    )


def _list(arts):
    site = _site()
    items = "".join(
        f'<li><a href="{escape(site + _path(a))}">{escape(a["title"])}</a> — '
        f'<span>{escape(a.get("category_name", ""))}</span><p>{escape(a.get("summary", ""))}</p></li>'
        for a in arts)
    return f"<ul>{items}</ul>"


async def _article(db, slug):
    a = await db.articles.find_one({"slug": slug, "status": "published"}, F)
    if not a:
        return None
    site, c, exp = _site(), a.get("content") or {}, a.get("is_explained")
    secs = "".join(
        f"<section><h2>{escape(alt if exp else lbl)}</h2><p>{escape(c[k])}</p></section>"
        for k, lbl, alt in SECTION_LABELS if c.get(k))
    topics = ", ".join(escape(t) for t in a.get("topics") or [])
    src = (f'<p>Original source: <a href="{escape(a["source_url"])}" rel="noopener">{escape(a.get("source_name", ""))}</a></p>'
           if a.get("source_url") else "")
    body = (f'<article><p>{escape(a.get("category_name", ""))}</p><h1>{escape(a["title"])}</h1>'
            f'<p>{escape(a.get("subtitle", ""))}</p><p>Published {escape(a.get("published_at", "")[:10])} · '
            f'{escape(a.get("source_name", ""))}</p>'
            f'<img src="{escape(a.get("image_url", ""))}" alt="{escape(a["title"])}">'
            f'<section><h2>TL;DR</h2><p>{escape(a.get("tldr", ""))}</p></section>{secs}'
            f'<p>Topics: {topics}</p>{src}</article>')
    url = site + _path(a)
    ld = [{
        "@context": "https://schema.org", "@type": "NewsArticle", "headline": a["title"][:110],
        "description": a.get("summary", ""), "image": [a.get("image_url")], "url": url,
        "mainEntityOfPage": url, "datePublished": a.get("published_at"),
        "dateModified": a.get("updated_at") or a.get("published_at"),
        "articleSection": a.get("category_name"), "keywords": ", ".join(a.get("topics") or []),
        "author": [{"@type": "Person", "name": n} for n in a.get("authors") or []] or {"@type": "Organization", "name": "ZIDSYS"},
        "publisher": {"@type": "Organization", "name": "ZIDSYS", "url": site},
        "isBasedOn": a.get("source_url") or None,
    }, {
        "@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": site + "/"},
            {"@type": "ListItem", "position": 2, "name": a.get("category_name", ""), "item": f"{site}/science/{a.get('category_slug')}"},
            {"@type": "ListItem", "position": 3, "name": a["title"], "item": url},
        ]}]
    return _page(a["title"], a.get("summary"), _path(a), body, ld, a.get("image_url"), "article")


async def render(db, path: str):
    """Return (status_code, html) for a public route, or None if the route isn't prerendered."""
    path = "/" + path.strip("/") if path.strip("/") else "/"
    site = _site()
    parts = path.strip("/").split("/")
    if len(parts) == 2 and parts[0] in ("discoveries", "explained"):
        html = await _article(db, parts[1])
        return (200, html) if html else (404, _page("Not found", None, path, "<h1>Article not found</h1>", {}))
    if len(parts) == 2 and parts[0] == "science":
        cat = await db.categories.find_one({"slug": parts[1]}, F)
        if not cat:
            return 404, _page("Not found", None, path, "<h1>Category not found</h1>", {})
        arts = await db.articles.find({"status": "published", "category_slug": cat["slug"]}, F).sort("published_at", -1).limit(30).to_list(30)
        body = f'<h1>{escape(cat["name"])}</h1><p>{escape(cat.get("description", ""))}</p>{_list(arts)}'
        ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": cat["name"],
              "description": cat.get("description", ""), "url": site + path}
        return 200, _page(cat["name"], cat.get("description"), path, body, ld)
    if path == "/":
        arts = await db.articles.find({"status": "published"}, F).sort("published_at", -1).limit(30).to_list(30)
        body = f"<h1>ZIDSYS — Science &amp; Technology Intelligence</h1><p>{escape(DEFAULT_DESC)}</p>{_list(arts)}"
        ld = [{"@context": "https://schema.org", "@type": "Organization", "name": "ZIDSYS", "url": site},
              {"@context": "https://schema.org", "@type": "WebSite", "name": "ZIDSYS", "url": site,
               "potentialAction": {"@type": "SearchAction", "target": site + "/search?q={search_term_string}",
                                   "query-input": "required name=search_term_string"}}]
        return 200, _page(None, DEFAULT_DESC, "/", body, ld)
    if path in STATIC_PAGES:
        title, desc = STATIC_PAGES[path]
        q = {"status": "published"}
        if path == "/explained":
            q["is_explained"] = True
        elif path in ("/latest", "/discoveries"):
            q["is_explained"] = False
        arts = await db.articles.find(q, F).sort("published_at", -1).limit(30).to_list(30)
        body = f"<h1>{escape(title)}</h1><p>{escape(desc)}</p>{_list(arts)}"
        return 200, _page(title, desc, path, body, {"@context": "https://schema.org", "@type": "WebPage", "name": title, "url": site + path})
    return None
