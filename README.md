# Online Tutorial Portfolio – Admin Panel

A complete, production-style admin panel for managing an online tutorial
platform, built with **Python (Flask)**, **MySQL**, and **Bootstrap 5**.

Manage tutorials, categories, students, comments, contact messages,
portfolio projects, skills, certificates, reports, and site settings —
all from one modern, responsive dashboard.

---

## ✨ Features 

- Secure admin login (hashed passwords, session-based auth, CSRF protection)
- Dashboard with stat cards, a monthly-upload chart, and recent activity
- Full CRUD for Tutorials (with thumbnail/video/PDF upload), Categories,
  Projects, Skills, and Certificates
- Student management (view, search, activate/block, delete)
- Comment moderation (approve / reject / delete)
- Contact message inbox (mark as read / delete)
- Reports & analytics powered by Chart.js
- Site-wide settings (name, logo, footer, contact info, social links)
- Admin profile management (name, email, password, photo)
- Global search, pagination, filters
- Dark mode toggle, toast notifications, custom 404 / 500 pages
- Secure file uploads with type & size validation

---

## 🧰 Tech Stack

| Layer     | Technology                                   |
|-----------|-----------------------------------------------|
| Frontend  | HTML5, CSS3, Bootstrap 5, JavaScript, Font Awesome, Chart.js |
| Backend   | Python 3, Flask, Flask-WTF (CSRF)             |
| Database  | MySQL (via PyMySQL)                           |
| Server    | XAMPP (Apache + MySQL) — or run Flask standalone |

---

## 📁 Project Structure

```
OnlineTutorialAdmin/
├── app.py                 # Application entry point
├── config.py               # Configuration (DB, uploads, secret key)
├── database.py              # DB connection + admin seeding helper
├── requirements.txt
├── schema.sql               # MySQL database schema + sample data
├── README.md
├── routes/                  # Blueprints (one per feature/module)
│   ├── auth.py
│   ├── dashboard.py
│   ├── categories.py
│   ├── tutorials.py
│   ├── students.py
│   ├── comments.py
│   ├── contact.py
│   ├── projects.py
│   ├── skills.py
│   ├── certificates.py
│   ├── reports.py
│   ├── settings.py
│   └── profile.py
├── utils/
│   └── helpers.py           # login_required, file upload helpers, pagination
├── static/
│   ├── css/style.css
│   ├── js/script.js
│   └── uploads/              # Uploaded images / videos / PDFs (auto-created)
└── templates/                # Jinja2 HTML templates
```

---

## 🚀 Installation Guide (XAMPP + MySQL)

### 1. Install prerequisites
- [XAMPP](https://www.apachefriends.org/) (provides MySQL/MariaDB + phpMyAdmin)
- [Python 3.10+](https://www.python.org/downloads/)

### 2. Start MySQL in XAMPP
Open the XAMPP Control Panel and click **Start** next to **MySQL**.

### 3. Create the database
Open **phpMyAdmin** (`http://localhost/phpmyadmin`) and either:
- Click **Import**, choose `schema.sql`, and click **Go**, **or**
- Run from a terminal:
  ```bash
  mysql -u root -p < schema.sql
  ```
  (leave the password blank if your XAMPP MySQL has no root password)

This creates the `tutorial_admin` database with all 11 tables and sample
dummy data (categories, tutorials, students, comments, etc.).

### 4. Configure the app (if needed)
Default settings in `config.py` already match XAMPP's defaults
(`host=localhost`, `user=root`, `password=""`, `db=tutorial_admin`).
If your setup differs, set environment variables instead of editing the
file directly, e.g.:
```bash
set MYSQL_PASSWORD=yourpassword     # Windows
export MYSQL_PASSWORD=yourpassword  # macOS/Linux
```

### 5. Install Python dependencies
```bash
cd OnlineTutorialAdmin
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # macOS/Linux

pip install -r requirements.txt
```

### 6. Run the application 
```bash
python app.py
```
The first run automatically creates the default admin account.
Visit **http://127.0.0.1:5000** in your browser.

### 7. Log in 
```
Username: admin
Password: admin123
```
⚠️ Change this password immediately from **Profile** after your first login.

---

## 🔒 Security Notes

- Passwords are hashed with Werkzeug's `generate_password_hash` (never stored in plain text)
- All forms are protected with CSRF tokens (Flask-WTF)
- All SQL queries use parameterized statements (no string concatenation) to prevent SQL injection
- File uploads are restricted by extension whitelist and a 100 MB size cap, and are renamed with a UUID prefix to prevent path traversal / overwrite attacks
- Every admin-only route is protected by a `login_required` decorator
- Custom 404 / 500 / 413 (file too large) error pages avoid leaking stack traces

For production deployment, remember to:
1. Set a strong, random `SECRET_KEY` via environment variable
2. Turn off `debug=True` in `app.py`
3. Serve behind a production WSGI server (e.g. Gunicorn + Nginx) instead of the Flask dev server
4. Use HTTPS

---

## 🗄️ Database Tables

`admin`, `categories`, `tutorials`, `students`, `comments`,
`contact_messages`, `projects`, `skills`, `certificates`, `settings`,
`activity_logs` — see `schema.sql` for full column definitions,
foreign keys, and indexes.

---

