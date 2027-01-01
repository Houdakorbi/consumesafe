"""ConsumeSafe Flask application factory."""
from __future__ import annotations

import os
import time
from pathlib import Path

from flask import Flask, Response, g, jsonify, render_template, request
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

from .catalog import Catalog

MAX_QUERY_LENGTH = 100
DEFAULT_DATA = Path(__file__).resolve().parent.parent / "data" / "products.json"

REQUESTS = Counter("consumesafe_http_requests_total", "HTTP requests", ["method", "endpoint", "status"])
LATENCY = Histogram("consumesafe_http_request_seconds", "Request latency", ["endpoint"])
SEARCHES = Counter("consumesafe_searches_total", "Product searches", ["result"])


def create_app(data_path: str | None = None) -> Flask:
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 16 * 1024
    catalog = Catalog.from_file(data_path or os.environ.get("CONSUMESAFE_DATA", DEFAULT_DATA))
    app.extensions["catalog"] = catalog

    @app.before_request
    def _start_timer():
        g.start = time.perf_counter()

    @app.after_request
    def _security_headers_and_metrics(resp: Response):
        resp.headers["Content-Security-Policy"] = (
            "default-src 'self'; style-src 'self'; script-src 'self'; img-src 'self' data:; "
            "frame-ancestors 'none'; base-uri 'self'; form-action 'self'"
        )
        resp.headers["X-Content-Type-Options"] = "nosniff"
        resp.headers["X-Frame-Options"] = "DENY"
        resp.headers["Referrer-Policy"] = "no-referrer"
        resp.headers["Permissions-Policy"] = "geolocation=(), camera=(), microphone=()"
        endpoint = request.endpoint or "unknown"
        if endpoint != "metrics":
            REQUESTS.labels(request.method, endpoint, resp.status_code).inc()
            LATENCY.labels(endpoint).observe(time.perf_counter() - g.get("start", time.perf_counter()))
        return resp

    def _read_query() -> str:
        return (request.args.get("q") or "").strip()[:MAX_QUERY_LENGTH]

    @app.get("/")
    def index():
        query = _read_query()
        result = catalog.search(query) if query else None
        if result is not None:
            SEARCHES.labels("boycotted" if result.boycotted else "clear").inc()
        return render_template(
            "index.html",
            query=query,
            result=result,
            categories=catalog.categories(),
            source=catalog.source,
        )

    @app.get("/api/check")
    def api_check():
        query = _read_query()
        if not query:
            return jsonify(error="missing query parameter 'q'"), 400
        result = catalog.search(query)
        SEARCHES.labels("boycotted" if result.boycotted else "clear").inc()
        return jsonify(
            query=result.query,
            boycotted=result.match is None,
            brand=result.match["brand"] if result.match else None,
            category=result.match["category"] if result.match else None,
            alternatives=result.alternatives,
            suggestions=result.suggestions,
        )

    @app.get("/healthz")
    def healthz():
        return jsonify(status="ok")

    @app.get("/metrics")
    def metrics():
        return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)

    @app.errorhandler(404)
    def not_found(_):
        return render_template("404.html"), 404

    return app
