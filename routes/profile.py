"""
routes/profile.py
------------------
Lets the logged-in admin update their name, email, password, and
profile photo.
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
from database import get_db_connection, log_activity
from utils.helpers import login_required, save_upload, delete_upload

profile_bp = Blueprint("profile", __name__, url_prefix="/profile")


@profile_bp.route("/", methods=["GET", "POST"])
@login_required
def index():
    admin_id = session.get("admin_id")
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            if request.method == "POST":
                form = request.form
                cursor.execute("SELECT * FROM admin WHERE id = %s", (admin_id,))
                admin = cursor.fetchone()

                photo = admin["photo"]
                photo_file = request.files.get("photo")
                if photo_file and photo_file.filename:
                    try:
                        new_photo = save_upload(photo_file, "profile")
                        delete_upload(photo)
                        photo = new_photo
                    except ValueError as e:
                        flash(str(e), "danger")
                        return redirect(url_for("profile.index"))

                name = form.get("name", "").strip()
                email = form.get("email", "").strip()

                cursor.execute(
                    "UPDATE admin SET name=%s, email=%s, photo=%s WHERE id=%s",
                    (name, email, photo, admin_id),
                )

                # Optional password change
                current_password = form.get("current_password", "")
                new_password = form.get("new_password", "")
                confirm_password = form.get("confirm_password", "")

                if new_password:
                    if not check_password_hash(admin["password"], current_password):
                        flash("Current password is incorrect. Password was not changed.", "danger")
                    elif new_password != confirm_password:
                        flash("New passwords do not match. Password was not changed.", "danger")
                    elif len(new_password) < 6:
                        flash("New password must be at least 6 characters.", "danger")
                    else:
                        cursor.execute(
                            "UPDATE admin SET password=%s WHERE id=%s",
                            (generate_password_hash(new_password), admin_id),
                        )
                        flash("Password updated successfully.", "success")

                session["admin_name"] = name
                session["admin_photo"] = photo
                log_activity(admin_id, "Updated profile")
                flash("Profile updated successfully.", "success")
                return redirect(url_for("profile.index"))

            cursor.execute("SELECT * FROM admin WHERE id = %s", (admin_id,))
            admin = cursor.fetchone()
    finally:
        conn.close()

    return render_template("profile.html", admin=admin)
