"""
routes/auth.py
---------------
Handles admin authentication: login, logout, and session management.

Security measures implemented here:
  - Passwords are verified using werkzeug's check_password_hash
    (never compared as plain text).
  - Session is marked permanent so "remember login" persists across
    browser restarts until the admin explicitly logs out.
  - Every login/logout is written to the activity_logs table.
"""

from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from werkzeug.security import check_password_hash
from database import get_db_connection, log_activity

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    # If already logged in, skip straight to the dashboard
    if session.get("admin_id"):
        return redirect(url_for("dashboard.index"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not username or not password:
            flash("Please enter both username and password.", "danger")
            return render_template("login.html")

        conn = get_db_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute("SELECT * FROM admin WHERE username = %s", (username,))
                admin = cursor.fetchone()
        finally:
            conn.close()

        if admin and check_password_hash(admin["password"], password):
            # Successful login -> create session
            session.permanent = True  # "remember login until logout"
            session["admin_id"] = admin["id"]
            session["admin_name"] = admin["name"]
            session["admin_photo"] = admin["photo"]

            log_activity(admin["id"], "Logged in", request.remote_addr)
            flash(f"Welcome back, {admin['name']}!", "success")

            next_page = request.args.get("next")
            return redirect(next_page or url_for("dashboard.index"))
        else:
            flash("Invalid username or password.", "danger")

    return render_template("login.html")


@auth_bp.route("/logout")
def logout():
    admin_id = session.get("admin_id")
    if admin_id:
        log_activity(admin_id, "Logged out", request.remote_addr)
    session.clear()
    flash("You have been logged out successfully.", "info")
    return redirect(url_for("auth.login"))
