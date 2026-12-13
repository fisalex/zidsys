# ZIDSYS — Product Requirements & Build Log

## Original Problem Statement
Build ZIDSYS (zidsys.me), a premium, modern "Science & Technology Intelligence" news platform.
Tagline: "Discover what changed. Understand why. See what's next." The platform must be
database-driven (NOT hardcoded articles), architected to later ingest content from RSS/APIs
with AI summaries, support light/dark mode, be mobile-first, SEO-first, and include a secure admin area.

## User Choices (confirmed)
- Database: MongoDB
- AI summaries: architecture-only for v1 (fields present, generation not wired)
- Admin auth: simple JWT email/password login
- Newsletter & Contact: store to DB only (no real emails yet)
- Visual theme: agent's choice — Swiss editorial + deep-tech obsidian, dual light/dark

## Architecture
- Stack: React 19 (CRA/craco) + FastAPI + MongoDB (motor)
- Clean separation: UI structure vs content vs sources vs categories/topics vs trends vs admin
- Backend: /app/backend/server.py (public + admin routers), auth.py (JWT/bcrypt), seed_data.py (demo content)
- Frontend: context (Theme, Auth), components (Navbar, Footer, Layout, ArticleCard, ScienceRadar, Newsletter),
  pages (Home, Latest, Discoveries, Explained, Trending, Topics, CategoryPage, ArticlePage, SearchPage, Sources, About, Contact),
  admin (AdminLogin, AdminDashboard)
- Collections: articles, categories, sources, topics, trends, newsletter_subscribers, contact_messages, users
- Auth: JWT (Bearer in localStorage 'zidsys_token'); admin seeded idempotently on startup
- SEO: clean URLs (/science/:slug, /discoveries/:slug, /explained/:slug), per-page meta, robots.txt, sitemap.xml

## User Personas
- Curious professional / student wanting to quickly grasp important science
- Researcher/journalist scanning trends and sources
- Admin managing articles, sources, categories, topics, trends, subscribers, messages

## Core Requirements (static)
- Stable UI structure with dynamic content; no hardcoded articles in components
- Database-driven categories (10), sources, topics, trends
- Structured article layout: TL;DR, What Happened, Why It Matters, The Science, What Comes Next, Limitations, Original Source
- Science Explained (simple + technical + why + current state + open questions)
- Science Radar trending with growth indicators
- Global search with filters; Sources directory; Contact with reason + anti-spam honeypot; Newsletter
- Secure admin dashboard with stats + management/actions

## Implemented (2026-06-14)
- Full backend API (public taxonomy, articles w/ filters, featured, related, search, newsletter, contact, auth, admin CRUD + actions + stats)
- Seed: 36 demo articles + 10 categories, 10 sources, 12 topics, 10 trends (demo marked is_demo=true)
- Full frontend: all pages + premium dual-theme design; Admin dashboard
- SEO: meta per page, robots.txt, sitemap.xml, OG tags

## Implemented — Automated Ingestion (2026-06-14, phase 2)
- **Autonomous pipeline** (`/app/backend/ingest.py`): live RSS fetch → dedupe (source_url + title hash, checked BEFORE any AI call) → classify + ORIGINAL summary via **Gemini 3 Flash** (Emergent LLM key) → store.
- **Per-source auto_publish**: trusted sources (reliability ≥ 96) auto-publish; others → `pending` for admin review.
- **Scheduler**: APScheduler runs ingestion every 6h automatically; manual "Run ingestion now" admin trigger (background task, non-blocking).
- **Safeguards**: per-source & per-entry try/except isolation, 15s feed timeout, MAX 4 entries/source/run, custom User-Agent, graceful failure logging to `ingestion_runs`, never stores full source text (only metadata + AI summary), source attribution + source_url always preserved.
- **Admin supervision UI**: Ingestion tab (run history + trigger), Overview automation banner + pending-review shortcut, Articles status filter with Approve/Reject on pending + "AI" badge, Sources auto-publish toggle. Manual Article Editor endpoints remain as override.
- Verified: first live run created 27 articles from 8 sources; dedupe second run skipped 27/created 1; failures isolated. Tests: 10/10 ingestion + 23/23 prior, frontend 100% (iteration_2.json).

