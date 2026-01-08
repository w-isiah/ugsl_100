# -*- encoding: utf-8 -*-
"""
UGSL Flask App Configuration
"""

import os
from pathlib import Path
from urllib.parse import quote_plus

class Config:
    """
    Base configuration for UGSL Flask App
    """

    BASE_DIR = Path(__file__).resolve().parent

    # -------------------------
    # Security
    # -------------------------
    SECRET_KEY = os.getenv('SECRET_KEY', 'S3cret_999')

    SESSION_COOKIE_HTTPONLY = True
    REMEMBER_COOKIE_HTTPONLY = True
    REMEMBER_COOKIE_DURATION = 3600  # seconds

    # -------------------------
    # Debug
    # -------------------------
    DEBUG = os.getenv('DEBUG', 'False').lower() in ['true', '1', 'yes']

    # -------------------------
    # Users Roles / Status
    # -------------------------
    USERS_ROLES  = { 'ADMIN': 1, 'USER': 2 }
    USERS_STATUS = { 'ACTIVE': 1, 'SUSPENDED': 2 }

    # -------------------------
    # Database
    # -------------------------
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Read DB config from .env
    DB_ENGINE   = os.getenv('DB_ENGINE')
    DB_USERNAME = os.getenv('DB_USERNAME') or os.getenv('DB_USER')
    DB_PASS     = os.getenv('DB_PASS')
    DB_HOST     = os.getenv('DB_HOST', 'localhost')
    DB_PORT     = os.getenv('DB_PORT')
    DB_NAME     = os.getenv('DB_NAME')

    USE_SQLITE = True

    # Build SQLAlchemy URI
    if DB_ENGINE and DB_NAME and DB_USERNAME:
        try:
            user = quote_plus(DB_USERNAME)
            auth = f"{user}:{quote_plus(DB_PASS)}" if DB_PASS else user

            host = DB_HOST
            port = f":{DB_PORT}" if DB_PORT else ""

            SQLALCHEMY_DATABASE_URI = f"{DB_ENGINE}://{auth}@{host}{port}/{DB_NAME}"
            USE_SQLITE = False

        except Exception as e:
            print("> Database URI Error:", e)
            print("> Falling back to SQLite")

    if USE_SQLITE:
        SQLALCHEMY_DATABASE_URI = f"sqlite:///{BASE_DIR / 'db.sqlite3'}"

    # -------------------------
    # Redis / Celery
    # -------------------------
    REDIS_URL = os.getenv('REDIS_URL', 'redis://localhost:6379/0')
    CELERY_BROKER_URL     = REDIS_URL
    CELERY_RESULT_BACKEND = REDIS_URL
    CELERY_HOSTMACHINE    = "celery@app-generator"

    # -------------------------
    # Social Authentication
    # -------------------------
    SOCIAL_AUTH_GITHUB = False
    SOCIAL_AUTH_GOOGLE = False

    GITHUB_ID = os.getenv('GITHUB_ID')
    GITHUB_SECRET = os.getenv('GITHUB_SECRET')
    if GITHUB_ID and GITHUB_SECRET:
        SOCIAL_AUTH_GITHUB = True

    GOOGLE_ID = os.getenv('GOOGLE_ID')
    GOOGLE_SECRET = os.getenv('GOOGLE_SECRET')
    if GOOGLE_ID and GOOGLE_SECRET:
        SOCIAL_AUTH_GOOGLE = True

    # -------------------------
    # UGSL Video Upload Settings
    # -------------------------
    UPLOAD_FOLDER = os.getenv(
        'UPLOAD_FOLDER',
        os.path.join(BASE_DIR, 'static/uploads/videos')
    )
    MAX_CONTENT_LENGTH = int(os.getenv('MAX_CONTENT_LENGTH', 50 * 1024 * 1024))  # 50MB
    ALLOWED_VIDEO_EXTENSIONS = {'mp4', 'webm', 'mov'}

    # -------------------------
    # Dynamic Data Table (Optional)
    # -------------------------
    DYNAMIC_DATATB = {
        "products": "apps.models.Product"
    }

    # -------------------------
    # CDN Settings (Optional)
    # -------------------------
    CDN_DOMAIN = os.getenv('CDN_DOMAIN')
    CDN_HTTPS = os.getenv('CDN_HTTPS', True)


# -------------------------
# Production / Debug Config
# -------------------------
class ProductionConfig(Config):
    DEBUG = False


class DebugConfig(Config):
    DEBUG = True


# -------------------------
# Config Dictionary
# -------------------------
config_dict = {
    'Production': ProductionConfig,
    'Debug': DebugConfig
}
