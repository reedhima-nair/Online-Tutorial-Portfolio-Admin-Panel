"""
routes/settings.py
-------------------
Site-wide settings: name, logo, footer text, contact details, and
social media links. Stored as a single row in the `settings` table.
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from database import get_db_connection, log_activity
from utils.helpers import login_required, save_upload, delete_upload

settings_bp = Blueprint("settings", __name__, url_prefix="/settings")


@settings_bp.route("/", methods=["GET", "POST"])
@login_required
def index():
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM settings LIMIT 1")
            settings = cursor.fetchone()

            if request.method == "POST":
                form = request.form
                logo = settings["logo"] if settings else None
                logo_file = request.files.get("logo")
                if logo_file and logo_file.filename:
                    try:
                        new_logo = save_upload(logo_file, "settings")
                        delete_upload(logo)
                        logo = new_logo
                    except ValueError as e:
                        flash(str(e), "danger")
                        return redirect(url_for("settings.index"))

                if settings:
                    cursor.execute(
                        """UPDATE settings SET site_name=%s, logo=%s, footer_text=%s,
                           contact_email=%s, phone=%s, address=%s, facebook=%s,
                           twitter=%s, instagram=%s, linkedin=%s, youtube=%s
                           WHERE id=%s""",
                        (
                            form.get("site_name", "").strip(),
                            logo,
                            form.get("footer_text", "").strip(),
                            form.get("contact_email", "").strip(),
                            form.get("phone", "").strip(),
                            form.get("address", "").strip(),
                            form.get("facebook", "").strip(),
                            form.get("twitter", "").strip(),
                            form.get("instagram", "").strip(),
                            form.get("linkedin", "").strip(),
                            form.get("youtube", "").strip(),
                            settings["id"],
                        ),
                    )
                else:
                    cursor.execute(
                        """INSERT INTO settings
                           (site_name, logo, footer_text, contact_email, phone, address,
                            facebook, twitter, instagram, linkedin, youtube)
                           VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                        (
                            form.get("site_name", "").strip(),
                            logo,
                            form.get("footer_text", "").strip(),
                            form.get("contact_email", "").strip(),
                            form.get("phone", "").strip(),
                            form.get("address", "").strip(),
                            form.get("facebook", "").strip(),
                            form.get("twitter", "").strip(),
                            form.get("instagram", "").strip(),
                            form.get("linkedin", "").strip(),
                            form.get("youtube", "").strip(),
                        ),
                    )
                log_activity(session.get("admin_id"), "Updated site settings")
                flash("Settings updated successfully.", "success")
                return redirect(url_for("settings.index"))
    finally:
        conn.close()

    return render_template("settings.html", settings=settings)