## Implemented — Editor, Live Trends & API Sources (2026-06-14, phase 3)
- **Rich Article Editor** (`ArticleEditor.jsx`): admins open any article (incl. AI drafts) and edit all fields — title, subtitle/TL;DR, category, status, image, source, authors, topics, reading time, featured/explainer toggles, and all 5 content sections. "Save draft" or "Save & publish". PUT preserves auto_ingested/is_demo flags. GET /admin/articles/{slug} added.
- **Live Trend Scores** (`trends.py`): Science Radar now computed from real published-article topic activity (recency-weighted: recent×3 + total; growth from 7d vs prior-7d window; related via co-occurrence). Recomputed automatically after every ingestion run + on startup + manual admin "Recompute now" button (`POST /admin/trends/recompute`).
- **More Sources — arXiv + PubMed APIs**: `_fetch_rss` handles Atom incl. the arXiv API; `_fetch_pubmed` uses NCBI E-utilities (esearch + esummary). Sources dispatch on `kind`. Added arXiv (quant-ph), arXiv (AI / cs.AI), and PubMed (CRISPR/genomics/neuroscience) — all route to review (auto_publish off).
- Verified: full run 9 sources / 12 created / 0 errors; arXiv+PubMed produce pending articles; editor + trends 100% (iteration_3.json).

## Implemented — SEO Rich Data & Expanded Feeds (2026-06-14, phase 4)
- **JSON-LD structured data** (`lib/seo.js`): NewsArticle + BreadcrumbList on articles, CollectionPage + Breadcrumb on category pages, Organization + WebSite (with SearchAction) on home; static Organization+WebSite JSON-LD baked into `index.html` for crawlers without JS.
- **Rich meta**: dynamic canonical link, Open Graph, and Twitter Card tags per page (canonical/sitemap use production domain via SITE_URL=https://zidsys.me).
- **Dynamic sitemap**: `GET /api/sitemap.xml` generates static pages + all category URLs + every published article (with lastmod); robots.txt references it.
- **Expanded coverage**: added arXiv Astrophysics / Materials / Quantitative Biology, plus ScienceDaily, Phys.org, New Scientist journal/news feeds, and activated Quanta Magazine — 17 sources total, all routed to review.
- Verified 100% (iteration_4.json): 7/7 backend + 4/4 SEO DOM scenarios, feeds parse, sitemap 73 URLs.

## Implemented — Smart Images, Email, Bot Prerender, Related by Topic (2026-12, phase 5)
- **Smart Images** (`image_library.py`): curated tagged Unsplash library (14 visual themes); Gemini returns `image_tag` per ingested article, fallback keyword/category match; least-recently-used rotation for variety. Startup backfill + admin "Re-pick smart images" (`POST /admin/images/refresh`).
- **Email Delivery** (`emailer.py`, Emergent managed Resend): newsletter welcome email; contact → notification to info@zidsys.me (reply-to = sender) + auto-reply to sender (max 3/hour/email). Sent in background, delivery status stored on records and shown as admin badges. Currently returns 402 insufficient_credits until Universal Key balance is topped up.
- **Bot Prerender** (`prerender.py` + `frontend/src/setupProxy.js`): crawler User-Agents on public routes get full server-rendered HTML (meta, canonical, OG, JSON-LD, full article sections) with `X-Prerendered: 1`; humans get the SPA. `GET /api/prerender?path=` also available. setupProxy runs on the dev server used in preview.
- **Related by Topic**: `/articles/{slug}/related` ranks up to 6 by shared topics (cross-field preferred), fills from same category; UI shows Cross-field tag + shared topic chips.
- Verified iteration_5.json: backend 20/20, frontend 100% (admin Toaster fix applied).

## Backlog / Remaining (prioritized)
- P2: Confirm bot prerender in production hosting (setupProxy is dev-server middleware); edge rule fallback to /api/prerender if needed
- P2: Weekly newsletter digest (scheduled)
- P3: Saved articles / user accounts; per-source ingestion schedules; XML-escape sitemap if user-generated slugs are introduced

## Notes
- Admin: admin@zidsys.me / ZidsysAdmin2026! (see /app/memory/test_credentials.md)
- CORS_ORIGINS defaults to '*'; tighten for production (admin uses Bearer, not cookies)
