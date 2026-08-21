"""
routes/categories.py
---------------------
Full CRUD for tutorial categories.
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash
from database import get_db_connection, log_activity
from utils.helpers import login_required, save_upload, delete_upload, paginate
from flask import session

categories_bp = Blueprint("categories", __name__, url_prefix="/categories")


@categories_bp.route("/")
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
                cursor.execute("SELECT COUNT(*) AS total FROM categories WHERE name LIKE %s", (like,))
            else:
                cursor.execute("SELECT COUNT(*) AS total FROM categories")
            total = cursor.fetchone()["total"]
            pg = paginate(total, page, per_page)

            if search:
                like = f"%{search}%"
                cursor.execute(
                    "SELECT * FROM categories WHERE name LIKE %s ORDER BY id DESC LIMIT %s OFFSET %s",
                    (like, per_page, pg["offset"]),
                )
            else:
                cursor.execute(
                    "SELECT * FROM categories ORDER BY id DESC LIMIT %s OFFSET %s",
                    (per_page, pg["offset"]),
                )
            categories = cursor.fetchall()
    finally:
        conn.close()

    return render_template("categories.html", categories=categories, search=search, pg=pg)


@categories_bp.route("/add", methods=["POST"])
@login_required
def add():
    name = request.form.get("name", "").strip()
    description = request.form.get("description", "").strip()
    image_file = request.files.get("image")

    if not name:
        flash("Category name is required.", "danger")
        return redirect(url_for("categories.index"))

    try:
        image_path = save_upload(image_file, "categories")
    except ValueError as e:
        flash(str(e), "danger")
        return redirect(url_for("categories.index"))

    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "INSERT INTO categories (name, image, description) VALUES (%s, %s, %s)",
                (name, image_path, description),
            )
        log_activity(session.get("admin_id"), f"Added category '{name}'")
        flash("Category added successfully.", "success")
    except Exception as e:
        flash(f"Could not add category: {e}", "danger")
    finally:
        conn.close()

    return redirect(url_for("categories.index"))


@categories_bp.route("/edit/<int:cat_id>", methods=["POST"])
@login_required
def edit(cat_id):
    name = request.form.get("name", "").strip()
    description = request.form.get("description", "").strip()
    image_file = request.files.get("image")

    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM categories WHERE id = %s", (cat_id,))
            category = cursor.fetchone()
            if not category:
                flash("Category not found.", "danger")
                return redirect(url_for("categories.index"))

            image_path = category["image"]
            if image_file and image_file.filename:
                try:
                    new_path = save_upload(image_file, "categories")
                    if new_path:
                        delete_upload(image_path)
                        image_path = new_path
                except ValueError as e:
                    flash(str(e), "danger")
                    return redirect(url_for("categories.index"))

            cursor.execute(
                "UPDATE categories SET name=%s, image=%s, description=%s WHERE id=%s",
                (name, image_path, description, cat_id),
            )
        log_activity(session.get("admin_id"), f"Edited category '{name}'")
        flash("Category updated successfully.", "success")
    finally:
        conn.close()

    return redirect(url_for("categories.index"))


@categories_bp.route("/delete/<int:cat_id>")
@login_required
def delete(cat_id):
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM categories WHERE id = %s", (cat_id,))
            category = cursor.fetchone()
            if category:
                delete_upload(category["image"])
                cursor.execute("DELETE FROM categories WHERE id = %s", (cat_id,))
                log_activity(session.get("admin_id"), f"Deleted category '{category['name']}'")
                flash("Category deleted.", "success")
    except Exception as e:
        flash(f"Could not delete category (it may be used by tutorials): {e}", "danger")
    finally:
        conn.close()

    return redirect(url_for("categories.index"))
