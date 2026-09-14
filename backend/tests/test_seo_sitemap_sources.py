"""Tests for iteration 4: sitemap.xml, expanded sources feed set."""
import os
import re
import xml.etree.ElementTree as ET
import requests
import pytest

BASE_URL = os.environ.get("REACT_APP_BACKEND_URL", "https://sci-radar.preview.emergentagent.com").rstrip("/")
SITE_URL = "https://zidsys.me"


# -------------------- Sitemap --------------------
class TestSitemap:
    def test_sitemap_returns_xml(self):
        r = requests.get(f"{BASE_URL}/api/sitemap.xml", timeout=30)
        assert r.status_code == 200
        ct = r.headers.get("content-type", "")
        assert "xml" in ct.lower(), f"content-type not xml: {ct}"
        assert r.text.startswith("<?xml")
        assert "<urlset" in r.text

    def test_sitemap_parses_and_contains_static_and_categories(self):
        r = requests.get(f"{BASE_URL}/api/sitemap.xml", timeout=30)
        root = ET.fromstring(r.text)
        ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        locs = [u.text for u in root.findall("sm:url/sm:loc", ns)]
        assert len(locs) > 5
        # All use SITE_URL base
        for l in locs:
            assert l.startswith(SITE_URL + "/"), f"loc missing SITE_URL: {l}"
        # Static pages
        for p in ["/", "/latest", "/discoveries", "/explained", "/trending", "/topics", "/sources", "/about", "/contact"]:
            assert f"{SITE_URL}{p}" in locs, f"missing static {p}"
        # Category URLs (fetch categories)
        cats = requests.get(f"{BASE_URL}/api/categories", timeout=15).json()
        assert len(cats) > 0
        for c in cats:
            assert f"{SITE_URL}/science/{c['slug']}" in locs, f"missing cat {c['slug']}"

    def test_sitemap_contains_article_urls_with_lastmod(self):
        r = requests.get(f"{BASE_URL}/api/sitemap.xml", timeout=30)
        root = ET.fromstring(r.text)
        ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        url_nodes = root.findall("sm:url", ns)
        article_nodes = [u for u in url_nodes
                         if (u.find("sm:loc", ns).text or "").startswith((f"{SITE_URL}/discoveries/", f"{SITE_URL}/explained/"))]
        assert len(article_nodes) > 0, "no article urls in sitemap"
        # At least one article has a lastmod
        with_lastmod = [u for u in article_nodes if u.find("sm:lastmod", ns) is not None]
        assert len(with_lastmod) > 0, "no article entries have <lastmod>"
        # Lastmod format YYYY-MM-DD
        for u in with_lastmod[:5]:
            lm = u.find("sm:lastmod", ns).text
            assert re.match(r"^\d{4}-\d{2}-\d{2}$", lm), f"bad lastmod format: {lm}"


# -------------------- Sources --------------------
EXPECTED_NEW = [
    "arXiv (Astrophysics)",
    "arXiv (Materials)",
    "arXiv (Quantitative Biology)",
    "ScienceDaily",
    "Phys.org",
    "New Scientist",
]


class TestSources:
    @pytest.fixture(scope="class")
    def sources(self):
        r = requests.get(f"{BASE_URL}/api/sources", timeout=15)
        assert r.status_code == 200
        return r.json()

    def test_source_count_expanded(self, sources):
        assert len(sources) >= 15, f"expected ~17 sources, got {len(sources)}"

    def test_new_feeds_present_active_rss_auto_publish_false(self, sources):
        by_name = {s["name"]: s for s in sources}
        for name in EXPECTED_NEW:
            assert name in by_name, f"missing source: {name}"
            s = by_name[name]
            assert s.get("active") is True, f"{name} not active"
            assert s.get("kind", "rss") == "rss", f"{name} kind != rss"
            assert s.get("auto_publish") is False, f"{name} auto_publish should be False"
            assert s.get("rss_url"), f"{name} missing rss_url"

    def test_quanta_active_with_rss(self, sources):
        by_name = {s["name"]: s for s in sources}
        assert "Quanta Magazine" in by_name
        q = by_name["Quanta Magazine"]
        assert q.get("active") is True, "Quanta Magazine should be active"
        assert q.get("rss_url"), "Quanta Magazine missing rss_url"

    def test_no_mongo_id_leak(self, sources):
        for s in sources:
            assert "_id" not in s
