from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from models.event_model import EventModel
from models.log_model import LogModel

event_bp = Blueprint("events", __name__)
event_model = EventModel()
log_model = LogModel()


@event_bp.route("/events")
def list_events():
    try:
        events = event_model.get_all_events()
        return render_template("events/list.html", events=events)
    except Exception as e:
        flash(f"Error loading events: {e}", "error")
        return render_template("events/list.html", events=[])


@event_bp.route("/events/create", methods=["GET", "POST"])
def create_event():
    if request.method == "POST":
        try:
            event_model.create_event(
                event_name=request.form["event_name"],
                description=request.form.get("description", ""),
                event_date=request.form["event_date"],
                event_time=request.form["event_time"],
                venue_name=request.form["venue_name"],
                category_id=int(request.form["category_id"]),
                max_attendees=int(request.form["max_attendees"]),
                organizer=request.form.get("organizer", "")
            )
            flash("Event created successfully!", "success")
            log_model.log(
                session["user_type"], session["user_id"], session["user_name"],
                "CREATE_EVENT",
                f"Created event: {request.form['event_name']}"
            )
            return redirect(url_for("events.list_events"))
        except Exception as e:
            flash(f"Error creating event: {e}", "error")

    categories = event_model.get_categories()
    return render_template("events/form.html", categories=categories, event=None)


@event_bp.route("/events/<int:event_id>/edit", methods=["GET", "POST"])
def edit_event(event_id):
    if request.method == "POST":
        try:
            event_model.update_event(
                event_id=event_id,
                event_name=request.form["event_name"],
                description=request.form.get("description", ""),
                event_date=request.form["event_date"],
                event_time=request.form["event_time"],
                venue_name=request.form["venue_name"],
                category_id=int(request.form["category_id"]),
                max_attendees=int(request.form["max_attendees"]),
                organizer=request.form.get("organizer", ""),
                status=request.form["status"]
            )
            flash("Event updated successfully!", "success")
            log_model.log(
                session["user_type"], session["user_id"], session["user_name"],
                "UPDATE_EVENT",
                f"Updated event ID {event_id}: {request.form['event_name']}"
            )
            return redirect(url_for("events.list_events"))
        except Exception as e:
            flash(f"Error updating event: {e}", "error")

    event = event_model.get_event_by_id(event_id)
    if not event:
        flash("Event not found.", "error")
        return redirect(url_for("events.list_events"))

    import datetime
    if isinstance(event.get("event_time"), datetime.timedelta):
        total_seconds = int(event["event_time"].total_seconds())
        hours, remainder = divmod(total_seconds, 3600)
        minutes = remainder // 60
        event["event_time"] = f"{hours:02d}:{minutes:02d}"

    categories = event_model.get_categories()
    return render_template("events/form.html", categories=categories, event=event)


@event_bp.route("/events/<int:event_id>/delete", methods=["POST"])
def delete_event(event_id):
    try:
        event_model.delete_event(event_id)
        flash("Event deleted successfully.", "success")
        log_model.log(
            session["user_type"], session["user_id"], session["user_name"],
            "DELETE_EVENT",
            f"Deleted event ID {event_id}"
        )
    except Exception as e:
        flash(f"Error deleting event: {e}", "error")
    return redirect(url_for("events.list_events"))


@event_bp.route("/events/<int:event_id>")
def view_event(event_id):
    try:
        event = event_model.get_event_by_id(event_id)
        if not event:
            flash("Event not found.", "error")
            return redirect(url_for("events.list_events"))
        return render_template("events/detail.html", event=event)
    except Exception as e:
        flash(f"Error loading event: {e}", "error")
        return redirect(url_for("events.list_events"))
