from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from models.event_model import EventModel
from models.registration_model import RegistrationModel
from models.log_model import LogModel
from functools import wraps

student_portal_bp = Blueprint("student_portal", __name__)
event_model = EventModel()
registration_model = RegistrationModel()
log_model = LogModel()


def student_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if session.get("user_type") != "student":
            flash("Please log in as a student to access this page.", "error")
            return redirect(url_for("auth.landing"))
        return f(*args, **kwargs)
    return decorated


@student_portal_bp.route("/student/events")
@student_required
def browse_events():
    try:
        events = event_model.get_all_events()
        return render_template("student_portal/events.html", events=events)
    except Exception as e:
        flash(f"Error loading events: {e}", "error")
        return render_template("student_portal/events.html", events=[])


@student_portal_bp.route("/student/events/<int:event_id>")
@student_required
def event_detail(event_id):
    try:
        event = event_model.get_event_by_id(event_id)
        if not event:
            flash("Event not found.", "error")
            return redirect(url_for("student_portal.browse_events"))

        my_regs = registration_model.get_student_registrations(session["user_id"])
        already_registered = any(
            r["event_name"] == event["event_name"] and r["status"] == "Confirmed"
            for r in my_regs
        )
        return render_template("student_portal/event_detail.html",
                               event=event, already_registered=already_registered)
    except Exception as e:
        flash(f"Error loading event: {e}", "error")
        return redirect(url_for("student_portal.browse_events"))


@student_portal_bp.route("/student/register/<int:event_id>", methods=["POST"])
@student_required
def register_for_event(event_id):
    try:
        result = registration_model.register_student(session["user_id"], event_id)
        if result.startswith("SUCCESS"):
            flash(result.replace("SUCCESS: ", ""), "success")
            log_model.log(
                "student", session["user_id"], session["user_name"],
                "STUDENT_REGISTER",
                f"Student registered for event ID {event_id}"
            )
        else:
            flash(result.replace("ERROR: ", ""), "error")
    except Exception as e:
        flash(f"Registration failed: {e}", "error")
    return redirect(url_for("student_portal.my_registrations"))


@student_portal_bp.route("/student/cancel/<int:event_id>", methods=["POST"])
@student_required
def cancel_registration(event_id):
    try:
        result = registration_model.cancel_registration(session["user_id"], event_id)
        if result.startswith("SUCCESS"):
            flash("Your registration has been cancelled.", "success")
            log_model.log(
                "student", session["user_id"], session["user_name"],
                "STUDENT_CANCEL",
                f"Student cancelled registration for event ID {event_id}"
            )
        else:
            flash(result.replace("ERROR: ", ""), "error")
    except Exception as e:
        flash(f"Cancellation failed: {e}", "error")
    return redirect(url_for("student_portal.my_registrations"))


@student_portal_bp.route("/student/my-registrations")
@student_required
def my_registrations():
    try:
        registrations = registration_model.get_student_registrations(session["user_id"])
        return render_template("student_portal/my_registrations.html", registrations=registrations)
    except Exception as e:
        flash(f"Error loading registrations: {e}", "error")
        return render_template("student_portal/my_registrations.html", registrations=[])
