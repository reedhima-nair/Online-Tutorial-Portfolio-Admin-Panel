"""
routes/dashboard.py
--------------------
The main landing page after login. Shows summary cards, a monthly
upload chart, and quick-glance tables of recent activity.
"""

from flask import Blueprint, render_template, request
from database import get_db_connection
from utils.helpers import login_required

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/")
@dashboard_bp.route("/dashboard")
@login_required
def index():
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            # ---- Summary cards ----
            cursor.execute("SELECT COUNT(*) AS total FROM tutorials")
            total_tutorials = cursor.fetchone()["total"]

            cursor.execute("SELECT COUNT(*) AS total FROM categories")
            total_categories = cursor.fetchone()["total"]

            cursor.execute("SELECT COUNT(*) AS total FROM students")
            total_students = cursor.fetchone()["total"]

            cursor.execute("SELECT COUNT(*) AS total FROM comments")
            total_comments = cursor.fetchone()["total"]

            cursor.execute("SELECT COALESCE(SUM(views),0) AS total FROM tutorials")
            total_views = cursor.fetchone()["total"]

            cursor.execute("SELECT COALESCE(SUM(downloads),0) AS total FROM tutorials")
            total_downloads = cursor.fetchone()["total"]

            # ---- Monthly tutorial upload graph (last 12 months) ----
            cursor.execute(
                """SELECT DATE_FORMAT(publish_date, '%%Y-%%m') AS month,
                          COUNT(*) AS total
                   FROM tutorials
                   WHERE publish_date IS NOT NULL
                   GROUP BY month
                   ORDER BY month ASC
                   LIMIT 12"""
            )
            monthly_data = cursor.fetchall()
            chart_labels = [row["month"] for row in monthly_data]
            chart_values = [row["total"] for row in monthly_data]

            # ---- Recent tutorials ----
            cursor.execute(
                """SELECT t.*, c.name AS category_name
                   FROM tutorials t
                   LEFT JOIN categories c ON t.category_id = c.id
                   ORDER BY t.created_at DESC LIMIT 5"""
            )
            recent_tutorials = cursor.fetchall()

            # ---- Latest comments ----
            cursor.execute(
                """SELECT cm.*, t.title AS tutorial_title, s.name AS student_name
                   FROM comments cm
                   LEFT JOIN tutorials t ON cm.tutorial_id = t.id
                   LEFT JOIN students s ON cm.student_id = s.id
                   ORDER BY cm.created_at DESC LIMIT 5"""
            )
            latest_comments = cursor.fetchall()

            # ---- Latest registered students ----
            cursor.execute(
                "SELECT * FROM students ORDER BY registration_date DESC LIMIT 5"
            )
            latest_students = cursor.fetchall()
    finally:
        conn.close()

    return render_template(
        "dashboard.html",
        total_tutorials=total_tutorials,
        total_categories=total_categories,
        total_students=total_students,
        total_comments=total_comments,
        total_views=total_views,
        total_downloads=total_downloads,
        chart_labels=chart_labels,
        chart_values=chart_values,
        recent_tutorials=recent_tutorials,
        latest_comments=latest_comments,
        latest_students=latest_students,
    )


@dashboard_bp.route("/search")
@login_required
def global_search():
    """Global search across tutorials, categories, students, and projects."""
    query = request.args.get("q", "").strip()
    results = {"tutorials": [], "categories": [], "students": [], "projects": []}

    if query:
        like = f"%{query}%"
        conn = get_db_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    "SELECT id, title FROM tutorials WHERE title LIKE %s LIMIT 10", (like,)
                )
                results["tutorials"] = cursor.fetchall()

                cursor.execute(
                    "SELECT id, name FROM categories WHERE name LIKE %s LIMIT 10", (like,)
                )
                results["categories"] = cursor.fetchall()

                cursor.execute(
                    "SELECT id, name, email FROM students WHERE name LIKE %s OR email LIKE %s LIMIT 10",
                    (like, like),
                )
                results["students"] = cursor.fetchall()

                cursor.execute(
                    "SELECT id, title FROM projects WHERE title LIKE %s LIMIT 10", (like,)
                )
                results["projects"] = cursor.fetchall()
        finally:
            conn.close()

    return render_template("search_results.html", query=query, results=results)
