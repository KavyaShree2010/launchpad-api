"""Configuration for each environment.

Secrets are never hard-coded: in production they come from environment variables,
which on AWS are loaded from SSM Parameter Store when the container starts.
"""

import os
from datetime import timedelta


class Config:
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=1)
    JSON_SORT_KEYS = False
    APP_VERSION = os.getenv("APP_VERSION", "dev")


class DevelopmentConfig(Config):
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "sqlite:///launchpad-dev.db")
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "dev-only-secret-change-me-0123456789")


class TestingConfig(Config):
    TESTING = True
    # CI sets TEST_DATABASE_URL to a real Postgres; locally tests use in-memory SQLite.
    SQLALCHEMY_DATABASE_URI = os.getenv("TEST_DATABASE_URL", "sqlite:///:memory:")
    JWT_SECRET_KEY = "test-secret-key-that-is-long-enough-123"


class ProductionConfig(Config):
    DEBUG = False

    def __init__(self):
        # Fail fast at startup if a required secret is missing,
        # instead of silently running with an unsafe default.
        missing = [k for k in ("DATABASE_URL", "JWT_SECRET_KEY") if not os.getenv(k)]
        if missing:
            raise RuntimeError(f"Missing required environment variables: {', '.join(missing)}")
        self.SQLALCHEMY_DATABASE_URI = os.environ["DATABASE_URL"]
        self.JWT_SECRET_KEY = os.environ["JWT_SECRET_KEY"]
        self.SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True, "pool_recycle": 300}


CONFIGS = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}
