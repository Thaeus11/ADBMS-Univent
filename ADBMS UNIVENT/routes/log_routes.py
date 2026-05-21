from flask import Blueprint, render_template, flash
from models.log_model import LogModel

log_bp = Blueprint("logs", __name__)
log_model = LogModel()


@log_bp.route("/admin/logs")
def activity_logs():
    try:
        logs = log_model.get_all_logs()
        return render_template("logs/list.html", logs=logs)
    except Exception as e:
        flash(f"Error loading logs: {e}", "error")
        return render_template("logs/list.html", logs=[])
