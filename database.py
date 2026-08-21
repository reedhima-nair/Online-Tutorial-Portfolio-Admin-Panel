"""
database.py
-----------
Handles the MySQL database connection and one-time setup helpers.

We use PyMySQL with a DictCursor so that query results come back as
plain Python dictionaries (e.g. row["title"]) instead of tuples -
this is much easier to read in templates and beginner friendly.
"""

import pymysql
import pymysql.cursors
from werkzeug.security import generate_password_hash
from config import Config


def get_db_connection():
    """
    Opens and returns a new MySQL connection using the credentials in
    config.py. A new connection is created per-request (see app.py's
    teardown handler) which is the safest pattern for a small-to-medium
    Flask application.
    """
    connection = pymysql.connect(
        host=Config.MYSQL_HOST,
        user=Config.MYSQL_USER,
        password=Config.MYSQL_PASSWORD,
        db=Config.MYSQL_DB,
        port=Config.MYSQL_PORT,
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=True,
    )
    return connection


def seed_admin_account():
    """
    Ensures a default admin account exists so the panel can be logged
    into immediately after installation.

    Username: admin
    Password: admin123

    This runs automatically every time the app starts (it only inserts
    if the admin table is empty), so the SQL script does not need to
    contain a real password hash.
    """
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) AS total FROM admin")
            result = cursor.fetchone()
            if result["total"] == 0:
                hashed_password = generate_password_hash("admin123")
                cursor.execute(
                    """INSERT INTO admin (name, username, email, password)
                       VALUES (%s, %s, %s, %s)""",
                    ("Site Administrator", "admin", "admin@tutorialportfolio.com", hashed_password),
                )
    finally:
        conn.close()


def log_activity(admin_id, action, ip_address=None):
    """Writes an entry into the activity_logs table (simple audit trail)."""
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "INSERT INTO activity_logs (admin_id, action, ip_address) VALUES (%s, %s, %s)",
                (admin_id, action, ip_address),
            )
    finally:
        conn.close()
