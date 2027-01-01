"""Tests for the product search feature (Houda)."""
from app.catalog import Catalog, normalize

SAMPLE = {
    "source": "test",
    "boycotted": [
        {"id": "t1", "brand": "Brand Cola", "products": ["Brand Cola Zero"],
         "category": "soft-drinks", "reason": "test"},
    ],
}


def test_normalize_strips_accents_case_and_spaces():
    assert normalize("  Café  NOIR ") == "cafe noir"


def test_exact_brand_match():
    result = Catalog(SAMPLE).search("brand cola")
    assert result.boycotted
    assert result.match["id"] == "t1"


def test_product_name_match():
    assert Catalog(SAMPLE).search("Brand Cola Zero").boycotted


def test_partial_match_with_extra_words():
    assert Catalog(SAMPLE).search("brand cola 33cl").boycotted


def test_fuzzy_match_tolerates_typo():
    assert Catalog(SAMPLE).search("brand colla").boycotted


def test_unknown_product_is_not_boycotted():
    result = Catalog(SAMPLE).search("something else")
    assert not result.boycotted
    assert result.match is None


def test_empty_query():
    assert not Catalog(SAMPLE).search("   ").boycotted


def test_home_page(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert b"ConsumeSafe" in resp.data


def test_search_page_highlights_boycotted(client):
    resp = client.get("/?q=Example+Cola")
    assert resp.status_code == 200
    assert "Boycotté".encode() in resp.data


def test_search_page_clear_product(client):
    resp = client.get("/?q=harissa")
    assert "Non listé".encode() in resp.data


def test_search_query_is_html_escaped(client):
    resp = client.get("/?q=<script>alert(1)</script>")
    assert b"<script>alert(1)</script>" not in resp.data
