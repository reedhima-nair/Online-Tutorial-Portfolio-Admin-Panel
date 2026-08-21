"""
routes/tutorials.py
--------------------
Full CRUD for tutorials - the core content type of the platform.
Supports thumbnail image, video file, and PDF notes uploads, plus
search, category/status/difficulty filters, and pagination.
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from database import get_db_connection, log_activity
from utils.helpers import login_required, save_upload, delete_upload, paginate

tutorials_bp = Blueprint("tutorials", __name__, url_prefix="/tutorials")


def _get_categories():
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM categories ORDER BY name ASC")
            return cursor.fetchall()
    finally:
        conn.close()


@tutorials_bp.route("/")
@login_required
def index():
    search = request.args.get("search", "").strip()
    category_id = request.args.get("category", "")
    status = request.args.get("status", "")
    difficulty = request.args.get("difficulty", "")
    page = request.args.get("page", 1, type=int)
    per_page = 8

    conditions = []
    params = []

    if search:
        conditions.append("t.title LIKE %s")
        params.append(f"%{search}%")
    if category_id:
        conditions.append("t.category_id = %s")
        params.append(category_id)
    if status:
        conditions.append("t.status = %s")
        params.append(status)
    if difficulty:
        conditions.append("t.difficulty = %s")
        params.append(difficulty)

    where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""

    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(f"SELECT COUNT(*) AS total FROM tutorials t {where_clause}", params)
            total = cursor.fetchone()["total"]
            pg = paginate(total, page, per_page)

            query = f"""
                SELECT t.*, c.name AS category_name
                FROM tutorials t
                LEFT JOIN categories c ON t.category_id = c.id
                {where_clause}
                ORDER BY t.id DESC
                LIMIT %s OFFSET %s
            """
            cursor.execute(query, params + [per_page, pg["offset"]])
            tutorials = cursor.fetchall()
    finally:
        conn.close()

    return render_template(
        "tutorials.html",
        tutorials=tutorials,
        categories=_get_categories(),
        search=search,
        category_id=category_id,
        status=status,
        difficulty=difficulty,
        pg=pg,
    )


@tutorials_bp.route("/add", methods=["GET", "POST"])
@login_required
def add():
    if request.method == "POST":
        form = request.form
        try:
            thumbnail = save_upload(request.files.get("thumbnail"), "thumbnails")
            video_file = save_upload(request.files.get("video_file"), "videos")
            pdf_file = save_upload(request.files.get("pdf_file"), "pdfs")
        except ValueError as e:
            flash(str(e), "danger")
            return render_template("add_tutorial.html", categories=_get_categories(), form=form)

        conn = get_db_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    """INSERT INTO tutorials
                       (title, description, category_id, difficulty, instructor_name,
                        duration, thumbnail, video_file, pdf_file, tags, publish_date, status)
                       VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                    (
                        form.get("title", "").strip(),
                        form.get("description", ""),
                        form.get("category_id") or None,
                        form.get("difficulty", "Beginner"),
                        form.get("instructor_name", "").strip(),
                        form.get("duration", "").strip(),
                        thumbnail,
                        video_file,
                        pdf_file,
                        form.get("tags", "").strip(),
                        form.get("publish_date") or None,
                        form.get("status", "Draft"),
                    ),
                )
            log_activity(session.get("admin_id"), f"Added tutorial '{form.get('title')}'")
            flash("Tutorial added successfully.", "success")
            return redirect(url_for("tutorials.index"))
        finally:
            conn.close()

    return render_template("add_tutorial.html", categories=_get_categories(), form={})


@tutorials_bp.route("/edit/<int:tid>", methods=["GET", "POST"])
@login_required
def edit(tid):
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM tutorials WHERE id = %s", (tid,))
            tutorial = cursor.fetchone()
            if not tutorial:
                flash("Tutorial not found.", "danger")
                return redirect(url_for("tutorials.index"))

            if request.method == "POST":
                form = request.form
                thumbnail = tutorial["thumbnail"]
                video_file = tutorial["video_file"]
                pdf_file = tutorial["pdf_file"]

                try:
                    if request.files.get("thumbnail") and request.files["thumbnail"].filename:
                        new_thumb = save_upload(request.files["thumbnail"], "thumbnails")
                        delete_upload(thumbnail)
                        thumbnail = new_thumb
                    if request.files.get("video_file") and request.files["video_file"].filename:
                        new_video = save_upload(request.files["video_file"], "videos")
                        delete_upload(video_file)
                        video_file = new_video
                    if request.files.get("pdf_file") and request.files["pdf_file"].filename:
                        new_pdf = save_upload(request.files["pdf_file"], "pdfs")
                        delete_upload(pdf_file)
                        pdf_file = new_pdf
                except ValueError as e:
                    flash(str(e), "danger")
                    return render_template("edit_tutorial.html", tutorial=tutorial, categories=_get_categories())

                cursor.execute(
                    """UPDATE tutorials SET
                       title=%s, description=%s, category_id=%s, difficulty=%s,
                       instructor_name=%s, duration=%s, thumbnail=%s, video_file=%s,
                       pdf_file=%s, tags=%s, publish_date=%s, status=%s
                       WHERE id=%s""",
                    (
                        form.get("title", "").strip(),
                        form.get("description", ""),
                        form.get("category_id") or None,
                        form.get("difficulty", "Beginner"),
                        form.get("instructor_name", "").strip(),
                        form.get("duration", "").strip(),
                        thumbnail,
                        video_file,
                        pdf_file,
                        form.get("tags", "").strip(),
                        form.get("publish_date") or None,
                        form.get("status", "Draft"),
                        tid,
                    ),
                )
                log_activity(session.get("admin_id"), f"Edited tutorial '{form.get('title')}'")
                flash("Tutorial updated successfully.", "success")
                return redirect(url_for("tutorials.index"))
    finally:
        conn.close()

    return render_template("edit_tutorial.html", tutorial=tutorial, categories=_get_categories())


@tutorials_bp.route("/view/<int:tid>")
@login_required
def view(tid):
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                """SELECT t.*, c.name AS category_name FROM tutorials t
                   LEFT JOIN categories c ON t.category_id = c.id WHERE t.id = %s""",
                (tid,),
            )
            tutorial = cursor.fetchone()
            if not tutorial:
                flash("Tutorial not found.", "danger")
                return redirect(url_for("tutorials.index"))

            cursor.execute(
                """SELECT cm.*, s.name AS student_name FROM comments cm
                   LEFT JOIN students s ON cm.student_id = s.id
                   WHERE cm.tutorial_id = %s ORDER BY cm.created_at DESC""",
                (tid,),
            )
            comments = cursor.fetchall()
    finally:
        conn.close()

    return render_template("view_tutorial.html", tutorial=tutorial, comments=comments)


@tutorials_bp.route("/delete/<int:tid>")
@login_required
def delete(tid):
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM tutorials WHERE id = %s", (tid,))
            tutorial = cursor.fetchone()
            if tutorial:
                delete_upload(tutorial["thumbnail"])
                delete_upload(tutorial["video_file"])
                delete_upload(tutorial["pdf_file"])
                cursor.execute("DELETE FROM tutorials WHERE id = %s", (tid,))
                log_activity(session.get("admin_id"), f"Deleted tutorial '{tutorial['title']}'")
                flash("Tutorial deleted successfully.", "success")
    finally:
        conn.close()

    return redirect(url_for("tutorials.index"))
