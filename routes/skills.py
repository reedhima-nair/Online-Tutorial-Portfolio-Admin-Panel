"""
routes/skills.py
-----------------
Full CRUD for skills, displayed as progress bars on the public profile.
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from database import get_db_connection, log_activity
from utils.helpers import login_required

skills_bp = Blueprint("skills", __name__, url_prefix="/skills")


@skills_bp.route("/")
@login_required
def index():
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM skills ORDER BY percentage DESC")
            skills = cursor.fetchall()
    finally:
        conn.close()

    return render_template("skills.html", skills=skills)


@skills_bp.route("/add", methods=["POST"])
@login_required
def add():
    name = request.form.get("name", "").strip()
    percentage = request.form.get("percentage", 50, type=int)
    percentage = max(0, min(100, percentage))  # clamp between 0-100

    if not name:
        flash("Skill name is required.", "danger")
        return redirect(url_for("skills.index"))

    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "INSERT INTO skills (name, percentage) VALUES (%s, %s)", (name, percentage)
            )
        log_activity(session.get("admin_id"), f"Added skill '{name}'")
        flash("Skill added successfully.", "success")
    finally:
        conn.close()

    return redirect(url_for("skills.index"))


@skills_bp.route("/edit/<int:sid>", methods=["POST"])
@login_required
def edit(sid):
    name = request.form.get("name", "").strip()
    percentage = request.form.get("percentage", 50, type=int)
    percentage = max(0, min(100, percentage))

    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "UPDATE skills SET name=%s, percentage=%s WHERE id=%s", (name, percentage, sid)
            )
        log_activity(session.get("admin_id"), f"Edited skill '{name}'")
        flash("Skill updated successfully.", "success")
    finally:
        conn.close()

    return redirect(url_for("skills.index"))


@skills_bp.route("/delete/<int:sid>")
@login_required
def delete(sid):
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("DELETE FROM skills WHERE id = %s", (sid,))
        log_activity(session.get("admin_id"), f"Deleted skill #{sid}")
        flash("Skill deleted.", "success")
    finally:
        conn.close()

    return redirect(url_for("skills.index"))
