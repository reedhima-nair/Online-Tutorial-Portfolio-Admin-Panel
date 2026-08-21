"""
config.py
---------
Central configuration for the Flask application.
Keeping configuration in one place makes it easy to change database
credentials, secret keys, and upload settings without touching the
rest of the codebase.
"""

import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    # ------------------------------------------------------------------
    # General Flask settings
    # ------------------------------------------------------------------
    # IMPORTANT: change this secret key before deploying to production.
    SECRET_KEY = os.environ.get("SECRET_KEY", "change-this-secret-key-in-production")

    # ------------------------------------------------------------------
    # MySQL database settings (default XAMPP values)
    # ------------------------------------------------------------------
    MYSQL_HOST = os.environ.get("MYSQL_HOST", "localhost")
    MYSQL_USER = os.environ.get("MYSQL_USER", "root")
    MYSQL_PASSWORD = os.environ.get("MYSQL_PASSWORD", "")  # default XAMPP has no password
    MYSQL_DB = os.environ.get("MYSQL_DB", "tutorial_admin")
    MYSQL_PORT = int(os.environ.get("MYSQL_PORT", 3306))

    # ------------------------------------------------------------------
    # File upload settings
    # ------------------------------------------------------------------
    UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")
    MAX_CONTENT_LENGTH = 100 * 1024 * 1024  # 100 MB max upload size (covers video files)

    ALLOWED_IMAGE_EXT = {"png", "jpg", "jpeg", "gif", "webp"}
    ALLOWED_VIDEO_EXT = {"mp4", "webm", "mov", "avi"}
    ALLOWED_PDF_EXT = {"pdf"}

    # Sub-folders inside /static/uploads/ for each type of content
    UPLOAD_SUBFOLDERS = {
        "thumbnails": "thumbnails",
        "videos": "videos",
        "pdfs": "pdfs",
        "categories": "categories",
        "projects": "projects",
        "certificates": "certificates",
        "profile": "profile",
        "settings": "settings",
    }

    # ------------------------------------------------------------------
    # Session settings
    # ------------------------------------------------------------------
    PERMANENT_SESSION_LIFETIME_DAYS = 7  # "remember login until logout"

    # ------------------------------------------------------------------
    # Pagination
    # ------------------------------------------------------------------
    ITEMS_PER_PAGE = 8
