"""ConsumeSafe Flask application."""
from __future__ import annotations

import os
from pathlib import Path

from flask import Flask, render_template, request

from .catalog import Catalog

MAX_QUERY_LENGTH = 100
DEFAULT_DATA = Path(__file__).resolve().parent.parent / "data" / "products.json"


def create_app(data_path: str | None = None) -> Flask:
    app = Flask(__name__)
    catalog = Catalog.from_file(data_path or os.environ.get("CONSUMESAFE_DATA", DEFAULT_DATA))
    app.extensions["catalog"] = catalog

    def read_query() -> str:
        return (request.args.get("q") or "").strip()[:MAX_QUERY_LENGTH]

    @app.get("/")
    def index():
        query = read_query()
        result = catalog.search(query) if query else None
        return render_template(
            "index.html",
            query=query,
            result=result,
            categories=catalog.categories(),
            source=catalog.source,
        )

    return app
