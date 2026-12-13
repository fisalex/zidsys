# Iteration 5: Related by topic, Bot prerender, Smart images, Email delivery (newsletter/contact)
import os
import re
import json
import time
import uuid
import pytest
import requests

BASE_URL = os.environ.get("REACT_APP_BACKEND_URL").rstrip("/")
SLUG = "ml-protein-interactions-sequence"
CREATED = {"subs": [], "msgs": []}


@pytest.fixture(scope="module")
def admin():
    s = requests.Session()
    r = s.post(f"{BASE_URL}/api/auth/login", json={"email": "admin@zidsys.me", "password": "ZidsysAdmin2026!"})
    if r.status_code != 200:
        pytest.skip("admin login failed")
    s.headers.update({"Authorization": f"Bearer {r.json()['token']}"})
    return s


# ---- Related by topic ----
class TestRelated:
    def test_related_ranked(self):
        r = requests.get(f"{BASE_URL}/api/articles/{SLUG}/related")
        assert r.status_code == 200
        items = r.json()
        assert 0 < len(items) <= 6
        art = requests.get(f"{BASE_URL}/api/articles/{SLUG}").json()
        topics = {t.lower() for t in art.get("topics", [])}
        counts = [len(i["shared_topics"]) for i in items]
        assert counts == sorted(counts, reverse=True), counts
        for i in items:
            assert "_id" not in i
            assert isinstance(i["shared_topics"], list) and isinstance(i["cross_category"], bool)
            assert i["slug"] != SLUG
            assert all(t.lower() in topics for t in i["shared_topics"])
            assert i["cross_category"] == (i["category_slug"] != art["category_slug"])
        assert any(i["cross_category"] and i["shared_topics"] for i in items), "expected cross-category match"
        print("related:", [(i["slug"], i["shared_topics"], i["cross_category"]) for i in items])

    def test_related_limit_and_404(self):
        r = requests.get(f"{BASE_URL}/api/articles/{SLUG}/related?limit=2")
        assert r.status_code == 200 and len(r.json()) <= 2
        assert requests.get(f"{BASE_URL}/api/articles/no-such-slug-xyz/related").status_code == 404

    def test_related_fallback_fields(self):
        # any article: fill items have shared_topics=[] and same category
        arts = requests.get(f"{BASE_URL}/api/articles?limit=50").json()
        arts = arts if isinstance(arts, list) else arts.get("items", [])
        checked = 0
        for a in arts[:15]:
            items = requests.get(f"{BASE_URL}/api/articles/{a['slug']}/related").json()
            for i in items:
                if not i["shared_topics"]:
                    assert i["category_slug"] == a["category_slug"] and i["cross_category"] is False
                    checked += 1
        print("fallback items checked:", checked)


# ---- Prerender ----
class TestPrerender:
    def test_article(self):
        r = requests.get(f"{BASE_URL}/api/prerender", params={"path": f"/discoveries/{SLUG}"})
        assert r.status_code == 200
        h = r.text
        assert "<title>" in h and "— ZIDSYS</title>" in h
        assert f'<link rel="canonical" href="https://zidsys.me/discoveries/{SLUG}">' in h
        for t in ['property="og:title"', 'property="og:description"', 'property="og:image"', 'og:type" content="article"']:
            assert t in h, t
        ld = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', h, re.S).group(1))
        assert ld[0]["@type"] == "NewsArticle"
        assert "<h2>TL;DR</h2>" in h and h.count("<section>") >= 3

    @pytest.mark.parametrize("path", ["/", "/science/physics", "/latest", "/explained", "/about"])
    def test_pages(self, path):
        r = requests.get(f"{BASE_URL}/api/prerender", params={"path": path})
        assert r.status_code == 200, path
        assert "<h1>" in r.text and 'rel="canonical" href="https://zidsys.me' in r.text

    @pytest.mark.parametrize("path", ["/discoveries/nope-xyz", "/admin", "/science/nope-xyz"])
    def test_404(self, path):
        assert requests.get(f"{BASE_URL}/api/prerender", params={"path": path}).status_code == 404

    def test_bot_ua_frontend(self):
        r = requests.get(f"{BASE_URL}/discoveries/{SLUG}", headers={"User-Agent": "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)"})
        print("bot status", r.status_code, dict(r.headers).get("x-prerendered"))
        assert r.status_code == 200
        assert r.headers.get("X-Prerendered") == "1"
        assert "<h2>TL;DR</h2>" in r.text

    def test_human_ua_spa(self):
        r = requests.get(f"{BASE_URL}/discoveries/{SLUG}", headers={"User-Agent": "Mozilla/5.0 Chrome/120"})
        assert r.status_code == 200
        assert r.headers.get("X-Prerendered") is None
        assert 'id="root"' in r.text


