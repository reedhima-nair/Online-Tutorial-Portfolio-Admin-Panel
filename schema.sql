DROP DATABASE IF EXISTS tutorial_admin;
CREATE DATABASE tutorial_admin CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE tutorial_admin;

-- ---------------------------------------------------------------------
-- Table: admin  (stores admin/staff accounts that can log into the panel)
-- ---------------------------------------------------------------------
CREATE TABLE admin (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    username VARCHAR(50) NOT NULL UNIQUE,
    email VARCHAR(120) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,          -- hashed with werkzeug
    photo VARCHAR(255) DEFAULT 'default_admin.png',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- NOTE: The default admin account (username: admin / password: admin123) is
-- NOT inserted here. It is created automatically the first time the Flask
-- application starts (see database.py -> seed_admin_account()), which
-- generates a real, secure werkzeug password hash. This keeps a plain-text
-- password out of the SQL script entirely.

-- ---------------------------------------------------------------------
-- Table: categories
-- ---------------------------------------------------------------------
CREATE TABLE categories (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    image VARCHAR(255) DEFAULT NULL,
    description TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- Table: tutorials
-- ---------------------------------------------------------------------
CREATE TABLE tutorials (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    description TEXT,
    category_id INT,
    difficulty ENUM('Beginner','Intermediate','Advanced') DEFAULT 'Beginner',
    instructor_name VARCHAR(120),
    duration VARCHAR(50),
    thumbnail VARCHAR(255) DEFAULT NULL,
    video_file VARCHAR(255) DEFAULT NULL,
    pdf_file VARCHAR(255) DEFAULT NULL,
    tags VARCHAR(255),
    publish_date DATE,
    status ENUM('Published','Draft') DEFAULT 'Draft',
    views INT DEFAULT 0,
    downloads INT DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE SET NULL,
    INDEX idx_tutorials_category (category_id),
    INDEX idx_tutorials_status (status)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- Table: students
-- ---------------------------------------------------------------------
CREATE TABLE students (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(120) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    registration_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    status ENUM('Active','Blocked') DEFAULT 'Active'
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- Table: comments
-- ---------------------------------------------------------------------
CREATE TABLE comments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    tutorial_id INT,
    student_id INT,
    comment TEXT NOT NULL,
    status ENUM('Pending','Approved','Rejected') DEFAULT 'Pending',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (tutorial_id) REFERENCES tutorials(id) ON DELETE CASCADE,
    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
    INDEX idx_comments_status (status)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- Table: contact_messages
-- ---------------------------------------------------------------------
CREATE TABLE contact_messages (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(120) NOT NULL,
    email VARCHAR(150) NOT NULL,
    subject VARCHAR(200),
    message TEXT NOT NULL,
    is_read TINYINT(1) DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- Table: projects (portfolio)
-- ---------------------------------------------------------------------
CREATE TABLE projects (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    description TEXT,
    image VARCHAR(255) DEFAULT NULL,
    github_link VARCHAR(255),
    live_link VARCHAR(255),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- Table: skills
-- ---------------------------------------------------------------------
CREATE TABLE skills (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    percentage INT NOT NULL DEFAULT 50 CHECK (percentage BETWEEN 0 AND 100),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- Table: certificates
-- ---------------------------------------------------------------------
CREATE TABLE certificates (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    organization VARCHAR(150),
    issue_date DATE,
    image VARCHAR(255) DEFAULT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- Table: settings (single row of site-wide settings)
-- ---------------------------------------------------------------------
CREATE TABLE settings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    site_name VARCHAR(150) DEFAULT 'Online Tutorial Portfolio',
    logo VARCHAR(255) DEFAULT NULL,
    footer_text VARCHAR(255) DEFAULT '© 2026 Online Tutorial Portfolio. All rights reserved.',
    contact_email VARCHAR(150),
    phone VARCHAR(30),
    address VARCHAR(255),
    facebook VARCHAR(255),
    twitter VARCHAR(255),
    instagram VARCHAR(255),
    linkedin VARCHAR(255),
    youtube VARCHAR(255)
) ENGINE=InnoDB;

INSERT INTO settings (site_name, contact_email, phone, address)
VALUES ('Online Tutorial Portfolio', 'info@tutorialportfolio.com', '+91 98765 43210', 'Pune, Maharashtra, India');

-- ---------------------------------------------------------------------
-- Table: activity_logs (audit trail of admin actions)
-- ---------------------------------------------------------------------
CREATE TABLE activity_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    admin_id INT,
    action VARCHAR(255) NOT NULL,
    ip_address VARCHAR(45),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (admin_id) REFERENCES admin(id) ON DELETE SET NULL
) ENGINE=InnoDB;

-- =====================================================================
-- SAMPLE / DUMMY DATA
-- =====================================================================

INSERT INTO categories (name, description) VALUES
('Python', 'Learn Python programming from scratch to advanced.'),
('Web Development', 'HTML, CSS, JavaScript and modern frameworks.'),
('Data Science', 'Data analysis, visualization and machine learning.'),
('Mobile Development', 'Android & iOS app development tutorials.');

INSERT INTO students (name, email, status) VALUES
('Aarav Sharma', 'aarav.sharma@example.com', 'Active'),
('Priya Patel', 'priya.patel@example.com', 'Active'),
('Rohan Mehta', 'rohan.mehta@example.com', 'Blocked'),
('Sneha Gupta', 'sneha.gupta@example.com', 'Active');

INSERT INTO tutorials (title, description, category_id, difficulty, instructor_name, duration, tags, publish_date, status, views, downloads) VALUES
('Python for Beginners', 'A complete beginner friendly guide to Python.', 1, 'Beginner', 'Rahul Verma', '4h 30m', 'python,basics', '2026-01-10', 'Published', 1520, 340),
('Flask Web Development', 'Build web applications using Flask framework.', 2, 'Intermediate', 'Rahul Verma', '6h 15m', 'flask,python,web', '2026-02-15', 'Published', 980, 210),
('Data Analysis with Pandas', 'Master data manipulation using Pandas library.', 3, 'Intermediate', 'Anita Desai', '5h 00m', 'python,pandas,data', '2026-03-05', 'Published', 760, 150),
('Android App Development', 'Build your first Android application.', 4, 'Beginner', 'Karan Singh', '8h 00m', 'android,java,mobile', '2026-04-01', 'Draft', 0, 0);

INSERT INTO comments (tutorial_id, student_id, comment, status) VALUES
(1, 1, 'Great tutorial, very easy to follow!', 'Approved'),
(1, 2, 'Loved the pace of this course.', 'Pending'),
(2, 3, 'Could use more real world examples.', 'Pending');

INSERT INTO contact_messages (name, email, subject, message) VALUES
('Vikram Rao', 'vikram.rao@example.com', 'Course Inquiry', 'Do you offer a Data Science certification path?'),
('Meera Nair', 'meera.nair@example.com', 'Partnership', 'I would like to discuss a collaboration opportunity.');

INSERT INTO projects (title, description, github_link, live_link) VALUES
('E-Commerce Website', 'A full stack e-commerce platform built with Flask and MySQL.', 'https://github.com/example/ecommerce', 'https://demo.example.com'),
('Task Manager App', 'A React + Flask task management application.', 'https://github.com/example/taskmanager', 'https://tasks.example.com');

INSERT INTO skills (name, percentage) VALUES
('Python', 90),
('Flask', 85),
('JavaScript', 75),
('MySQL', 80),
('Bootstrap', 88);

INSERT INTO certificates (title, organization, issue_date) VALUES
('Full Stack Web Development', 'Coursera', '2025-06-15'),
('Python for Data Science', 'edX', '2025-09-20');
