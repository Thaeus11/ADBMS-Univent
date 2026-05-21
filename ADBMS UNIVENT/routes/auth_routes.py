from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from models.auth_model import AuthModel
from models.log_model import LogModel

auth_bp = Blueprint("auth", __name__)
auth_model = AuthModel()
log_model = LogModel()


@auth_bp.route("/")
def landing():
    if "user_type" in session:
        return redirect(url_for("auth.home"))
    return render_template("auth/landing.html")


@auth_bp.route("/login/<user_type>", methods=["GET", "POST"])
def login(user_type):
    if user_type not in ("admin", "student"):
        return redirect(url_for("auth.landing"))

    if "user_type" in session:
        return redirect(url_for("auth.home"))

    if request.method == "POST":
        try:
            if user_type == "student":
                student_number = request.form.get("student_number", "").strip()
                password = request.form.get("password", "")
                user = auth_model.login_student(student_number, password)
                if user:
                    session.permanent = False
                    session["user_type"] = "student"
                    session["user_id"] = user["student_id"]
                    session["user_name"] = user["full_name"]
                    session["student_number"] = user["student_number"]
                    log_model.log(
                        "student", user["student_id"], user["full_name"],
                        "LOGIN",
                        f"Student logged in: {user['student_number']}"
                    )
                    flash(f"Welcome back, {user['full_name']}!", "success")
                    return redirect(url_for("auth.home"))
                else:
                    flash("Invalid student number or password.", "error")

            elif user_type == "admin":
                username = request.form.get("username", "").strip()
                password = request.form.get("password", "")
                user = auth_model.login_admin(username, password)
                if user:
                    session.permanent = False
                    session["user_type"] = "admin"
                    session["user_id"] = user["admin_id"]
                    session["user_name"] = user["full_name"]
                    log_model.log(
                        "admin", user["admin_id"], user["full_name"],
                        "LOGIN",
                        f"Admin logged in: {username}"
                    )
                    flash(f"Welcome, {user['full_name']}!", "success")
                    return redirect(url_for("auth.home"))
                else:
                    flash("Invalid username or password.", "error")

        except Exception as e:
            flash(f"Login error: {e}", "error")

    return render_template("auth/login.html", user_type=user_type)


@auth_bp.route("/logout")
def logout():
    if "user_id" in session:
        log_model.log(
            session.get("user_type", "unknown"),
            session.get("user_id", 0),
            session.get("user_name", "Unknown"),
            "LOGOUT",
            f"{session.get('user_name', 'Unknown')} logged out"
        )
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("auth.landing"))


@auth_bp.route("/home")
def home():
    if "user_type" not in session:
        return redirect(url_for("auth.landing"))
    if session["user_type"] == "admin":
        return redirect(url_for("admin_dashboard"))
    else:
        return redirect(url_for("student_dashboard"))
