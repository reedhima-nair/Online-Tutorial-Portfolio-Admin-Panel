"""
routes/students.py
-------------------
View, search, activate/block, and delete registered students.
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from database import get_db_connection, log_activity
from utils.helpers import login_required, paginate

students_bp = Blueprint("students", __name__, url_prefix="/students")


@students_bp.route("/")
@login_required
def index():
    search = request.args.get("search", "").strip()
    page = request.args.get("page", 1, type=int)
    per_page = 8

    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            if search:
                like = f"%{search}%"
                cursor.execute(
                    "SELECT COUNT(*) AS total FROM students WHERE name LIKE %s OR email LIKE %s",
                    (like, like),
                )
            else:
                cursor.execute("SELECT COUNT(*) AS total FROM students")
            total = cursor.fetchone()["total"]
            pg = paginate(total, page, per_page)

            if search:
                like = f"%{search}%"
                cursor.execute(
                    """SELECT * FROM students WHERE name LIKE %s OR email LIKE %s
                       ORDER BY registration_date DESC LIMIT %s OFFSET %s""",
                    (like, like, per_page, pg["offset"]),
                )
            else:
                cursor.execute(
                    "SELECT * FROM students ORDER BY registration_date DESC LIMIT %s OFFSET %s",
                    (per_page, pg["offset"]),
                )
            students = cursor.fetchall()
    finally:
        conn.close()

    return render_template("students.html", students=students, search=search, pg=pg)


@students_bp.route("/view/<int:sid>")
@login_required
def view(sid):
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM students WHERE id = %s", (sid,))
            student = cursor.fetchone()
            if not student:
                flash("Student not found.", "danger")
                return redirect(url_for("students.index"))

            cursor.execute(
                """SELECT cm.*, t.title AS tutorial_title FROM comments cm
                   LEFT JOIN tutorials t ON cm.tutorial_id = t.id
                   WHERE cm.student_id = %s ORDER BY cm.created_at DESC""",
                (sid,),
            )
            comments = cursor.fetchall()
    finally:
        conn.close()

    return render_template("view_student.html", student=student, comments=comments)


@students_bp.route("/toggle-status/<int:sid>")
@login_required
def toggle_status(sid):
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM students WHERE id = %s", (sid,))
            student = cursor.fetchone()
            if student:
                new_status = "Blocked" if student["status"] == "Active" else "Active"
                cursor.execute("UPDATE students SET status = %s WHERE id = %s", (new_status, sid))
                log_activity(session.get("admin_id"), f"Set student '{student['name']}' to {new_status}")
                flash(f"Student marked as {new_status}.", "success")
    finally:
        conn.close()

    return redirect(url_for("students.index"))


@students_bp.route("/delete/<int:sid>")
@login_required
def delete(sid):
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM students WHERE id = %s", (sid,))
            student = cursor.fetchone()
            if student:
                cursor.execute("DELETE FROM students WHERE id = %s", (sid,))
                log_activity(session.get("admin_id"), f"Deleted student '{student['name']}'")
                flash("Student deleted.", "success")
    finally:
        conn.close()

    return redirect(url_for("students.index"))
