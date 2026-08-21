
import os
from datetime import timedelta

from flask import Flask, render_template, session, redirect, url_for
from flask_wtf import CSRFProtect

from config import Config
from database import get_db_connection, seed_admin_account

# ----------------------------------------------------------------------
# Blueprints (one per feature module - keeps the codebase modular / MVC)
# ----------------------------------------------------------------------
from routes.auth import auth_bp
from routes.dashboard import dashboard_bp
from routes.categories import categories_bp
from routes.tutorials import tutorials_bp
from routes.students import students_bp
from routes.comments import comments_bp
from routes.contact import contact_bp
from routes.projects import projects_bp
from routes.skills import skills_bp
from routes.certificates import certificates_bp
from routes.reports import reports_bp
from routes.settings import settings_bp
from routes.profile import profile_bp


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    app.permanent_session_lifetime = timedelta(days=Config.PERMANENT_SESSION_LIFETIME_DAYS)

    # Make sure the base upload folder exists
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    # ------------------------------------------------------------------
    # Security: CSRF protection on every form (Flask-WTF)
    # ------------------------------------------------------------------
    CSRFProtect(app)

    # ------------------------------------------------------------------
    # Register blueprints
    # ------------------------------------------------------------------
    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(categories_bp)
    app.register_blueprint(tutorials_bp)
    app.register_blueprint(students_bp)
    app.register_blueprint(comments_bp)
    app.register_blueprint(contact_bp)
    app.register_blueprint(projects_bp)
    app.register_blueprint(skills_bp)
    app.register_blueprint(certificates_bp)
    app.register_blueprint(reports_bp)
    app.register_blueprint(settings_bp)
    app.register_blueprint(profile_bp)

    # ------------------------------------------------------------------
    # Context processor: makes site settings + pending counts available
    # in every template automatically (e.g. for the navbar / sidebar)
    # ------------------------------------------------------------------
    @app.context_processor
    def inject_globals():
        site_settings = None
        pending_comments = 0
        unread_messages = 0
        if session.get("admin_id"):
            conn = get_db_connection()
            try:
                with conn.cursor() as cursor:
                    cursor.execute("SELECT * FROM settings LIMIT 1")
                    site_settings = cursor.fetchone()

                    cursor.execute("SELECT COUNT(*) AS total FROM comments WHERE status='Pending'")
                    pending_comments = cursor.fetchone()["total"]

                    cursor.execute("SELECT COUNT(*) AS total FROM contact_messages WHERE is_read=0")
                    unread_messages = cursor.fetchone()["total"]
            finally:
                conn.close()
        return dict(
            site_settings=site_settings,
            pending_comments=pending_comments,
            unread_messages=unread_messages,
        )

    # ------------------------------------------------------------------
    # Error handlers: custom 404 / 500 pages
    # ------------------------------------------------------------------
    @app.errorhandler(404)
    def not_found(e):
        return render_template("404.html"), 404

    @app.errorhandler(500)
    def server_error(e):
        return render_template("500.html"), 500

    @app.errorhandler(413)
    def too_large(e):
        return render_template("500.html", message="The uploaded file is too large."), 413

    # ------------------------------------------------------------------
    # Root route -> redirect to dashboard (which redirects to login if
    # the admin is not authenticated)
    # ------------------------------------------------------------------
    @app.route("/home")
    def home_redirect():
        return redirect(url_for("dashboard.index"))

    return app


app = create_app()

if __name__ == "__main__":
    # Ensure the default admin account (admin / admin123) exists before
    # the very first request.
    with app.app_context():
        try:
            seed_admin_account()
        except Exception as exc:
            print("!! Could not seed default admin account.")
            print("!! Make sure MySQL is running and the database has been")
            print("!! imported from schema.sql. Original error:", exc)

    app.run(debug=True, host="0.0.0.0", port=5000)
