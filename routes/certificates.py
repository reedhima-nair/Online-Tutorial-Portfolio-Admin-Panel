"""
routes/certificates.py
-----------------------
Full CRUD for certificates displayed on the public profile.
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from database import get_db_connection, log_activity
from utils.helpers import login_required, save_upload, delete_upload, paginate

certificates_bp = Blueprint("certificates", __name__, url_prefix="/certificates")


@certificates_bp.route("/")
@login_required
def index():
    page = request.args.get("page", 1, type=int)
    per_page = 8

    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) AS total FROM certificates")
            total = cursor.fetchone()["total"]
            pg = paginate(total, page, per_page)

            cursor.execute(
                "SELECT * FROM certificates ORDER BY issue_date DESC LIMIT %s OFFSET %s",
                (per_page, pg["offset"]),
            )
            certificates = cursor.fetchall()
    finally:
        conn.close()

    return render_template("certificates.html", certificates=certificates, pg=pg)


@certificates_bp.route("/add", methods=["POST"])
@login_required
def add():
    form = request.form
    try:
        image = save_upload(request.files.get("image"), "certificates")
    except ValueError as e:
        flash(str(e), "danger")
        return redirect(url_for("certificates.index"))

    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                """INSERT INTO certificates (title, organization, issue_date, image)
                   VALUES (%s,%s,%s,%s)""",
                (
                    form.get("title", "").strip(),
                    form.get("organization", "").strip(),
                    form.get("issue_date") or None,
                    image,
                ),
            )
        log_activity(session.get("admin_id"), f"Added certificate '{form.get('title')}'")
        flash("Certificate added successfully.", "success")
    finally:
        conn.close()

    return redirect(url_for("certificates.index"))


@certificates_bp.route("/edit/<int:cid>", methods=["POST"])
@login_required
def edit(cid):
    form = request.form
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM certificates WHERE id = %s", (cid,))
            certificate = cursor.fetchone()
            if not certificate:
                flash("Certificate not found.", "danger")
                return redirect(url_for("certificates.index"))

            image = certificate["image"]
            image_file = request.files.get("image")
            if image_file and image_file.filename:
                try:
                    new_image = save_upload(image_file, "certificates")
                    delete_upload(image)
                    image = new_image
                except ValueError as e:
                    flash(str(e), "danger")
                    return redirect(url_for("certificates.index"))

            cursor.execute(
                """UPDATE certificates SET title=%s, organization=%s, issue_date=%s, image=%s
                   WHERE id=%s""",
                (
                    form.get("title", "").strip(),
                    form.get("organization", "").strip(),
                    form.get("issue_date") or None,
                    image,
                    cid,
                ),
            )
        log_activity(session.get("admin_id"), f"Edited certificate '{form.get('title')}'")
        flash("Certificate updated successfully.", "success")
    finally:
        conn.close()

    return redirect(url_for("certificates.index"))


@certificates_bp.route("/delete/<int:cid>")
@login_required
def delete(cid):
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM certificates WHERE id = %s", (cid,))
            certificate = cursor.fetchone()
            if certificate:
                delete_upload(certificate["image"])
                cursor.execute("DELETE FROM certificates WHERE id = %s", (cid,))
                log_activity(session.get("admin_id"), f"Deleted certificate '{certificate['title']}'")
                flash("Certificate deleted.", "success")
    finally:
        conn.close()

    return redirect(url_for("certificates.index"))
