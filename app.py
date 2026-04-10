from flask import (
    Flask,
    request,
    redirect,
    url_for,
    flash,
    render_template_string,
    session,
)
import sqlite3
from datetime import datetime
import os

app = Flask(__name__)
app.secret_key = "super_secret_key_for_demo"

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DB_PATH = os.path.join(BASE_DIR, "complaints.db")

# Simple admin credentials (for college demo)
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"


def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS complaints (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_name TEXT NOT NULL,
            category TEXT NOT NULL,
            description TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Pending',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
        """
    )
    conn.commit()
    conn.close()


# Initialize the database once at startup
init_db()

STUDENT_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>College Complaint Management - Student</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <style>
        :root {
            --primary: #2563eb;
            --primary-light: #dbeafe;
            --primary-dark: #1d4ed8;
            --bg: #0f172a;
            --card-bg: #020617;
            --accent: #22c55e;
            --text-main: #f9fafb;
            --text-muted: #9ca3af;
            --border-subtle: #1e293b;
        }
        * { box-sizing: border-box; }
        body {
            margin: 0;
            font-family: "Inter", system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
            background: radial-gradient(circle at top, #1e293b 0, #020617 55%);
            color: var(--text-main);
            min-height: 100vh;
            display: flex;
            flex-direction: column;
        }
        .nav {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 14px 6vw;
            border-bottom: 1px solid rgba(148, 163, 184, 0.25);
            backdrop-filter: blur(18px);
            background: rgba(15, 23, 42, 0.9);
            position: sticky;
            top: 0;
            z-index: 40;
        }
        .nav-title {
            display: flex;
            align-items: center;
            gap: 10px;
            font-weight: 600;
            letter-spacing: 0.04em;
        }
        .nav-badge {
            width: 32px;
            height: 32px;
            border-radius: 999px;
            background: linear-gradient(135deg, var(--primary), #a855f7);
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 18px;
        }
        .nav-links a {
            font-size: 14px;
            text-decoration: none;
            color: var(--text-muted);
            margin-left: 18px;
            padding-bottom: 4px;
            border-bottom: 2px solid transparent;
            transition: all 0.18s ease;
        }
        .nav-links a.active,
        .nav-links a:hover {
            color: var(--text-main);
            border-bottom-color: var(--primary);
        }
        .page {
            max-width: 1100px;
            margin: 32px auto 32px;
            padding: 0 16px 32px;
            flex: 1;
        }
        .grid {
            display: grid;
            grid-template-columns: minmax(0, 2.1fr) minmax(0, 1.5fr);
            gap: 28px;
        }
        @media (max-width: 900px) {
            .grid { grid-template-columns: minmax(0, 1fr); }
        }
        .card {
            background: radial-gradient(circle at top left, rgba(37, 99, 235, 0.08), transparent 45%),
                        radial-gradient(circle at bottom right, rgba(56, 189, 248, 0.07), transparent 45%),
                        var(--card-bg);
            border-radius: 18px;
            padding: 22px 20px 20px;
            border: 1px solid rgba(148, 163, 184, 0.28);
            box-shadow: 0 18px 40px rgba(15, 23, 42, 0.75);
        }
        .card-header { margin-bottom: 14px; }
        .card-title {
            font-size: 18px;
            font-weight: 600;
            display: flex;
            align-items: center;
            gap: 10px;
        }
        .card-pill {
            font-size: 11px;
            padding: 4px 10px;
            border-radius: 999px;
            background: rgba(37, 99, 235, 0.12);
            color: #bfdbfe;
            border: 1px solid rgba(59, 130, 246, 0.35);
        }
        .card-subtitle {
            margin-top: 4px;
            color: var(--text-muted);
            font-size: 13px;
        }
        .form-grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 14px 14px;
        }
        @media (max-width: 700px) {
            .form-grid { grid-template-columns: 1fr; }
        }
        label {
            display: block;
            font-size: 13px;
            margin-bottom: 4px;
            color: #e5e7eb;
        }
        .input,
        .select,
        .textarea {
            width: 100%;
            border-radius: 10px;
            border: 1px solid var(--border-subtle);
            padding: 9px 10px;
            font-size: 14px;
            font-family: inherit;
            background: rgba(15, 23, 42, 0.85);
            color: var(--text-main);
            outline: none;
            transition: border-color 0.18s ease, box-shadow 0.18s ease, background 0.18s ease;
        }
        .textarea { min-height: 112px; resize: vertical; }
        .input::placeholder,
        .textarea::placeholder { color: #6b7280; }
        .input:focus,
        .select:focus,
        .textarea:focus {
            border-color: var(--primary);
            box-shadow: 0 0 0 1px rgba(37, 99, 235, 0.45);
            background: rgba(15, 23, 42, 0.98);
        }
        .btn-primary {
            border: none;
            border-radius: 999px;
            padding: 10px 20px;
            font-size: 14px;
            font-weight: 500;
            background: linear-gradient(135deg, var(--primary), var(--primary-dark));
            color: #e5e7eb;
            cursor: pointer;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            gap: 6px;
            box-shadow: 0 12px 30px rgba(37, 99, 235, 0.45);
            transition: transform 0.12s ease, box-shadow 0.12s ease, filter 0.12s ease;
        }
        .btn-primary:hover {
            transform: translateY(-1px);
            filter: brightness(1.06);
            box-shadow: 0 16px 38px rgba(37, 99, 235, 0.55);
        }
        .btn-primary:active {
            transform: translateY(0);
            box-shadow: 0 8px 20px rgba(15, 23, 42, 0.8);
        }
        .btn-secondary {
            border-radius: 999px;
            border: 1px solid rgba(148, 163, 184, 0.6);
            padding: 9px 18px;
            background: transparent;
            color: #e5e7eb;
            font-size: 13px;
            cursor: pointer;
            display: inline-flex;
            align-items: center;
            gap: 6px;
            transition: all 0.18s ease;
        }
        .btn-secondary:hover {
            background: rgba(15, 23, 42, 0.9);
            border-color: rgba(209, 213, 219, 0.9);
        }
        .actions {
            margin-top: 14px;
            display: flex;
            flex-wrap: wrap;
            gap: 10px;
            align-items: center;
            justify-content: flex-end;
        }
        .flash {
            margin-bottom: 10px;
            border-radius: 10px;
            padding: 9px 10px;
            font-size: 13px;
            background: rgba(15, 118, 110, 0.18);
            border: 1px solid rgba(45, 212, 191, 0.7);
            color: #a7f3d0;
        }
        .status-card {
            margin-top: 6px;
            border-radius: 12px;
            padding: 12px 12px 10px;
            background: radial-gradient(circle at top left, rgba(34, 197, 94, 0.16), transparent 55%),
                        rgba(15, 23, 42, 0.96);
            border: 1px solid rgba(34, 197, 94, 0.4);
            font-size: 13px;
        }
        .status-chip {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            padding: 3px 10px;
            border-radius: 999px;
            font-size: 11px;
            border: 1px solid rgba(55, 65, 81, 0.7);
        }
        .status-pending {
            background: rgba(245, 158, 11, 0.1);
            border-color: rgba(245, 158, 11, 0.7);
            color: #fbbf24;
        }
        .status-progress {
            background: rgba(59, 130, 246, 0.16);
            border-color: rgba(59, 130, 246, 0.9);
            color: #bfdbfe;
        }
        .status-resolved {
            background: rgba(16, 185, 129, 0.15);
            border-color: rgba(16, 185, 129, 0.9);
            color: #6ee7b7;
        }
        .status-label {
            font-size: 11px;
            font-weight: 500;
            text-transform: uppercase;
            letter-spacing: 0.1em;
            color: #9ca3af;
            margin-bottom: 2px;
        }
        .status-row {
            margin-top: 6px;
            display: flex;
            flex-wrap: wrap;
            justify-content: space-between;
            gap: 6px;
        }
        .status-meta { color: #9ca3af; font-size: 11px; }
        .track-card { background: rgba(15, 23, 42, 0.9); }
        .footer {
            border-top: 1px solid rgba(15, 23, 42, 0.9);
            padding: 10px 6vw 16px;
            font-size: 11px;
            color: #6b7280;
            text-align: center;
            background: radial-gradient(circle at bottom, #020617 0, #020617 55%, #020617 100%);
        }
        .badge-soft {
            display: inline-flex;
            align-items: center;
            gap: 5px;
            padding: 3px 9px;
            border-radius: 999px;
            border: 1px dashed rgba(148, 163, 184, 0.6);
            font-size: 11px;
            color: #e5e7eb;
        }
        .badge-dot {
            width: 6px;
            height: 6px;
            border-radius: 999px;
            background: #22c55e;
        }
    </style>
</head>
<body>
<header class="nav">
    <div class="nav-title">
        <div class="nav-badge">C</div>
        <div>
            <div style="font-size:13px; color:#9ca3af;">College Complaint Portal</div>
            <div style="font-size:11px; color:#6b7280;">Student Complaint Submission & Tracking</div>
        </div>
    </div>
    <nav class="nav-links">
        <a href="{{ url_for('student') }}" class="active">Student</a>
        <a href="{{ url_for('admin_login') }}">Admin Panel</a>
    </nav>
</header>

<main class="page">
    <div class="grid">
        <section class="card">
            <div class="card-header">
                <div class="card-title">
                    Submit a Complaint
                    <span class="card-pill">Takes less than 1 minute</span>
                </div>
                <p class="card-subtitle">
                    Fill in your details and describe your issue clearly. You will receive a unique Complaint ID to track the status.
                </p>
            </div>

            {% with messages = get_flashed_messages() %}
                {% if messages %}
                    {% for msg in messages %}
                        <div class="flash">{{ msg }}</div>
                    {% endfor %}
                {% endif %}
            {% endwith %}

            <form method="POST" action="{{ url_for('submit_complaint') }}">
                <div class="form-grid">
                    <div>
                        <label for="name">Full Name</label>
                        <input class="input" type="text" id="name" name="name" placeholder="Enter your full name" required>
                    </div>
                    <div>
                        <label for="category">Complaint Category</label>
                        <select class="select" id="category" name="category" required>
                            <option value="">Select category</option>
                            <option value="Academics">Academics</option>
                            <option value="Hostel">Hostel</option>
                            <option value="Transport">Transport</option>
                            <option value="Infrastructure">Infrastructure</option>
                        </select>
                    </div>
                    <div style="grid-column: 1 / -1;">
                        <label for="description">Complaint Description</label>
                        <textarea class="textarea" id="description" name="description" placeholder="Describe the issue in detail." required></textarea>
                    </div>
                </div>

                <div class="actions">
                    <div class="badge-soft">
                        <span class="badge-dot"></span>
                        College records are stored securely.
                    </div>
                    <button type="submit" class="btn-primary">
                        Submit Complaint
                        <span style="font-size: 16px;">→</span>
                    </button>
                </div>
            </form>

            {% if complaint %}
                <div class="status-card">
                    <div class="status-label">Latest Complaint Status</div>
                    <div style="font-size:13px; margin-bottom:4px;">
                        Complaint ID <strong>#{{ complaint.id }}</strong> — {{ complaint.category }} ({{ complaint.student_name }})
                    </div>
                    <div class="status-row">
                        <div>
                            {% set status = complaint.status %}
                            {% if status == 'Pending' %}
                                <span class="status-chip status-pending">Pending review</span>
                            {% elif status == 'In Progress' %}
                                <span class="status-chip status-progress">In Progress</span>
                            {% elif status == 'Resolved' %}
                                <span class="status-chip status-resolved">Resolved</span>
                            {% else %}
                                <span class="status-chip">{{ status }}</span>
                            {% endif %}
                        </div>
                        <div class="status-meta">
                            Submitted: {{ complaint.created_at }}<br>
                            Updated: {{ complaint.updated_at }}
                        </div>
                    </div>
                    <div style="margin-top:8px; font-size:12px; color:#9ca3af;">
                        Description: {{ complaint.description }}
                    </div>
                </div>
            {% elif request.args.get('complaint_id') %}
                <div class="status-card" style="border-color: rgba(239,68,68,0.7); background: rgba(127,29,29,0.3);">
                    <div class="status-label" style="color:#fecaca;">No Record Found</div>
                    <div style="font-size:13px;">
                        We could not find any complaint with ID <strong>#{{ request.args.get('complaint_id') }}</strong>.
                        Please verify the ID and try again.
                    </div>
                </div>
            {% endif %}
        </section>

        <aside class="card track-card">
            <div class="card-header">
                <div class="card-title">
                    Track Complaint Status
                </div>
                <p class="card-subtitle">
                    Already submitted a complaint? Enter your Complaint ID to view the current status.
                </p>
            </div>

            <form method="POST" action="{{ url_for('track_complaint') }}">
                <div>
                    <label for="complaint_id">Complaint ID</label>
                    <input class="input" type="text" id="complaint_id" name="complaint_id" placeholder="e.g., 1024" required>
                </div>
                <div class="actions" style="justify-content:flex-start; margin-top:12px;">
                    <button type="submit" class="btn-secondary">
                        View Status
                        <span style="font-size: 14px;">⤴</span>
                    </button>
                </div>
            </form>

            <div style="margin-top:16px; font-size:12px; color:#9ca3af;">
                <strong>Tips:</strong>
                <ul style="padding-left:18px; margin:6px 0 0; list-style:disc;">
                    <li>Note your Complaint ID immediately after submission.</li>
                    <li>Contact your department office if your complaint is urgent.</li>
                    <li>You can track the status anytime from this page.</li>
                </ul>
            </div>
        </aside>
    </div>
</main>

<footer class="footer">
    College Complaint Management System · Built with Flask & SQLite
</footer>
</body>
</html>
"""

ADMIN_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>College Complaint Management - Admin Panel</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <style>
        :root {
            --primary: #2563eb;
            --primary-soft: rgba(37, 99, 235, 0.18);
            --bg: #020617;
            --card-bg: #020617;
            --text-main: #f9fafb;
            --text-muted: #9ca3af;
            --border-subtle: #1e293b;
        }
        * { box-sizing: border-box; }
        body {
            margin: 0;
            font-family: "Inter", system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
            background: radial-gradient(circle at top, #1e293b 0, #020617 55%);
            color: var(--text-main);
            min-height: 100vh;
            display: flex;
            flex-direction: column;
        }
        .nav {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 14px 6vw;
            border-bottom: 1px solid rgba(148, 163, 184, 0.25);
            backdrop-filter: blur(18px);
            background: rgba(15, 23, 42, 0.9);
            position: sticky;
            top: 0;
            z-index: 40;
        }
        .nav-title {
            display: flex;
            align-items: center;
            gap: 10px;
            font-weight: 600;
            letter-spacing: 0.04em;
        }
        .nav-badge {
            width: 32px;
            height: 32px;
            border-radius: 999px;
            background: linear-gradient(135deg, var(--primary), #a855f7);
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 17px;
        }
        .nav-links a {
            font-size: 14px;
            text-decoration: none;
            color: var(--text-muted);
            margin-left: 18px;
            padding-bottom: 4px;
            border-bottom: 2px solid transparent;
            transition: all 0.18s ease;
        }
        .nav-links a.active,
        .nav-links a:hover {
            color: var(--text-main);
            border-bottom-color: var(--primary);
        }
        .page {
            max-width: 1150px;
            margin: 26px auto 32px;
            padding: 0 16px 32px;
            flex: 1;
        }
        .header-row {
            display: flex;
            flex-wrap: wrap;
            gap: 10px;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 16px;
        }
        .page-title {
            font-size: 19px;
            font-weight: 600;
            display: flex;
            flex-direction: column;
            gap: 4px;
        }
        .page-subtitle {
            font-size: 13px;
            color: var(--text-muted);
        }
        .pill {
            font-size: 11px;
            padding: 4px 10px;
            border-radius: 999px;
            border: 1px solid rgba(148, 163, 184, 0.5);
            color: #e5e7eb;
            display: inline-flex;
            align-items: center;
            gap: 6px;
        }
        .pill-dot {
            width: 7px;
            height: 7px;
            border-radius: 999px;
            background: #22c55e;
        }
        .card {
            background: radial-gradient(circle at top left, rgba(37, 99, 235, 0.14), transparent 45%),
                        radial-gradient(circle at bottom right, rgba(59, 130, 246, 0.08), transparent 52%),
                        var(--card-bg);
            border-radius: 18px;
            padding: 14px 14px 10px;
            border: 1px solid rgba(148, 163, 184, 0.28);
            box-shadow: 0 18px 40px rgba(15, 23, 42, 0.8);
            overflow: hidden;
        }
        .flash {
            margin-bottom: 10px;
            border-radius: 10px;
            padding: 9px 10px;
            font-size: 13px;
            background: rgba(30, 64, 175, 0.22);
            border: 1px solid rgba(129, 140, 248, 0.8);
            color: #e0e7ff;
        }
        .table-wrapper { overflow-x: auto; }
        table {
            width: 100%;
            border-collapse: collapse;
            font-size: 12px;
            min-width: 720px;
        }
        thead { background: rgba(15, 23, 42, 0.96); }
        th, td {
            padding: 10px 8px;
            border-bottom: 1px solid rgba(15, 23, 42, 0.85);
            text-align: left;
        }
        th {
            font-size: 11px;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: #9ca3af;
        }
        tr:nth-child(even) td { background: rgba(15, 23, 42, 0.7); }
        tr:nth-child(odd) td { background: rgba(15, 23, 42, 0.9); }
        tr:hover td { background: rgba(15, 23, 42, 1); }
        .status-badge {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            padding: 3px 9px;
            border-radius: 999px;
            font-size: 11px;
            border: 1px solid rgba(55, 65, 81, 0.8);
        }
        .status-pending {
            background: rgba(245, 158, 11, 0.14);
            border-color: rgba(245, 158, 11, 0.9);
            color: #fbbf24;
        }
        .status-progress {
            background: rgba(59, 130, 246, 0.16);
            border-color: rgba(59, 130, 246, 0.9);
            color: #bfdbfe;
        }
        .status-resolved {
            background: rgba(16, 185, 129, 0.16);
            border-color: rgba(16, 185, 129, 0.9);
            color: #6ee7b7;
        }
        .status-dot {
            width: 6px;
            height: 6px;
            border-radius: 999px;
        }
        .status-dot.pending { background: #f59e0b; }
        .status-dot.progress { background: #3b82f6; }
        .status-dot.resolved { background: #22c55e; }
        select {
            background: rgba(15, 23, 42, 0.9);
            border-radius: 999px;
            border: 1px solid rgba(148, 163, 184, 0.7);
            color: #e5e7eb;
            padding: 4px 7px;
            font-size: 11px;
            outline: none;
        }
        .btn-update {
            border-radius: 999px;
            border: none;
            background: var(--primary-soft);
            color: #dbeafe;
            font-size: 11px;
            padding: 4px 10px;
            cursor: pointer;
            transition: all 0.14s ease;
        }
        .btn-update:hover {
            background: rgba(37, 99, 235, 0.3);
        }
        .desc-cell { max-width: 260px; }
        .desc-text {
            max-height: 3.2em;
            overflow: hidden;
            text-overflow: ellipsis;
            display: -webkit-box;
            -webkit-line-clamp: 2;
            -webkit-box-orient: vertical;
            color: #e5e7eb;
        }
        .empty-state {
            text-align: center;
            padding: 32px 0;
            color: var(--text-muted);
            font-size: 13px;
        }
        .tag {
            font-size: 11px;
            padding: 2px 7px;
            border-radius: 999px;
            border: 1px solid rgba(148, 163, 184, 0.7);
            color: #e5e7eb;
            display: inline-block;
        }
        .footer {
            border-top: 1px solid rgba(15, 23, 42, 0.9);
            padding: 10px 6vw 16px;
            font-size: 11px;
            color: #6b7280;
            text-align: center;
            background: radial-gradient(circle at bottom, #020617 0, #020617 55%, #020617 100%);
        }
        .logout-link {
            font-size: 12px;
            color: #93c5fd;
            text-decoration: none;
            margin-left: 12px;
        }
    </style>
</head>
<body>
<header class="nav">
    <div class="nav-title">
        <div class="nav-badge">A</div>
        <div>
            <div style="font-size:13px; color:#9ca3af;">Admin Panel</div>
            <div style="font-size:11px; color:#6b7280;">Monitor & resolve student complaints</div>
        </div>
    </div>
    <nav class="nav-links">
        <a href="{{ url_for('student') }}">Student</a>
        <a href="{{ url_for('admin') }}" class="active">Admin Panel</a>
        <a href="{{ url_for('admin_logout') }}" class="logout-link">Logout</a>
    </nav>
</header>

<main class="page">
    <div class="header-row">
        <div class="page-title">
            Complaint Overview
            <span class="page-subtitle">
                All complaints submitted by students across categories. Update the status as you review.
            </span>
        </div>
        <div class="pill">
            <span class="pill-dot"></span>
            Live records from SQLite database
        </div>
    </div>

    <section class="card">
        {% with messages = get_flashed_messages() %}
            {% if messages %}
                {% for msg in messages %}
                    <div class="flash">{{ msg }}</div>
                {% endfor %}
            {% endif %}
        {% endwith %}

        <div class="table-wrapper">
            <table>
                <thead>
                    <tr>
                        <th style="width: 60px;">ID</th>
                        <th style="width: 130px;">Student</th>
                        <th style="width: 120px;">Category</th>
                        <th>Description</th>
                        <th style="width: 120px;">Submitted</th>
                        <th style="width: 120px;">Last Update</th>
                        <th style="width: 138px;">Status</th>
                        <th style="width: 140px;">Action</th>
                    </tr>
                </thead>
                <tbody>
                    {% if complaints %}
                        {% for c in complaints %}
                            <tr>
                                <td>#{{ c.id }}</td>
                                <td>
                                    <div style="font-size:12px; font-weight:500;">{{ c.student_name }}</div>
                                    <div style="font-size:11px; color:#9ca3af;">Student</div>
                                </td>
                                <td>
                                    <span class="tag">{{ c.category }}</span>
                                </td>
                                <td class="desc-cell">
                                    <div class="desc-text">{{ c.description }}</div>
                                </td>
                                <td>{{ c.created_at }}</td>
                                <td>{{ c.updated_at }}</td>
                                <td>
                                    {% set status = c.status %}
                                    {% if status == 'Pending' %}
                                        <span class="status-badge status-pending">
                                            <span class="status-dot pending"></span> Pending
                                        </span>
                                    {% elif status == 'In Progress' %}
                                        <span class="status-badge status-progress">
                                            <span class="status-dot progress"></span> In Progress
                                        </span>
                                    {% elif status == 'Resolved' %}
                                        <span class="status-badge status-resolved">
                                            <span class="status-dot resolved"></span> Resolved
                                        </span>
                                    {% else %}
                                        <span class="status-badge">
                                            <span class="status-dot"></span> {{ status }}
                                        </span>
                                    {% endif %}
                                </td>
                                <td>
                                    <form method="POST" action="{{ url_for('update_status') }}" style="display:flex; gap:6px; align-items:center;">
                                        <input type="hidden" name="complaint_id" value="{{ c.id }}">
                                        <select name="status">
                                            <option value="Pending" {% if c.status == 'Pending' %}selected{% endif %}>Pending</option>
                                            <option value="In Progress" {% if c.status == 'In Progress' %}selected{% endif %}>In Progress</option>
                                            <option value="Resolved" {% if c.status == 'Resolved' %}selected{% endif %}>Resolved</option>
                                        </select>
                                        <button type="submit" class="btn-update">Save</button>
                                    </form>
                                </td>
                            </tr>
                        {% endfor %}
                    {% else %}
                        <tr>
                            <td colspan="8">
                                <div class="empty-state">
                                    No complaints have been submitted yet. Once students start using the portal,
                                    new entries will appear here for review.
                                </div>
                            </td>
                        </tr>
                    {% endif %}
                </tbody>
            </table>
        </div>
    </section>
</main>

<footer class="footer">
    College Complaint Management System · Admin View
</footer>
</body>
</html>
"""

ADMIN_LOGIN_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Admin Login - College Complaint System</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <style>
        :root {
            --primary: #2563eb;
            --primary-dark: #1d4ed8;
            --bg: #020617;
            --card-bg: #020617;
            --text-main: #f9fafb;
            --text-muted: #9ca3af;
            --border-subtle: #1e293b;
        }
        * { box-sizing: border-box; }
        body {
            margin: 0;
            font-family: "Inter", system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
            background: radial-gradient(circle at top, #1e293b 0, #020617 55%);
            color: var(--text-main);
            min-height: 100vh;
            display: flex;
            flex-direction: column;
        }
        .nav {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 14px 6vw;
            border-bottom: 1px solid rgba(148, 163, 184, 0.25);
            backdrop-filter: blur(18px);
            background: rgba(15, 23, 42, 0.9);
        }
        .nav-title {
            display: flex;
            align-items: center;
            gap: 10px;
            font-weight: 600;
            letter-spacing: 0.04em;
        }
        .nav-badge {
            width: 32px;
            height: 32px;
            border-radius: 999px;
            background: linear-gradient(135deg, var(--primary), #a855f7);
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 17px;
        }
        .nav-links a {
            font-size: 14px;
            text-decoration: none;
            color: var(--text-muted);
            margin-left: 18px;
            padding-bottom: 4px;
            border-bottom: 2px solid transparent;
            transition: all 0.18s ease;
        }
        .nav-links a.active,
        .nav-links a:hover {
            color: var(--text-main);
            border-bottom-color: var(--primary);
        }
        .page {
            max-width: 420px;
            margin: 60px auto 32px;
            padding: 0 16px 32px;
            flex: 1;
        }
        .card {
            background: radial-gradient(circle at top left, rgba(37, 99, 235, 0.12), transparent 45%),
                        var(--card-bg);
            border-radius: 18px;
            padding: 22px 20px 20px;
            border: 1px solid rgba(148, 163, 184, 0.28);
            box-shadow: 0 18px 40px rgba(15, 23, 42, 0.8);
        }
        .card-title {
            font-size: 18px;
            font-weight: 600;
            margin-bottom: 4px;
        }
        .card-subtitle {
            font-size: 13px;
            color: var(--text-muted);
            margin-bottom: 14px;
        }
        label {
            display: block;
            font-size: 13px;
            margin-bottom: 4px;
            color: #e5e7eb;
        }
        .input {
            width: 100%;
            border-radius: 10px;
            border: 1px solid var(--border-subtle);
            padding: 9px 10px;
            font-size: 14px;
            font-family: inherit;
            background: rgba(15, 23, 42, 0.9);
            color: var(--text-main);
            outline: none;
            margin-bottom: 10px;
        }
        .input:focus {
            border-color: var(--primary);
            box-shadow: 0 0 0 1px rgba(37, 99, 235, 0.45);
            background: rgba(15, 23, 42, 0.98);
        }
        .btn-primary {
            width: 100%;
            border: none;
            border-radius: 999px;
            padding: 10px 20px;
            font-size: 14px;
            font-weight: 500;
            background: linear-gradient(135deg, var(--primary), var(--primary-dark));
            color: #e5e7eb;
            cursor: pointer;
            margin-top: 6px;
        }
        .flash {
            margin-bottom: 10px;
            border-radius: 10px;
            padding: 9px 10px;
            font-size: 13px;
            background: rgba(220, 38, 38, 0.18);
            border: 1px solid rgba(248, 113, 113, 0.8);
            color: #fecaca;
        }
        .hint {
            font-size: 11px;
            color: var(--text-muted);
            margin-top: 8px;
        }
        .footer {
            border-top: 1px solid rgba(15, 23, 42, 0.9);
            padding: 10px 6vw 16px;
            font-size: 11px;
            color: #6b7280;
            text-align: center;
            background: radial-gradient(circle at bottom, #020617 0, #020617 55%, #020617 100%);
        }
    </style>
</head>
<body>
<header class="nav">
    <div class="nav-title">
        <div class="nav-badge">A</div>
        <div>
            <div style="font-size:13px; color:#9ca3af;">Admin Login</div>
            <div style="font-size:11px; color:#6b7280;">Restricted access · Staff only</div>
        </div>
    </div>
    <nav class="nav-links">
        <a href="{{ url_for('student') }}">Student</a>
        <a href="{{ url_for('admin_login') }}" class="active">Admin</a>
    </nav>
</header>

<main class="page">
    <section class="card">
        <div class="card-title">Sign in as Administrator</div>
        <div class="card-subtitle">Only authorized staff can update complaint status.</div>

        {% with messages = get_flashed_messages() %}
            {% if messages %}
                {% for msg in messages %}
                    <div class="flash">{{ msg }}</div>
                {% endfor %}
            {% endif %}
        {% endwith %}

        <form method="POST">
            <label for="username">Username</label>
            <input class="input" type="text" id="username" name="username" required>

            <label for="password">Password</label>
            <input class="input" type="password" id="password" name="password" required>

            <button type="submit" class="btn-primary">Login</button>
        </form>

        <div class="hint">
            Demo credentials for project: username <strong>admin</strong>, password <strong>admin123</strong>.
        </div>
    </section>
</main>

<footer class="footer">
    College Complaint Management System · Admin Login
</footer>
</body>
</html>
"""


@app.route("/")
def index():
    return redirect(url_for("student"))


@app.route("/student")
def student():
    complaint_id = request.args.get("complaint_id")
    complaint = None
    if complaint_id:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM complaints WHERE id = ?", (complaint_id,))
        complaint = cursor.fetchone()
        conn.close()
    return render_template_string(STUDENT_TEMPLATE, complaint=complaint)


@app.route("/submit_complaint", methods=["POST"])
def submit_complaint():
    name = request.form.get("name", "").strip()
    category = request.form.get("category", "").strip()
    description = request.form.get("description", "").strip()

    if not name or not category or not description:
        flash("All fields are required.")
        return redirect(url_for("student"))

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO complaints (student_name, category, description, status, created_at, updated_at)
        VALUES (?, ?, ?, 'Pending', ?, ?)
        """,
        (name, category, description, now, now),
    )
    conn.commit()
    complaint_id = cursor.lastrowid
    conn.close()

    flash(
        f"Complaint submitted successfully. Your Complaint ID is {complaint_id}. Please note it for future reference."
    )
    return redirect(url_for("student", complaint_id=complaint_id))


@app.route("/track_complaint", methods=["POST"])
def track_complaint():
    complaint_id = request.form.get("complaint_id", "").strip()
    if not complaint_id.isdigit():
        flash("Please enter a valid numeric Complaint ID.")
        return redirect(url_for("student"))
    return redirect(url_for("student", complaint_id=complaint_id))


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session["is_admin"] = True
            flash("Logged in as admin.")
            return redirect(url_for("admin"))
        else:
            flash("Invalid admin credentials.")
    return render_template_string(ADMIN_LOGIN_TEMPLATE)


@app.route("/admin/logout")
def admin_logout():
    session.pop("is_admin", None)
    flash("You have been logged out.")
    return redirect(url_for("student"))


@app.route("/admin")
def admin():
    if not session.get("is_admin"):
        flash("Please login as admin to access the admin panel.")
        return redirect(url_for("admin_login"))

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM complaints ORDER BY created_at DESC, id DESC")
    complaints = cursor.fetchall()
    conn.close()
    return render_template_string(ADMIN_TEMPLATE, complaints=complaints)


@app.route("/update_status", methods=["POST"])
def update_status():
    if not session.get("is_admin"):
        flash("Only admin can change complaint status.")
        return redirect(url_for("admin_login"))

    complaint_id = request.form.get("complaint_id")
    new_status = request.form.get("status")

    if not complaint_id or not complaint_id.isdigit() or not new_status:
        flash("Invalid data for status update.")
        return redirect(url_for("admin"))

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        UPDATE complaints
        SET status = ?, updated_at = ?
        WHERE id = ?
        """,
        (new_status, now, complaint_id),
    )
    conn.commit()
    conn.close()

    flash(f"Status updated for Complaint ID {complaint_id}.")
    return redirect(url_for("admin"))


import os

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)