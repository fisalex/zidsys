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
- Seed: 36 demo articles (30 discoveries across 10 fields + 6 explainers), 10 categories, 10 sources, 12 topics, 10 trends — all marked is_demo=true
- Full frontend: all pages + premium dual-theme design (Outfit/Inter/JetBrains Mono), hairline editorial grids, grain, micro-animations
- Admin: JWT login + dashboard (overview stats, articles publish/unpublish/feature/reject/delete, sources toggle/delete, categories/topics/trends manage, newsletter + messages views)
- SEO: meta per page, robots.txt, sitemap.xml, OG tags
- Testing: 23/23 backend pytest pass; frontend 100% pass (iteration_1.json)

## Backlog / Remaining (prioritized)
- P1: Wire real AI summarization + RSS/API ingestion pipeline (ingestion → dedup → classify → summarize → score → DB)
- P1: Admin article create/edit rich form (create/update endpoints exist; UI form is minimal)
- P2: Real email delivery for newsletter/contact (Resend/SendGrid) to info@zidsys.me
- P2: Dynamic trend-score computation from article activity
- P2: Structured data (JSON-LD) on article pages; server-side rendering for SEO
- P3: Saved articles / user accounts; per-article OG images

## Notes
- Admin: admin@zidsys.me / ZidsysAdmin2026! (see /app/memory/test_credentials.md)
- CORS_ORIGINS defaults to '*'; tighten for production (admin uses Bearer, not cookies)