# ---- Smart images ----
class TestImages:
    def test_auto_ingested_images(self, admin):
        r = admin.get(f"{BASE_URL}/api/admin/articles")
        assert r.status_code == 200
        arts = r.json() if isinstance(r.json(), list) else r.json().get("items", [])
        auto = [a for a in arts if a.get("auto_ingested")]
        print("auto-ingested:", len(auto))
        if not auto:
            pytest.skip("no auto-ingested articles")
        for a in auto:
            assert a.get("image_tag"), a["slug"]
            assert "images.unsplash.com/photo-" in a["image_url"], a["image_url"]
        assert len({a["image_url"] for a in auto}) > 1

    def test_refresh_requires_auth(self):
        assert requests.post(f"{BASE_URL}/api/admin/images/refresh").status_code in (401, 403)

    def test_refresh(self, admin):
        r = admin.post(f"{BASE_URL}/api/admin/images/refresh")
        assert r.status_code == 200
        print("refresh:", r.json())
        assert any(isinstance(v, int) for v in r.json().values())


# ---- Email: newsletter + contact ----
class TestEmail:
    def test_newsletter_new_and_duplicate(self, admin):
        email = f"delivered+test{uuid.uuid4().hex[:8]}@resend.dev"
        r = requests.post(f"{BASE_URL}/api/newsletter", json={"email": email})
        assert r.status_code == 200
        assert r.json()["message"].startswith("Subscribed. Check your inbox") and r.json()["already"] is False
        time.sleep(4)
        subs = admin.get(f"{BASE_URL}/api/admin/newsletter").json()
        s = next(x for x in subs if x["email"] == email)
        CREATED["subs"].append(s["id"])
        print("subscriber status:", s.get("confirmation_email"))
        assert s["confirmation_email"]["status"] in ("sent", "failed")
        r2 = requests.post(f"{BASE_URL}/api/newsletter", json={"email": email.upper()})
        assert r2.status_code == 200 and r2.json()["already"] is True

    def test_contact_and_rate_limit(self, admin):
        email = f"delivered+test{uuid.uuid4().hex[:8]}@resend.dev"
        for n in range(4):
            r = requests.post(f"{BASE_URL}/api/contact", json={
                "name": f"TEST_User {n}", "email": email, "reason": "General", "message": f"TEST message {n}"})
            assert r.status_code == 200, r.text
        time.sleep(5)
        msgs = [m for m in admin.get(f"{BASE_URL}/api/admin/contact-messages").json() if m["email"] == email]
        CREATED["msgs"] += [m["id"] for m in msgs]
        assert len(msgs) == 4
        msgs.sort(key=lambda m: m["created_at"])
        for m in msgs:
            print(m["name"], m["notification_email"], m["autoreply_email"])
            assert m["notification_email"]["status"] in ("sent", "failed")
        assert all(m["autoreply_email"]["status"] in ("sent", "failed") for m in msgs[:3])
        assert msgs[3]["autoreply_email"]["status"] == "skipped_rate_limit"

    def test_contact_honeypot(self, admin):
        email = f"delivered+hp{uuid.uuid4().hex[:8]}@resend.dev"
        r = requests.post(f"{BASE_URL}/api/contact", json={
            "name": "TEST_bot", "email": email, "reason": "General", "message": "spam", "company": "Acme"})
        assert r.status_code == 200
        msgs = [m for m in admin.get(f"{BASE_URL}/api/admin/contact-messages").json() if m["email"] == email]
        assert msgs == []
