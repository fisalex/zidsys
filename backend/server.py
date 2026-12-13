from dotenv import load_dotenv
from pathlib import Path
import os

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

from fastapi import FastAPI, APIRouter, HTTPException, Request, Depends, Response, BackgroundTasks
from fastapi.responses import HTMLResponse
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import logging
from pydantic import BaseModel, EmailStr, Field
from typing import List, Optional
from datetime import datetime, timezone
import uuid
import re

from auth import (
    hash_password, verify_password, create_access_token,
    make_get_current_user, make_require_admin, seed_admin,
)
from seed_data import seed_content
from ingest import run_ingestion
from trends import recompute_trends
from image_library import backfill_images
from prerender import render as prerender_page
import emailer
from datetime import timedelta
import asyncio
from apscheduler.schedulers.asyncio import AsyncIOScheduler

scheduler = AsyncIOScheduler()

mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

app = FastAPI(title="ZIDSYS API")
api = APIRouter(prefix="/api")

get_current_user = make_get_current_user(db)
require_admin = make_require_admin(get_current_user)

PUBLIC_FIELDS = {"_id": 0}


# ------------------- Models -------------------
class LoginInput(BaseModel):
    email: EmailStr
    password: str


class NewsletterInput(BaseModel):
    email: EmailStr


class ContactInput(BaseModel):
    name: str
    email: EmailStr
    reason: str
    message: str
    company: Optional[str] = ""  # honeypot


class ArticleInput(BaseModel):
    title: str
    slug: Optional[str] = None
    subtitle: str = ""
    summary: str = ""
    tldr: str = ""
    content: dict = Field(default_factory=dict)
    category_slug: str
    category_name: str = ""
    source_name: str = ""
    source_url: str = ""
    image_url: str = ""
    authors: List[str] = Field(default_factory=list)
    topics: List[str] = Field(default_factory=list)
    reading_time: int = 5
    status: str = "draft"
    is_featured: bool = False
    is_explained: bool = False


class SourceInput(BaseModel):
    name: str
    website: str = ""
    rss_url: str = ""
    api_url: str = ""
    category: str = ""
    active: bool = True
    auto_publish: bool = False
    reliability_score: int = 80


class CategoryInput(BaseModel):
    name: str
    slug: str
    description: str = ""
    icon: str = "Atom"
    accent: str = "cyan"


def slugify(text: str) -> str:
    return "".join(c if c.isalnum() or c == " " else "" for c in text.lower()).strip().replace(" ", "-")


# ------------------- Public: taxonomy -------------------
@api.get("/")
async def root():
    return {"platform": "ZIDSYS", "tagline": "Discover what changed. Understand why. See what's next."}


@api.get("/sitemap.xml")
async def sitemap():
    from fastapi import Response
    base = os.environ.get("SITE_URL", "https://zidsys.me").rstrip("/")
    static = ["/", "/latest", "/discoveries", "/explained", "/trending", "/topics", "/sources", "/about", "/contact"]
    cats = await db.categories.find({}, {"_id": 0, "slug": 1}).to_list(100)
    arts = await db.articles.find(
        {"status": "published"}, {"_id": 0, "slug": 1, "is_explained": 1, "updated_at": 1}).to_list(3000)
    rows = []
    for p in static:
        rows.append((f"{base}{p}", None, "0.8"))
    for c in cats:
        rows.append((f"{base}/science/{c['slug']}", None, "0.7"))
    for a in arts:
        path = f"/explained/{a['slug']}" if a.get("is_explained") else f"/discoveries/{a['slug']}"
        lastmod = (a.get("updated_at") or "")[:10] or None
        rows.append((f"{base}{path}", lastmod, "0.6"))
    parts = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for loc, lastmod, pr in rows:
        parts.append("<url><loc>" + loc + "</loc>" +
                     (f"<lastmod>{lastmod}</lastmod>" if lastmod else "") +
                     f"<priority>{pr}</priority></url>")
    parts.append("</urlset>")
    return Response(content="\n".join(parts), media_type="application/xml")


@api.get("/categories")
async def get_categories():
    cats = await db.categories.find({}, PUBLIC_FIELDS).sort("order", 1).to_list(100)
    for c in cats:
        c["article_count"] = await db.articles.count_documents(
            {"category_slug": c["slug"], "status": "published"})
    return cats


@api.get("/categories/{slug}")
async def get_category(slug: str):
    cat = await db.categories.find_one({"slug": slug}, PUBLIC_FIELDS)
    if not cat:
        raise HTTPException(404, "Category not found")
    cat["article_count"] = await db.articles.count_documents(
        {"category_slug": slug, "status": "published"})
    return cat


