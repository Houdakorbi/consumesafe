"""Tests for the Tunisian alternatives feature (Majda)."""
import json
from pathlib import Path

import pytest

from app import create_app
from app.catalog import Catalog

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "products.json"

SAMPLE = {
    "source": "test",
    "boycotted": [
        {"id": "t1", "brand": "Brand Cola", "products": [], "category": "soft-drinks", "reason": "test"},
        {"id": "t2", "brand": "Brand Tea", "products": [], "category": "tea", "reason": "test"},
    ],
    "alternatives": [
        {"name": "Local Soda", "brand": "Local", "category": "soft-drinks", "city": "Tunis"},
        {"name": "Local Coffee", "brand": "Local", "category": "coffee"},
    ],
}


def test_alternatives_have_same_category():
    result = Catalog(SAMPLE).search("brand cola")
    assert [a["name"] for a in result.alternatives] == ["Local Soda"]


def test_no_alternatives_for_clear_product():
    assert Catalog(SAMPLE).search("unknown thing").alternatives == []


def test_categories_are_sorted_and_unique():
    assert Catalog(SAMPLE).categories() == ["soft-drinks", "tea"]


def test_entry_without_category_does_not_crash():
    data = {"boycotted": [{"id": "t3", "brand": "Brand Juice"}]}
    catalog = Catalog(data)
    assert catalog.categories() == []
    assert catalog.search("brand juice").alternatives == []


@pytest.fixture()
def sample_client(tmp_path):
    """App running on the test data, not on data/products.json."""
    data_file = tmp_path / "products.json"
    data_file.write_text(json.dumps(SAMPLE), encoding="utf-8")
    return create_app(str(data_file)).test_client()


def test_page_shows_alternative_cards(sample_client):
    resp = sample_client.get("/?q=Brand+Cola")
    assert "Alternatives tunisiennes".encode() in resp.data
    assert b"Local Soda" in resp.data


def test_page_lists_tracked_categories(sample_client):
    resp = sample_client.get("/")
    assert "Catégories suivies".encode() in resp.data
    assert b"soft-drinks" in resp.data


def test_data_file_ids_are_unique():
    data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    ids = [e["id"] for e in data["boycotted"]]
    assert len(ids) == len(set(ids))
