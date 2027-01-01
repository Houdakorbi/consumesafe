"""Tests for the API and health endpoints (Ayoub)."""
from pathlib import Path

WSGI_FILE = Path(__file__).resolve().parent.parent / "app" / "wsgi.py"


def test_api_boycotted_product(client):
    data = client.get("/api/check?q=example%20cola").get_json()
    assert data["boycotted"] is True
    assert data["brand"] == "Example Cola"
    assert data["category"] == "soft-drinks"
    assert len(data["alternatives"]) >= 1


def test_api_clear_product(client):
    data = client.get("/api/check?q=harissa").get_json()
    assert data["boycotted"] is False
    assert data["brand"] is None
    assert data["alternatives"] == []


def test_api_requires_query(client):
    resp = client.get("/api/check")
    assert resp.status_code == 400
    assert "error" in resp.get_json()


def test_healthz(client):
    assert client.get("/healthz").get_json() == {"status": "ok"}


def test_metrics_count_searches(client):
    client.get("/?q=example cola")
    body = client.get("/metrics").data
    assert b"consumesafe_searches_total" in body
    assert b"consumesafe_http_requests_total" in body


def test_security_headers(client):
    resp = client.get("/")
    assert "default-src 'self'" in resp.headers["Content-Security-Policy"]
    assert resp.headers["X-Frame-Options"] == "DENY"
    assert resp.headers["X-Content-Type-Options"] == "nosniff"


def test_unknown_page_returns_404(client):
    resp = client.get("/does-not-exist")
    assert resp.status_code == 404
    assert "Page introuvable".encode() in resp.data


def test_debug_mode_is_off():
    from app.wsgi import app
    assert app.debug is False
    assert "SECRET_KEY" not in WSGI_FILE.read_text(encoding="utf-8")