@api.get("/topics")
async def get_topics():
    return await db.topics.find({}, PUBLIC_FIELDS).sort("name", 1).to_list(200)


@api.get("/trends")
async def get_trends():
    return await db.trends.find({}, PUBLIC_FIELDS).sort("rank", 1).to_list(100)


@api.get("/sources")
async def get_sources():
    return await db.sources.find({}, PUBLIC_FIELDS).sort("reliability_score", -1).to_list(200)


# ------------------- Public: articles -------------------
@api.get("/articles")
async def list_articles(
    category: Optional[str] = None,
    topic: Optional[str] = None,
    source: Optional[str] = None,
    section: Optional[str] = None,  # latest | discoveries | explained
    featured: Optional[bool] = None,
    q: Optional[str] = None,
    limit: int = 24,
    skip: int = 0,
    sort: str = "published_at",
):
    query = {"status": "published"}
    if category:
        query["category_slug"] = category
    if topic:
        query["topics"] = topic
    if source:
        query["source_name"] = source
    if featured is not None:
        query["is_featured"] = featured
    if section == "explained":
        query["is_explained"] = True
    elif section in ("latest", "discoveries"):
        query["is_explained"] = False
    if q:
        query["$or"] = [
            {"title": {"$regex": q, "$options": "i"}},
            {"summary": {"$regex": q, "$options": "i"}},
            {"category_name": {"$regex": q, "$options": "i"}},
            {"topics": {"$regex": q, "$options": "i"}},
            {"authors": {"$regex": q, "$options": "i"}},
            {"source_name": {"$regex": q, "$options": "i"}},
        ]
    sort_field = "trend_score" if sort == "trend_score" else "published_at"
    cursor = db.articles.find(query, PUBLIC_FIELDS).sort(sort_field, -1).skip(skip).limit(limit)
    items = await cursor.to_list(limit)
    total = await db.articles.count_documents(query)
    return {"items": items, "total": total}


@api.get("/articles/featured")
async def featured_article():
    art = await db.articles.find_one(
        {"status": "published", "is_featured": True}, PUBLIC_FIELDS,
        sort=[("published_at", -1)])
    if not art:
        art = await db.articles.find_one(
            {"status": "published", "is_explained": False}, PUBLIC_FIELDS,
            sort=[("published_at", -1)])
    return art


@api.get("/articles/{slug}")
async def get_article(slug: str):
    art = await db.articles.find_one({"slug": slug, "status": "published"}, PUBLIC_FIELDS)
    if not art:
        raise HTTPException(404, "Article not found")
    return art


@api.get("/articles/{slug}/related")
async def related_articles(slug: str, limit: int = 6):
    art = await db.articles.find_one({"slug": slug}, PUBLIC_FIELDS)
    if not art:
        raise HTTPException(404, "Article not found")
    topics = {t.lower() for t in art.get("topics") or []}
    base = {"slug": {"$ne": slug}, "status": "published"}
    picked = []
    if topics:
        regexes = [{"topics": {"$regex": f"^{re.escape(t)}$", "$options": "i"}} for t in topics]
        cands = await db.articles.find({**base, "$or": regexes}, PUBLIC_FIELDS).sort("published_at", -1).limit(200).to_list(200)
        for c in cands:
            shared = [t for t in c.get("topics") or [] if t.lower() in topics]
            c["shared_topics"] = shared
            c["cross_category"] = c.get("category_slug") != art["category_slug"]
        cands.sort(key=lambda c: (len(c["shared_topics"]), c["cross_category"], c.get("published_at") or ""), reverse=True)
        picked = cands[:limit]
    if len(picked) < limit:
        seen = [slug] + [p["slug"] for p in picked]
        fill = await db.articles.find(
            {"slug": {"$nin": seen}, "status": "published", "category_slug": art["category_slug"]},
            PUBLIC_FIELDS).sort("published_at", -1).limit(limit - len(picked)).to_list(limit)
        for f in fill:
            f["shared_topics"], f["cross_category"] = [], False
        picked += fill
    return picked


@api.get("/prerender", response_class=HTMLResponse)
async def prerender(path: str = "/"):
    out = await prerender_page(db, path)
    if not out:
        raise HTTPException(404, "Route not prerendered")
    return HTMLResponse(out[1], status_code=out[0])


@api.get("/search")
async def search(q: str = "", category: Optional[str] = None,
                 topic: Optional[str] = None, source: Optional[str] = None):
    return await list_articles(category=category, topic=topic, source=source, q=q, limit=50)


