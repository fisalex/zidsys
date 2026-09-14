"""ZIDSYS ingestion pipeline tests (iteration 2)."""
import os
import time
import pytest
import requests

BASE_URL = (os.environ.get('REACT_APP_BACKEND_URL') or 'https://sci-radar.preview.emergentagent.com').rstrip('/')
API = f"{BASE_URL}/api"

ADMIN_EMAIL = "admin@zidsys.me"
ADMIN_PASSWORD = "ZidsysAdmin2026!"


@pytest.fixture(scope="module")
def admin_headers():
    r = requests.post(f"{API}/auth/login", json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['token']}", "Content-Type": "application/json"}


def _wait_for_new_run(admin_headers, prev_count, timeout=240):
    """Poll until a new run appears with finished_at."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        r = requests.get(f"{API}/admin/ingest/runs", headers=admin_headers)
        assert r.status_code == 200
        runs = r.json()
        if len(runs) > prev_count and runs[0].get("finished_at"):
            return runs[0]
        time.sleep(5)
    pytest.fail("Ingestion run did not complete in time")


# --- Admin stats includes new fields ---
def test_admin_stats_has_auto_ingested(admin_headers):
    r = requests.get(f"{API}/admin/stats", headers=admin_headers)
    assert r.status_code == 200
    d = r.json()
    assert "auto_ingested" in d
    assert isinstance(d["auto_ingested"], int)
    assert "last_ingestion" in d  # object or None


# --- Ingest runs endpoint ---
def test_ingest_runs_shape(admin_headers):
    r = requests.get(f"{API}/admin/ingest/runs", headers=admin_headers)
    assert r.status_code == 200
    runs = r.json()
    assert isinstance(runs, list)
    if runs:
        run = runs[0]
        for k in ["trigger", "started_at", "fetched", "created", "skipped",
                  "sources_processed", "error_count", "errors"]:
            assert k in run, f"missing {k} in run"
        assert isinstance(run["errors"], list)


# --- Auto-publish toggle ---
def test_auto_publish_toggle(admin_headers):
    srcs = requests.get(f"{API}/admin/sources", headers=admin_headers).json()
    assert len(srcs) > 0
    sid = srcs[0]["id"]
    original = srcs[0].get("auto_publish", False)
    r = requests.patch(f"{API}/admin/sources/{sid}/auto-publish", headers=admin_headers)
    assert r.status_code == 200
    data = r.json()
    assert "auto_publish" in data
    assert data["auto_publish"] == (not original)
    # Toggle back
    r2 = requests.patch(f"{API}/admin/sources/{sid}/auto-publish", headers=admin_headers)
    assert r2.status_code == 200
    assert r2.json()["auto_publish"] == original


# --- Article status filter ---
def test_admin_articles_status_filter(admin_headers):
    for status in ["published", "pending", "rejected"]:
        r = requests.get(f"{API}/admin/articles", headers=admin_headers, params={"status": status})
        assert r.status_code == 200
        arts = r.json()
        for a in arts:
            assert a.get("status") == status


# --- Ingested articles have proper metadata ---
def test_ingested_articles_metadata(admin_headers):
    r = requests.get(f"{API}/admin/articles", headers=admin_headers)
    assert r.status_code == 200
    all_arts = r.json()
    ingested = [a for a in all_arts if a.get("auto_ingested")]
    if not ingested:
        pytest.skip("No auto_ingested articles yet")
    a = ingested[0]
    assert a.get("is_demo") is False
    assert a.get("auto_ingested") is True
    assert a.get("source_url", "").startswith("http")
    assert a.get("source_name")
    content = a.get("content", {})
    for k in ["what_happened", "why_it_matters", "the_science", "what_comes_next", "limitations"]:
        assert k in content, f"missing content.{k}"
    assert isinstance(a.get("topics"), list)


# --- Pending NOT on public site ---
def test_pending_not_public(admin_headers):
    pending = requests.get(f"{API}/admin/articles", headers=admin_headers,
                           params={"status": "pending"}).json()
    if not pending:
        pytest.skip("No pending articles")
    slug = pending[0]["slug"]
    r = requests.get(f"{API}/articles/{slug}")
    assert r.status_code == 404


# --- Approve/reject action on a pending article ---
def test_approve_reject_action(admin_headers):
    pending = requests.get(f"{API}/admin/articles", headers=admin_headers,
                           params={"status": "pending"}).json()
    if len(pending) < 2:
        pytest.skip("Need at least 2 pending articles")
    # Approve one
    slug1 = pending[0]["slug"]
    r = requests.patch(f"{API}/admin/articles/{slug1}/action",
                       params={"action": "approve"}, headers=admin_headers)
    assert r.status_code == 200
    check = requests.get(f"{API}/articles/{slug1}")
    assert check.status_code == 200
    assert check.json()["status"] == "published"
    # Reject one
    slug2 = pending[1]["slug"]
    r2 = requests.patch(f"{API}/admin/articles/{slug2}/action",
                        params={"action": "reject"}, headers=admin_headers)
    assert r2.status_code == 200
    admin_check = requests.get(f"{API}/admin/articles", headers=admin_headers,
                               params={"status": "rejected"}).json()
    assert any(a["slug"] == slug2 for a in admin_check)


# --- Run endpoint returns immediately ---
def test_run_endpoint_returns_immediately(admin_headers):
    start = time.time()
    r = requests.post(f"{API}/admin/ingest/run", headers=admin_headers)
    duration = time.time() - start
    assert r.status_code == 200
    assert duration < 5, f"took {duration}s - not background"
    assert "message" in r.json()


# --- Requires admin ---
def test_ingest_requires_admin():
    r = requests.post(f"{API}/admin/ingest/run")
    assert r.status_code == 401
    r2 = requests.get(f"{API}/admin/ingest/runs")
    assert r2.status_code == 401


# --- Dedupe: run again, expect skipped > 0 ---
@pytest.mark.slow
def test_dedupe_second_run(admin_headers):
    prev = requests.get(f"{API}/admin/ingest/runs", headers=admin_headers).json()
    prev_count = len(prev)
    r = requests.post(f"{API}/admin/ingest/run", headers=admin_headers)
    assert r.status_code == 200
    run = _wait_for_new_run(admin_headers, prev_count, timeout=300)
    # After previous run in dev, most items should be dedupe-skipped
    assert run["skipped"] > 0, f"expected skipped>0 got {run}"
    # Other sources should still process even if some errored
    assert run["sources_processed"] > 0
    # error_count should exist
    assert "error_count" in run
