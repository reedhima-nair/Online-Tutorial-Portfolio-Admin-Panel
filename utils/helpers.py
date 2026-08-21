"""
utils/helpers.py
-----------------
Reusable helper functions shared across all route modules:
  - login_required: decorator that protects admin-only pages
  - allowed_file: checks file extensions against a whitelist
  - save_upload: securely saves an uploaded file into the right folder
  - paginate: simple pagination helper for lists
"""

import os
import uuid
from functools import wraps
from flask import session, redirect, url_for, flash, request, current_app
from werkzeug.utils import secure_filename


def login_required(view_func):
    """
    Decorator that redirects unauthenticated users to the login page.
    Apply this to every route that should only be reachable by a
    logged in admin.
    """
    @wraps(view_func)
    def wrapped(*args, **kwargs):
        if not session.get("admin_id"):
            flash("Please log in to continue.", "warning")
            return redirect(url_for("auth.login", next=request.path))
        return view_func(*args, **kwargs)
    return wrapped


def allowed_file(filename, allowed_extensions):
    """Returns True if the file's extension is inside the allowed set."""
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in allowed_extensions
    )


def save_upload(file_storage, subfolder):
    """
    Securely saves an uploaded file (a werkzeug FileStorage object)
    into static/uploads/<subfolder>/ and returns the relative path
    that should be stored in the database (e.g. "uploads/thumbnails/xyz.jpg").

    Returns None if no file was supplied.
    Raises ValueError if the extension is not allowed.
    """
    if not file_storage or file_storage.filename == "":
        return None

    filename = secure_filename(file_storage.filename)
    ext = filename.rsplit(".", 1)[1].lower() if "." in filename else ""

    cfg = current_app.config
    if subfolder in ("thumbnails", "categories", "projects", "certificates", "profile", "settings"):
        allowed = cfg["ALLOWED_IMAGE_EXT"]
    elif subfolder == "videos":
        allowed = cfg["ALLOWED_VIDEO_EXT"]
    elif subfolder == "pdfs":
        allowed = cfg["ALLOWED_PDF_EXT"]
    else:
        allowed = cfg["ALLOWED_IMAGE_EXT"]

    if ext not in allowed:
        raise ValueError(f"File type '.{ext}' is not allowed for {subfolder}.")

    # Prefix with a UUID so uploads never overwrite each other
    unique_name = f"{uuid.uuid4().hex}_{filename}"

    folder_path = os.path.join(cfg["UPLOAD_FOLDER"], subfolder)
    os.makedirs(folder_path, exist_ok=True)  # auto-create folder if missing

    full_path = os.path.join(folder_path, unique_name)
    file_storage.save(full_path)

    # Path stored in DB / used in templates, relative to /static/
    return f"uploads/{subfolder}/{unique_name}"


def delete_upload(relative_path):
    """Deletes a previously uploaded file given its relative static/ path."""
    if not relative_path:
        return
    full_path = os.path.join(current_app.static_folder, relative_path)
    if os.path.exists(full_path):
        try:
            os.remove(full_path)
        except OSError:
            pass


def paginate(items_query_count, page, per_page):
    """
    Returns pagination metadata given a total row count, the current
    page number, and how many items are shown per page.
    """
    total_pages = max(1, (items_query_count + per_page - 1) // per_page)
    page = max(1, min(page, total_pages))
    offset = (page - 1) * per_page
    return {
        "page": page,
        "per_page": per_page,
        "total_items": items_query_count,
        "total_pages": total_pages,
        "offset": offset,
        "has_prev": page > 1,
        "has_next": page < total_pages,
    }