# ------------------- Public: forms -------------------
@api.post("/newsletter")
async def subscribe(inp: NewsletterInput, bg: BackgroundTasks):
    email = inp.email.lower()
    existing = await db.newsletter_subscribers.find_one({"email": email})
    if existing:
        return {"message": "You're already subscribed.", "already": True}
    sid = str(uuid.uuid4())
    await db.newsletter_subscribers.insert_one({
        "id": sid, "email": email, "confirmation_email": {"status": "queued"},
        "created_at": datetime.now(timezone.utc).isoformat(),
    })
    subject, html = emailer.newsletter_welcome()
    bg.add_task(emailer.deliver, db, "newsletter_subscribers", sid, "confirmation_email", email, subject, html)
    return {"message": "Subscribed. Check your inbox for a welcome email.", "already": False}


@api.post("/contact")
async def contact(inp: ContactInput, bg: BackgroundTasks):
    if inp.company:  # honeypot filled -> bot
        return {"message": "Message received."}
    now = datetime.now(timezone.utc)
    email = inp.email.lower()
    recent = await db.contact_messages.count_documents(
        {"email": email, "created_at": {"$gte": (now - timedelta(hours=1)).isoformat()}})
    mid = str(uuid.uuid4())
    msg = {"id": mid, "name": inp.name[:120], "email": email, "reason": inp.reason[:120],
           "message": inp.message[:5000], "status": "new", "created_at": now.isoformat(),
           "notification_email": {"status": "queued"},
           "autoreply_email": {"status": "queued" if recent < 3 else "skipped_rate_limit"}}
    await db.contact_messages.insert_one({**msg})
    subject, html = emailer.contact_notification(msg)
    bg.add_task(emailer.deliver, db, "contact_messages", mid, "notification_email",
                os.environ["CONTACT_INBOX"], subject, html, email)
    if recent < 3:
        subject, html = emailer.contact_autoreply(inp.name)
        bg.add_task(emailer.deliver, db, "contact_messages", mid, "autoreply_email", email, subject, html)
    return {"message": "Message sent. A confirmation is on its way to your inbox."}


# ------------------- Auth -------------------
@api.post("/auth/login")
async def login(inp: LoginInput, response: Response):
    email = inp.email.lower()
    user = await db.users.find_one({"email": email})
    if not user or not verify_password(inp.password, user["password_hash"]):
        raise HTTPException(401, "Invalid email or password")
    token = create_access_token(str(user["_id"]), email)
    response.set_cookie("access_token", token, httponly=True, secure=True,
                        samesite="none", max_age=43200, path="/")
    return {"token": token, "user": {"email": email, "name": user.get("name"), "role": user.get("role")}}


@api.get("/auth/me")
async def me(request: Request):
    user = await get_current_user(request)
    return {"email": user["email"], "name": user.get("name"), "role": user.get("role")}


@api.post("/auth/logout")
async def logout(response: Response):
    response.delete_cookie("access_token", path="/")
    return {"message": "Logged out"}


# ------------------- Admin -------------------
@api.get("/admin/stats")
async def admin_stats(admin=Depends(require_admin)):
    today = datetime.now(timezone.utc).date().isoformat()
    total = await db.articles.count_documents({})
    published = await db.articles.count_documents({"status": "published"})
    pending = await db.articles.count_documents({"status": "pending"})
    rejected = await db.articles.count_documents({"status": "rejected"})
    today_count = await db.articles.count_documents({"created_at": {"$gte": today}})
    active_sources = await db.sources.count_documents({"active": True})
    source_errors = await db.sources.count_documents({"active": False})
    trending = await db.trends.count_documents({})
    subs = await db.newsletter_subscribers.count_documents({})
    msgs = await db.contact_messages.count_documents({})
    new_msgs = await db.contact_messages.count_documents({"status": "new"})
    auto_ingested = await db.articles.count_documents({"auto_ingested": True})
    last_run = await db.ingestion_runs.find_one({}, {"_id": 0}, sort=[("started_at", -1)])
    return {
        "total_articles": total, "articles_today": today_count, "published": published,
        "pending_review": pending, "rejected": rejected, "active_sources": active_sources,
        "source_errors": source_errors, "trending_topics": trending,
        "newsletter_subscribers": subs, "contact_messages": msgs, "new_messages": new_msgs,
        "auto_ingested": auto_ingested, "last_ingestion": last_run,
    }


@api.get("/admin/articles")
async def admin_list_articles(status: Optional[str] = None, admin=Depends(require_admin)):
    query = {} if not status else {"status": status}
    return await db.articles.find(query, PUBLIC_FIELDS).sort("created_at", -1).to_list(500)


