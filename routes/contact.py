"""
routes/contact.py
------------------
Manages messages submitted through the public contact form.
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from database import get_db_connection, log_activity
from utils.helpers import login_required, paginate

contact_bp = Blueprint("contact", __name__, url_prefix="/contact")


@contact_bp.route("/")
@login_required
def index():
    page = request.args.get("page", 1, type=int)
    per_page = 8

    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) AS total FROM contact_messages")
            total = cursor.fetchone()["total"]
            pg = paginate(total, page, per_page)

            cursor.execute(
                "SELECT * FROM contact_messages ORDER BY created_at DESC LIMIT %s OFFSET %s",
                (per_page, pg["offset"]),
            )
            messages = cursor.fetchall()
    finally:
        conn.close()

    return render_template("contact.html", messages=messages, pg=pg)


@contact_bp.route("/read/<int:mid>")
@login_required
def mark_read(mid):
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("UPDATE contact_messages SET is_read = 1 WHERE id = %s", (mid,))
        flash("Message marked as read.", "success")
    finally:
        conn.close()
    return redirect(url_for("contact.index"))


@contact_bp.route("/delete/<int:mid>")
@login_required
def delete(mid):
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("DELETE FROM contact_messages WHERE id = %s", (mid,))
        log_activity(session.get("admin_id"), f"Deleted contact message #{mid}")
        flash("Message deleted.", "success")
    finally:
        conn.close()
    return redirect(url_for("contact.index"))
