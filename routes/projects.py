"""
routes/projects.py
-------------------
Full CRUD for portfolio projects (used on the public "Projects" page).
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from database import get_db_connection, log_activity
from utils.helpers import login_required, save_upload, delete_upload, paginate

projects_bp = Blueprint("projects", __name__, url_prefix="/projects")


@projects_bp.route("/")
@login_required
def index():
    page = request.args.get("page", 1, type=int)
    per_page = 8

    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) AS total FROM projects")
            total = cursor.fetchone()["total"]
            pg = paginate(total, page, per_page)

            cursor.execute(
                "SELECT * FROM projects ORDER BY id DESC LIMIT %s OFFSET %s",
                (per_page, pg["offset"]),
            )
            projects = cursor.fetchall()
    finally:
        conn.close()

    return render_template("projects.html", projects=projects, pg=pg)


@projects_bp.route("/add", methods=["POST"])
@login_required
def add():
    form = request.form
    try:
        image = save_upload(request.files.get("image"), "projects")
    except ValueError as e:
        flash(str(e), "danger")
        return redirect(url_for("projects.index"))

    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                """INSERT INTO projects (title, description, image, github_link, live_link)
                   VALUES (%s,%s,%s,%s,%s)""",
                (
                    form.get("title", "").strip(),
                    form.get("description", "").strip(),
                    image,
                    form.get("github_link", "").strip(),
                    form.get("live_link", "").strip(),
                ),
            )
        log_activity(session.get("admin_id"), f"Added project '{form.get('title')}'")
        flash("Project added successfully.", "success")
    finally:
        conn.close()

    return redirect(url_for("projects.index"))


@projects_bp.route("/edit/<int:pid>", methods=["POST"])
@login_required
def edit(pid):
    form = request.form
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM projects WHERE id = %s", (pid,))
            project = cursor.fetchone()
            if not project:
                flash("Project not found.", "danger")
                return redirect(url_for("projects.index"))

            image = project["image"]
            image_file = request.files.get("image")
            if image_file and image_file.filename:
                try:
                    new_image = save_upload(image_file, "projects")
                    delete_upload(image)
                    image = new_image
                except ValueError as e:
                    flash(str(e), "danger")
                    return redirect(url_for("projects.index"))

            cursor.execute(
                """UPDATE projects SET title=%s, description=%s, image=%s,
                   github_link=%s, live_link=%s WHERE id=%s""",
                (
                    form.get("title", "").strip(),
                    form.get("description", "").strip(),
                    image,
                    form.get("github_link", "").strip(),
                    form.get("live_link", "").strip(),
                    pid,
                ),
            )
        log_activity(session.get("admin_id"), f"Edited project '{form.get('title')}'")
        flash("Project updated successfully.", "success")
    finally:
        conn.close()

    return redirect(url_for("projects.index"))


@projects_bp.route("/delete/<int:pid>")
@login_required
def delete(pid):
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM projects WHERE id = %s", (pid,))
            project = cursor.fetchone()
            if project:
                delete_upload(project["image"])
                cursor.execute("DELETE FROM projects WHERE id = %s", (pid,))
                log_activity(session.get("admin_id"), f"Deleted project '{project['title']}'")
                flash("Project deleted.", "success")
    finally:
        conn.close()

    return redirect(url_for("projects.index"))