@api.get("/admin/articles/{slug}")
async def admin_get_article(slug: str, admin=Depends(require_admin)):
    art = await db.articles.find_one({"slug": slug}, PUBLIC_FIELDS)
    if not art:
        raise HTTPException(404, "Article not found")
    return art


@api.post("/admin/articles")
async def admin_create_article(inp: ArticleInput, admin=Depends(require_admin)):
    now = datetime.now(timezone.utc).isoformat()
    slug = inp.slug or slugify(inp.title)
    if await db.articles.find_one({"slug": slug}):
        slug = f"{slug}-{str(uuid.uuid4())[:6]}"
    cat = await db.categories.find_one({"slug": inp.category_slug})
    doc = inp.model_dump()
    doc.update({
        "id": slug, "slug": slug,
        "category_name": inp.category_name or (cat["name"] if cat else ""),
        "published_at": now, "discovered_at": now, "created_at": now, "updated_at": now,
        "relevance_score": 70, "scientific_importance": 60, "novelty_score": 50,
        "trend_score": 50, "is_demo": False,
    })
    await db.articles.insert_one(doc)
    doc.pop("_id", None)
    return doc


@api.put("/admin/articles/{slug}")
async def admin_update_article(slug: str, inp: ArticleInput, admin=Depends(require_admin)):
    data = inp.model_dump()
    data["updated_at"] = datetime.now(timezone.utc).isoformat()
    data.pop("slug", None)
    res = await db.articles.update_one({"slug": slug}, {"$set": data})
    if res.matched_count == 0:
        raise HTTPException(404, "Article not found")
    return await db.articles.find_one({"slug": slug}, PUBLIC_FIELDS)


@api.patch("/admin/articles/{slug}/action")
async def admin_article_action(slug: str, action: str, admin=Depends(require_admin)):
    mapping = {
        "publish": {"status": "published"}, "unpublish": {"status": "draft"},
        "approve": {"status": "published"}, "reject": {"status": "rejected"},
        "feature": {"is_featured": True}, "unfeature": {"is_featured": False},
    }
    if action not in mapping:
        raise HTTPException(400, "Unknown action")
    update = {**mapping[action], "updated_at": datetime.now(timezone.utc).isoformat()}
    if action == "feature":
        await db.articles.update_many({}, {"$set": {"is_featured": False}})
    res = await db.articles.update_one({"slug": slug}, {"$set": update})
    if res.matched_count == 0:
        raise HTTPException(404, "Article not found")
    return {"message": f"Article {action}ed", "slug": slug}


@api.delete("/admin/articles/{slug}")
async def admin_delete_article(slug: str, admin=Depends(require_admin)):
    res = await db.articles.delete_one({"slug": slug})
    if res.deleted_count == 0:
        raise HTTPException(404, "Article not found")
    return {"message": "Deleted"}


@api.get("/admin/sources")
async def admin_list_sources(admin=Depends(require_admin)):
    return await db.sources.find({}, PUBLIC_FIELDS).sort("name", 1).to_list(200)


@api.post("/admin/sources")
async def admin_create_source(inp: SourceInput, admin=Depends(require_admin)):
    now = datetime.now(timezone.utc).isoformat()
    doc = inp.model_dump()
    doc.update({"id": slugify(inp.name), "last_checked": now, "created_at": now})
    await db.sources.insert_one(doc)
    doc.pop("_id", None)
    return doc


@api.patch("/admin/sources/{sid}/toggle")
async def admin_toggle_source(sid: str, admin=Depends(require_admin)):
    src = await db.sources.find_one({"id": sid})
    if not src:
        raise HTTPException(404, "Source not found")
    await db.sources.update_one({"id": sid}, {"$set": {"active": not src.get("active", True)}})
    return {"message": "Toggled", "active": not src.get("active", True)}


@api.patch("/admin/sources/{sid}/auto-publish")
async def admin_toggle_auto_publish(sid: str, admin=Depends(require_admin)):
    src = await db.sources.find_one({"id": sid})
    if not src:
        raise HTTPException(404, "Source not found")
    new_val = not src.get("auto_publish", False)
    await db.sources.update_one({"id": sid}, {"$set": {"auto_publish": new_val}})
    return {"message": "Updated", "auto_publish": new_val}


@api.delete("/admin/sources/{sid}")
async def admin_delete_source(sid: str, admin=Depends(require_admin)):
    await db.sources.delete_one({"id": sid})
    return {"message": "Deleted"}


