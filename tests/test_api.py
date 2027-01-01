"""Tests for the API and health endpoints (Ayoub)."""


def test_api_check_works(client):
    resp = client.get("/api/check?q=example%20cola")
    assert resp.status_code == 200
    assert "boycotted" in resp.get_json()


def test_healthz(client):
    assert client.get("/healthz").status_code == 200
