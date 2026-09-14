"""ZIDSYS backend API tests"""
import os
import pytest
import requests

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', 'https://sci-radar.preview.emergentagent.com').rstrip('/')
API = f"{BASE_URL}/api"

ADMIN_EMAIL = "admin@zidsys.me"
ADMIN_PASSWORD = "ZidsysAdmin2026!"


@pytest.fixture(scope="session")
def s():
    sess = requests.Session()
    sess.headers.update({"Content-Type": "application/json"})
    return sess


@pytest.fixture(scope="session")
def admin_token(s):
    r = s.post(f"{API}/auth/login", json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD})
    assert r.status_code == 200, r.text
    data = r.json()
    assert "token" in data and data["user"]["role"] == "admin"
    return data["token"]


@pytest.fixture(scope="session")
def admin_headers(admin_token):
    return {"Authorization": f"Bearer {admin_token}", "Content-Type": "application/json"}


# ----- Public: taxonomy -----
def test_root(s):
    r = s.get(f"{API}/")
    assert r.status_code == 200
    assert r.json()["platform"] == "ZIDSYS"


def test_categories(s):
    r = s.get(f"{API}/categories")
    assert r.status_code == 200
    data = r.json()
    assert isinstance(data, list) and len(data) == 10
    for c in data:
        assert "article_count" in c and "slug" in c and "_id" not in c


def test_topics(s):
    r = s.get(f"{API}/topics")
    assert r.status_code == 200
    assert isinstance(r.json(), list) and len(r.json()) > 0


def test_trends(s):
    r = s.get(f"{API}/trends")
    assert r.status_code == 200
    data = r.json()
    assert len(data) == 10


def test_sources(s):
    r = s.get(f"{API}/sources")
    assert r.status_code == 200
    assert len(r.json()) > 0


# ----- Public: articles -----
def test_articles_list(s):
    r = s.get(f"{API}/articles")
    assert r.status_code == 200
    data = r.json()
    assert "items" in data and "total" in data
    assert data["total"] > 0


def test_articles_section_filters(s):
    for section in ["latest", "discoveries", "explained"]:
        r = s.get(f"{API}/articles", params={"section": section})
        assert r.status_code == 200
        d = r.json()
        assert "items" in d
        if section == "explained":
            assert all(a["is_explained"] for a in d["items"])
        else:
            assert all(not a["is_explained"] for a in d["items"])


def test_articles_category_filter(s):
    r = s.get(f"{API}/articles", params={"category": "physics"})
    assert r.status_code == 200
    for a in r.json()["items"]:
        assert a["category_slug"] == "physics"


def test_articles_query(s):
    r = s.get(f"{API}/articles", params={"q": "quantum"})
    assert r.status_code == 200


def test_featured_article(s):
    r = s.get(f"{API}/articles/featured")
    assert r.status_code == 200
    data = r.json()
    assert data and "slug" in data


def test_article_detail_and_related(s):
    r = s.get(f"{API}/articles", params={"limit": 5})
    slug = r.json()["items"][0]["slug"]
    r2 = s.get(f"{API}/articles/{slug}")
    assert r2.status_code == 200
    assert r2.json()["slug"] == slug
    r3 = s.get(f"{API}/articles/{slug}/related")
    assert r3.status_code == 200
    assert len(r3.json()) <= 3


def test_search(s):
    r = s.get(f"{API}/search", params={"q": "science"})
    assert r.status_code == 200
    assert "items" in r.json()


# ----- Newsletter & contact -----
def test_newsletter_and_dedupe(s):
    email = "test_newsletter@example.com"
    r1 = s.post(f"{API}/newsletter", json={"email": email})
    assert r1.status_code == 200
    r2 = s.post(f"{API}/newsletter", json={"email": email})
    assert r2.status_code == 200
    assert r2.json().get("already") is True


def test_contact_and_honeypot(s):
    r = s.post(f"{API}/contact", json={
        "name": "Test", "email": "tc@example.com",
        "reason": "general", "message": "Hi", "company": ""
    })
    assert r.status_code == 200
    # honeypot filled -> silently accepted
    r2 = s.post(f"{API}/contact", json={
        "name": "Bot", "email": "bot@example.com",
        "reason": "general", "message": "spam", "company": "spammer"
    })
    assert r2.status_code == 200


# ----- Auth -----
def test_login_wrong_password(s):
    r = s.post(f"{API}/auth/login", json={"email": ADMIN_EMAIL, "password": "wrong"})
    assert r.status_code == 401


def test_auth_me(s, admin_headers):
    r = requests.get(f"{API}/auth/me", headers=admin_headers)
    assert r.status_code == 200
    assert r.json()["role"] == "admin"


def test_admin_requires_token():
    r = requests.get(f"{API}/admin/stats")
    assert r.status_code == 401
    r2 = requests.get(f"{API}/admin/articles", headers={"Authorization": "Bearer bad"})
    assert r2.status_code == 401


# ----- Admin -----
def test_admin_stats(admin_headers):
    r = requests.get(f"{API}/admin/stats", headers=admin_headers)
    assert r.status_code == 200
    d = r.json()
    for k in ["total_articles", "published", "newsletter_subscribers", "contact_messages"]:
        assert k in d


def test_admin_list_articles(admin_headers):
    r = requests.get(f"{API}/admin/articles", headers=admin_headers)
    assert r.status_code == 200
    assert len(r.json()) > 0


def test_admin_article_actions(admin_headers):
    # find a demo article
    articles = requests.get(f"{API}/admin/articles", headers=admin_headers).json()
    slug = articles[0]["slug"]
    for action in ["unpublish", "publish", "feature", "unfeature"]:
        r = requests.patch(f"{API}/admin/articles/{slug}/action",
                           params={"action": action}, headers=admin_headers)
        assert r.status_code == 200, f"{action}: {r.text}"


def test_admin_sources_crud(admin_headers):
    r = requests.get(f"{API}/admin/sources", headers=admin_headers)
    assert r.status_code == 200
    src = requests.post(f"{API}/admin/sources", headers=admin_headers,
                        json={"name": "TEST_Source", "website": "https://ex.com"})
    assert src.status_code == 200
    sid = src.json()["id"]
    r2 = requests.patch(f"{API}/admin/sources/{sid}/toggle", headers=admin_headers)
    assert r2.status_code == 200
    r3 = requests.delete(f"{API}/admin/sources/{sid}", headers=admin_headers)
    assert r3.status_code == 200


def test_admin_taxonomy(admin_headers):
    r = requests.get(f"{API}/admin/categories", headers=admin_headers)
    assert r.status_code == 200 and len(r.json()) == 10
    r2 = requests.get(f"{API}/admin/topics", headers=admin_headers)
    assert r2.status_code == 200
    # create topic via query param
    r3 = requests.post(f"{API}/admin/topics", headers=admin_headers, params={"name": "TEST_Topic_X"})
    assert r3.status_code == 200
    requests.delete(f"{API}/admin/topics/{r3.json()['slug']}", headers=admin_headers)
    r4 = requests.get(f"{API}/admin/trends", headers=admin_headers)
    assert r4.status_code == 200


def test_admin_newsletter_and_messages(admin_headers):
    r = requests.get(f"{API}/admin/newsletter", headers=admin_headers)
    assert r.status_code == 200
    r2 = requests.get(f"{API}/admin/contact-messages", headers=admin_headers)
    assert r2.status_code == 200