@api.get("/admin/categories")
async def admin_list_categories(admin=Depends(require_admin)):
    return await db.categories.find({}, PUBLIC_FIELDS).sort("order", 1).to_list(100)


@api.post("/admin/categories")
async def admin_create_category(inp: CategoryInput, admin=Depends(require_admin)):
    if await db.categories.find_one({"slug": inp.slug}):
        raise HTTPException(400, "Category slug already exists")
    count = await db.categories.count_documents({})
    doc = inp.model_dump()
    doc.update({"id": inp.slug, "order": count, "created_at": datetime.now(timezone.utc).isoformat()})
    await db.categories.insert_one(doc)
    doc.pop("_id", None)
    return doc


@api.delete("/admin/categories/{slug}")
async def admin_delete_category(slug: str, admin=Depends(require_admin)):
    await db.categories.delete_one({"slug": slug})
    return {"message": "Deleted"}


@api.get("/admin/topics")
async def admin_list_topics(admin=Depends(require_admin)):
    return await db.topics.find({}, PUBLIC_FIELDS).sort("name", 1).to_list(200)


@api.post("/admin/topics")
async def admin_create_topic(name: str, admin=Depends(require_admin)):
    slug = slugify(name)
    if await db.topics.find_one({"slug": slug}):
        raise HTTPException(400, "Topic exists")
    doc = {"id": slug, "name": name, "slug": slug,
           "created_at": datetime.now(timezone.utc).isoformat()}
    await db.topics.insert_one(doc)
    return {"message": "Created", "slug": slug}


@api.delete("/admin/topics/{slug}")
async def admin_delete_topic(slug: str, admin=Depends(require_admin)):
    await db.topics.delete_one({"slug": slug})
    return {"message": "Deleted"}


@api.get("/admin/trends")
async def admin_list_trends(admin=Depends(require_admin)):
    return await db.trends.find({}, PUBLIC_FIELDS).sort("rank", 1).to_list(100)


@api.delete("/admin/trends/{tid}")
async def admin_delete_trend(tid: str, admin=Depends(require_admin)):
    await db.trends.delete_one({"id": tid})
    return {"message": "Deleted"}


@api.get("/admin/newsletter")
async def admin_newsletter(admin=Depends(require_admin)):
    return await db.newsletter_subscribers.find({}, PUBLIC_FIELDS).sort("created_at", -1).to_list(1000)


@api.get("/admin/contact-messages")
async def admin_contact_messages(admin=Depends(require_admin)):
    return await db.contact_messages.find({}, PUBLIC_FIELDS).sort("created_at", -1).to_list(1000)


@api.patch("/admin/contact-messages/{mid}/read")
async def admin_mark_read(mid: str, admin=Depends(require_admin)):
    await db.contact_messages.update_one({"id": mid}, {"$set": {"status": "read"}})
    return {"message": "Marked read"}


# ------------------- Admin: automated ingestion -------------------
@api.post("/admin/ingest/run")
async def admin_run_ingestion(admin=Depends(require_admin)):
    asyncio.create_task(run_ingestion(db, trigger="manual"))
    return {"message": "Ingestion started in the background. Check runs shortly."}


@api.get("/admin/ingest/runs")
async def admin_ingest_runs(admin=Depends(require_admin)):
    return await db.ingestion_runs.find({}, {"_id": 0}).sort("started_at", -1).limit(20).to_list(20)


@api.post("/admin/images/refresh")
async def admin_refresh_images(admin=Depends(require_admin)):
    n = await backfill_images(db, only_defaults=False)
    return {"message": f"Re-selected images for {n} auto-ingested articles", "count": n}


@api.post("/admin/trends/recompute")
async def admin_recompute_trends(admin=Depends(require_admin)):
    docs = await recompute_trends(db)
    return {"message": f"Recomputed {len(docs)} trends from article activity", "count": len(docs)}


app.include_router(api)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("zidsys")


@app.on_event("startup")
async def startup():
    await db.users.create_index("email", unique=True)
    await db.articles.create_index("slug")
    await db.articles.create_index("dedupe_hash")
    await seed_admin(db)
    await seed_content(db)
    await recompute_trends(db)
    n = await backfill_images(db)
    if n:
        logger.info("Smart images assigned to %d articles", n)
    if not scheduler.running:
        scheduler.add_job(run_ingestion, "interval", hours=6, args=[db, "scheduled"],
                          id="ingest", replace_existing=True, max_instances=1)
        scheduler.start()
    logger.info("ZIDSYS startup complete; ingestion scheduled every 6h")


@app.on_event("shutdown")
async def shutdown():
    if scheduler.running:
        scheduler.shutdown(wait=False)
    client.close()
