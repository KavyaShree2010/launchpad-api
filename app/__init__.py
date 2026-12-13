"""LaunchPad API: application factory."""

import json
import logging
import os
import sys
import time
import uuid

from flask import Flask, g, request

from .config import CONFIGS
from .errors import register_error_handlers
from .extensions import db, jwt, migrate


def create_app(env=None):
    env = env or os.getenv("APP_ENV", "development")
    app = Flask(__name__)
    config_class = CONFIGS[env]
    app.config.from_object(config_class() if env == "production" else config_class)

    db.init_app(app)
    jwt.init_app(app)
    migrate.init_app(app, db, directory=os.path.join(os.path.dirname(__file__), "..", "migrations"))

    from . import auth, health, projects

    app.register_blueprint(health.bp)
    app.register_blueprint(auth.bp)
    app.register_blueprint(projects.bp)

    register_error_handlers(app, jwt)
    _setup_logging(app, env)
    return app


class JsonFormatter(logging.Formatter):
    """One JSON object per log line, so CloudWatch Logs can search and filter by field."""

    def format(self, record):
        entry = {
            "time": self.formatTime(record, "%Y-%m-%dT%H:%M:%S"),
            "level": record.levelname,
            "message": record.getMessage(),
        }
        entry.update(getattr(record, "extra_fields", {}))
        if record.exc_info:
            entry["exception"] = self.formatException(record.exc_info)
        return json.dumps(entry)


def _setup_logging(app, env):
    if env == "testing":
        return

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())
    app.logger.handlers = [handler]
    app.logger.setLevel(logging.INFO)

    @app.before_request
    def start_timer():
        g.start = time.perf_counter()
        g.request_id = request.headers.get("X-Request-ID", uuid.uuid4().hex[:12])

    @app.after_request
    def log_request(response):
        if request.path == "/health":
            return response  # health checks run constantly; don't flood the logs
        duration_ms = round((time.perf_counter() - g.get("start", time.perf_counter())) * 1000, 1)
        app.logger.info(
            "request",
            extra={
                "extra_fields": {
                    "request_id": g.get("request_id"),
                    "method": request.method,
                    "path": request.path,
                    "status": response.status_code,
                    "duration_ms": duration_ms,
                }
            },
        )
        response.headers["X-Request-ID"] = g.get("request_id", "")
        return response
