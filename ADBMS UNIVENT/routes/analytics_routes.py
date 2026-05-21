from flask import Blueprint, render_template, request, flash, redirect, url_for
from models.analytics_model import AnalyticsModel
from models.event_model import EventModel

analytics_bp = Blueprint("analytics", __name__)
analytics_model = AnalyticsModel()
event_model = EventModel()


@analytics_bp.route("/analytics")
def dashboard():
    try:
        events = analytics_model.get_all_events_for_picker()
        return render_template("analytics/picker.html", events=events)
    except Exception as e:
        flash(f"Error loading events: {e}", "error")
        return render_template("analytics/picker.html", events=[])


@analytics_bp.route("/analytics/event/<int:event_id>")
def event_analytics(event_id):
    try:
        event = event_model.get_event_by_id(event_id)
        if not event:
            flash("Event not found.", "error")
            return redirect(url_for("analytics.dashboard"))

        total = analytics_model.get_total_by_event(event_id)
        attended = analytics_model.get_attended_count(event_id)
        by_department = analytics_model.get_by_department_event(event_id)
        by_year = analytics_model.get_by_year_event(event_id)
        by_course = analytics_model.get_by_course_event(event_id)

        return render_template(
            "analytics/dashboard.html",
            event=event,
            total=total,
            attended=attended,
            by_department=by_department,
            by_year=by_year,
            by_course=by_course
        )
    except Exception as e:
        flash(f"Error loading analytics: {e}", "error")
        return redirect(url_for("analytics.dashboard"))
