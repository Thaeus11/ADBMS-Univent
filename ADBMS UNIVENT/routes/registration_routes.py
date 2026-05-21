from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, session
from models.registration_model import RegistrationModel
from models.event_model import EventModel
from models.student_model import StudentModel
from models.log_model import LogModel

registration_bp = Blueprint("registrations", __name__)
registration_model = RegistrationModel()
event_model = EventModel()
student_model = StudentModel()
log_model = LogModel()


@registration_bp.route("/registrations")
def list_registrations():
    try:
        events = event_model.get_all_events()
        return render_template("registrations/list.html", events=events)
    except Exception as e:
        flash(f"Error loading events: {e}", "error")
        return render_template("registrations/list.html", events=[])


@registration_bp.route("/registrations/event/<int:event_id>")
def event_registrations(event_id):
    try:
        event = event_model.get_event_by_id(event_id)
        registrations = registration_model.get_event_registrations(event_id)
        return render_template("registrations/event_detail.html",
                               event=event, registrations=registrations)
    except Exception as e:
        flash(f"Error loading registrations: {e}", "error")
        return redirect(url_for("registrations.list_registrations"))


@registration_bp.route("/registrations/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        student_id = request.form.get("student_id")
        event_id = request.form.get("event_id")

        if not student_id or not event_id:
            flash("Please select both a student and an event.", "error")
        else:
            try:
                result = registration_model.register_student(int(student_id), int(event_id))
                if result.startswith("SUCCESS"):
                    flash(result.replace("SUCCESS: ", ""), "success")
                    log_model.log(
                        session["user_type"], session["user_id"], session["user_name"],
                        "REGISTER_STUDENT",
                        f"Registered student ID {student_id} for event ID {event_id}"
                    )
                else:
                    flash(result.replace("ERROR: ", ""), "error")
            except Exception as e:
                flash(f"Registration failed: {e}", "error")

        return redirect(url_for("registrations.register"))

    events = event_model.get_all_events()
    students = student_model.get_all_students()
    return render_template("registrations/register.html", events=events, students=students)


@registration_bp.route("/registrations/cancel", methods=["POST"])
def cancel_registration():
    student_id = request.form.get("student_id")
    event_id = request.form.get("event_id")
    redirect_event = request.form.get("redirect_event_id", "")

    try:
        result = registration_model.cancel_registration(int(student_id), int(event_id))
        if result.startswith("SUCCESS"):
            flash(result.replace("SUCCESS: ", ""), "success")
            log_model.log(
                session["user_type"], session["user_id"], session["user_name"],
                "CANCEL_REGISTRATION",
                f"Cancelled registration — student ID {student_id}, event ID {event_id}"
            )
        else:
            flash(result.replace("ERROR: ", ""), "error")
    except Exception as e:
        flash(f"Cancellation failed: {e}", "error")

    if redirect_event:
        return redirect(url_for("registrations.event_registrations", event_id=redirect_event))
    return redirect(url_for("registrations.list_registrations"))


@registration_bp.route("/registrations/attend/<int:registration_id>", methods=["POST"])
def mark_attended(registration_id):
    event_id = request.form.get("event_id", "")
    try:
        registration_model.mark_attended(registration_id)
        flash("Student marked as attended.", "success")
        log_model.log(
            session["user_type"], session["user_id"], session["user_name"],
            "MARK_ATTENDED",
            f"Marked registration ID {registration_id} as attended"
        )
    except Exception as e:
        flash(f"Error marking attendance: {e}", "error")

    if event_id:
        return redirect(url_for("registrations.event_registrations", event_id=event_id))
    return redirect(url_for("registrations.list_registrations"))


@registration_bp.route("/api/availability/<int:event_id>")
def get_availability(event_id):
    try:
        availability = registration_model.get_event_availability(event_id)
        return jsonify(availability)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@registration_bp.route("/registrations/student/<int:student_id>")
def student_registrations(student_id):
    try:
        registrations = registration_model.get_student_registrations(student_id)
        students = student_model.get_all_students()
        student = next((s for s in students if s["student_id"] == student_id), None)
        return render_template("registrations/student_detail.html",
                               student=student, registrations=registrations)
    except Exception as e:
        flash(f"Error loading student registrations: {e}", "error")
        return redirect(url_for("registrations.list_registrations"))
