from flask import Flask, render_template, session, redirect, url_for, flash
from functools import wraps
from routes.event_routes import event_bp
from routes.registration_routes import registration_bp
from routes.analytics_routes import analytics_bp
from routes.student_routes import student_bp
from routes.auth_routes import auth_bp
from routes.student_portal_routes import student_portal_bp
from routes.log_routes import log_bp
from models.event_model import EventModel
from config import get_connection
from mysql.connector import Error

app = Flask(__name__)
app.secret_key = "univent_secret_key_2024"
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_type" not in session:
            flash("Please log in first.", "error")
            return redirect(url_for("auth.landing"))
        return f(*args, **kwargs)
    return decorated


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if session.get("user_type") != "admin":
            flash("Admin access required.", "error")
            return redirect(url_for("auth.landing"))
        return f(*args, **kwargs)
    return decorated


@event_bp.before_request
def guard_events():
    if session.get("user_type") != "admin":
        flash("Admin access required.", "error")
        return redirect(url_for("auth.landing"))

@registration_bp.before_request
def guard_registrations():
    if session.get("user_type") != "admin":
        flash("Admin access required.", "error")
        return redirect(url_for("auth.landing"))

@analytics_bp.before_request
def guard_analytics():
    if session.get("user_type") != "admin":
        flash("Admin access required.", "error")
        return redirect(url_for("auth.landing"))

@student_bp.before_request
def guard_students():
    if session.get("user_type") != "admin":
        flash("Admin access required.", "error")
        return redirect(url_for("auth.landing"))

@log_bp.before_request
def guard_logs():
    if session.get("user_type") != "admin":
        flash("Admin access required.", "error")
        return redirect(url_for("auth.landing"))


app.register_blueprint(auth_bp)
app.register_blueprint(event_bp)
app.register_blueprint(registration_bp)
app.register_blueprint(analytics_bp)
app.register_blueprint(student_bp)
app.register_blueprint(student_portal_bp)
app.register_blueprint(log_bp)

event_model = EventModel()


def get_dashboard_stats():
    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT COUNT(*) AS cnt FROM events")
        total_events = cursor.fetchone()["cnt"]
        cursor.execute("SELECT COUNT(*) AS cnt FROM students")
        total_students = cursor.fetchone()["cnt"]
        cursor.execute("SELECT COUNT(*) AS cnt FROM registrations WHERE status IN ('Confirmed','Attended')")
        total_registrations = cursor.fetchone()["cnt"]
        cursor.execute("SELECT COUNT(*) AS cnt FROM events WHERE status = 'Upcoming'")
        upcoming_events = cursor.fetchone()["cnt"]
        cursor.close()
        connection.close()
        return total_events, total_students, total_registrations, upcoming_events
    except Error:
        return 0, 0, 0, 0


@app.route("/admin/dashboard")
@admin_required
def admin_dashboard():
    try:
        events = event_model.get_all_events()
        recent_events = events[:6]
        total_events, total_students, total_registrations, upcoming_events = get_dashboard_stats()
        return render_template(
            "index.html",
            recent_events=recent_events,
            total_events=total_events,
            total_students=total_students,
            total_registrations=total_registrations,
            upcoming_events=upcoming_events
        )
    except Exception:
        return render_template(
            "index.html",
            recent_events=[], total_events=0,
            total_students=0, total_registrations=0, upcoming_events=0
        )


@app.route("/student/dashboard")
@login_required
def student_dashboard():
    if session.get("user_type") != "student":
        return redirect(url_for("admin_dashboard"))
    try:
        events = event_model.get_all_events()
        upcoming = [e for e in events if e["status"] in ("Upcoming", "Ongoing")]
        return render_template("student_portal/dashboard.html", events=upcoming[:6])
    except Exception:
        return render_template("student_portal/dashboard.html", events=[])


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
