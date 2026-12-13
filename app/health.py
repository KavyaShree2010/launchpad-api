"""Health and info endpoints, used by Docker, the deploy pipeline and uptime checks."""

from flask import Blueprint, current_app, jsonify, send_from_directory
from sqlalchemy import text

from .extensions import db

bp = Blueprint("health", __name__)


@bp.get("/")
def index():
    return jsonify(
        {
            "name": "LaunchPad API",
            "version": current_app.config["APP_VERSION"],
            "docs": "/docs",
            "health": "/health",
        }
    )


@bp.get("/health")
def health():
    """Liveness + readiness: the app is up AND can reach its database."""
    try:
        db.session.execute(text("SELECT 1"))
        db_ok = True
    except Exception:
        current_app.logger.exception("Database health check failed")
        db_ok = False

    body = {
        "status": "ok" if db_ok else "degraded",
        "database": "ok" if db_ok else "unreachable",
        "version": current_app.config["APP_VERSION"],
    }
    return jsonify(body), 200 if db_ok else 503


@bp.get("/openapi.yaml")
def openapi_spec():
    return send_from_directory(current_app.static_folder, "openapi.yaml")


@bp.get("/docs")
def docs():
    # Swagger UI loaded from a CDN, pointed at our OpenAPI spec.
    return """<!doctype html>
<html><head><title>LaunchPad API docs</title>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5/swagger-ui.css"></head>
<body><div id="ui"></div>
<script src="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5/swagger-ui-bundle.js"></script>
<script>SwaggerUIBundle({url: "/openapi.yaml", dom_id: "#ui"});</script>
</body></html>"""
