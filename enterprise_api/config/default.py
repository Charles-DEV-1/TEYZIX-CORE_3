import os
from datetime import timedelta


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "change-me")
    _database_url = (
        os.getenv("DATABASE_URL")
        or os.getenv("SQLALCHEMY_DATABASE_URI")
        or "postgresql://postgres:postgres@localhost:5432/enterprise_api"
    )
    if _database_url and _database_url.startswith("postgres://"):
        _database_url = _database_url.replace("postgres://", "postgresql://", 1)
    if not _database_url.startswith("postgresql://"):
        raise RuntimeError("DATABASE_URL must use PostgreSQL, for example postgresql://user:password@localhost:5432/dbname.")
    SQLALCHEMY_DATABASE_URI = _database_url
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "jwt-secret")
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(minutes=int(os.getenv("JWT_ACCESS_MINUTES", 15)))
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=int(os.getenv("JWT_REFRESH_DAYS", 7)))
    MAIL_SERVER = os.getenv("MAIL_SERVER", "smtp.gmail.com")
    MAIL_PORT = int(os.getenv("MAIL_PORT", 587))
    MAIL_USE_TLS = True
    MAIL_USERNAME = os.getenv("MAIL_USERNAME")
    MAIL_PASSWORD = os.getenv("MAIL_PASSWORD")
    MAIL_DEFAULT_SENDER = os.getenv("MAIL_DEFAULT_SENDER", "noreply@example.com")
    REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    RATE_LIMIT = int(os.getenv("RATE_LIMIT", 100))
    # Feature flags to ease testing vs production
    REQUIRE_AUTH_FOR_PRODUCTS = os.getenv('REQUIRE_AUTH_FOR_PRODUCTS', 'true').lower() in ('1', 'true', 'yes')
    REQUIRE_ADMIN_FOR_REPORTS = os.getenv('REQUIRE_ADMIN_FOR_REPORTS', 'true').lower() in ('1', 'true', 'yes')
