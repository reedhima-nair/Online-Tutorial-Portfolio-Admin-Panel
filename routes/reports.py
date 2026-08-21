"""
routes/reports.py
------------------
Generates analytical reports for the admin: most viewed/downloaded
tutorials, tutorials per category, student registration trends, and
monthly upload statistics. Data is rendered with Chart.js.
"""

from flask import Blueprint, render_template
from database import get_db_connection
from utils.helpers import login_required

reports_bp = Blueprint("reports", __name__, url_prefix="/reports")


@reports_bp.route("/")
@login_required
def index():
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            # Most viewed tutorials
            cursor.execute(
                "SELECT title, views FROM tutorials ORDER BY views DESC LIMIT 5"
            )
            most_viewed = cursor.fetchall()

            # Most downloaded tutorials
            cursor.execute(
                "SELECT title, downloads FROM tutorials ORDER BY downloads DESC LIMIT 5"
            )
            most_downloaded = cursor.fetchall()

            # Tutorials by category
            cursor.execute(
                """SELECT c.name AS category, COUNT(t.id) AS total
                   FROM categories c
                   LEFT JOIN tutorials t ON t.category_id = c.id
                   GROUP BY c.id, c.name
                   ORDER BY total DESC"""
            )
            by_category = cursor.fetchall()

            # Student registrations over time (by month)
            cursor.execute(
                """SELECT DATE_FORMAT(registration_date, '%%Y-%%m') AS month,
                          COUNT(*) AS total
                   FROM students GROUP BY month ORDER BY month ASC"""
            )
            registrations = cursor.fetchall()

            # Monthly upload statistics
            cursor.execute(
                """SELECT DATE_FORMAT(publish_date, '%%Y-%%m') AS month, COUNT(*) AS total
                   FROM tutorials WHERE publish_date IS NOT NULL
                   GROUP BY month ORDER BY month ASC"""
            )
            uploads = cursor.fetchall()
    finally:
        conn.close()

    return render_template(
        "reports.html",
        most_viewed=most_viewed,
        most_downloaded=most_downloaded,
        by_category=by_category,
        registrations=registrations,
        uploads=uploads,
    )
