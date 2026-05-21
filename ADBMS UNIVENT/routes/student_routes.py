from flask import Blueprint, render_template, request, flash
from models.student_model import StudentModel

student_bp = Blueprint("students", __name__)
student_model = StudentModel()


@student_bp.route("/students")
def list_students():
    query = request.args.get("q", "")
    try:
        if query:
            students = student_model.search_student(query)
        else:
            students = student_model.get_all_students()
        return render_template("students/list.html", students=students, query=query)
    except Exception as e:
        flash(f"Error loading students: {e}", "error")
        return render_template("students/list.html", students=[], query=query)
