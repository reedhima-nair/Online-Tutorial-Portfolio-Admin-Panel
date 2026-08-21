"""
routes/comments.py
-------------------
Moderation queue for student comments on tutorials: approve, reject, delete.
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from database import get_db_connection, log_activity
from utils.helpers import login_required, paginate

comments_bp = Blueprint("comments", __name__, url_prefix="/comments")


@comments_bp.route("/")
@login_required
def index():
    status = request.args.get("status", "")
    page = request.args.get("page", 1, type=int)
    per_page = 8

    where_clause = "WHERE cm.status = %s" if status else ""
    params = [status] if status else []

    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(f"SELECT COUNT(*) AS total FROM comments cm {where_clause}", params)
            total = cursor.fetchone()["total"]
            pg = paginate(total, page, per_page)

            cursor.execute(
                f"""SELECT cm.*, t.title AS tutorial_title, s.name AS student_name
                    FROM comments cm
                    LEFT JOIN tutorials t ON cm.tutorial_id = t.id
                    LEFT JOIN students s ON cm.student_id = s.id
                    {where_clause}
                    ORDER BY cm.created_at DESC LIMIT %s OFFSET %s""",
                params + [per_page, pg["offset"]],
            )
            comments = cursor.fetchall()
    finally:
        conn.close()

    return render_template("comments.html", comments=comments, status=status, pg=pg)


@comments_bp.route("/approve/<int:cid>")
@login_required
def approve(cid):
    _update_status(cid, "Approved")
    flash("Comment approved.", "success")
    return redirect(url_for("comments.index"))


@comments_bp.route("/reject/<int:cid>")
@login_required
def reject(cid):
    _update_status(cid, "Rejected")
    flash("Comment rejected.", "info")
    return redirect(url_for("comments.index"))


@comments_bp.route("/delete/<int:cid>")
@login_required
def delete(cid):
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("DELETE FROM comments WHERE id = %s", (cid,))
        log_activity(session.get("admin_id"), f"Deleted comment #{cid}")
        flash("Comment deleted.", "success")
    finally:
        conn.close()
    return redirect(url_for("comments.index"))


def _update_status(cid, status):
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("UPDATE comments SET status = %s WHERE id = %s", (status, cid))
        log_activity(session.get("admin_id"), f"Set comment #{cid} to {status}")
    finally:
        conn.close()
