from flask import Blueprint, render_template, session, current_app, request, redirect, url_for, flash
from ...utils.auth import login_required, role_required
from ...db import users, complaints, rooms
from datetime import datetime

bp = Blueprint("student", __name__, template_folder="../../templates")

@bp.get("/dashboard")
@login_required
@role_required("student")
def dashboard():
    db = current_app.config["DB"]
    u = users(db).find_one({"roll_number": session["user"]["roll_number"]})
    my_complaints = list(complaints(db).find({"student_roll": u["roll_number"]}).sort("created_at", -1))
    return render_template("student_dashboard.html", user=u, complaints=my_complaints)

@bp.get("/profile")
@login_required
@role_required("student")
def profile():
    db = current_app.config["DB"]
    u = users(db).find_one({"roll_number": session["user"]["roll_number"]})
    r = None
    if u.get("room_number"):
        r = rooms(db).find_one({"room_number": u["room_number"]})
    return render_template("profile.html", user=u, room=r)

@bp.get("/complaints/new")
@login_required
@role_required("student")
def complaint_new():
    return render_template("complaint_new.html")

@bp.post("/complaints")
@login_required
@role_required("student")
def complaint_create():
    db = current_app.config["DB"]
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    if not title or not description:
        flash("Title and description are required")
        return redirect(url_for("student.complaint_new"))
    complaints(db).insert_one({"student_roll": session["user"]["roll_number"], "title": title, "description": description, "status": "Pending", "created_at": datetime.utcnow()})
    return redirect(url_for("student.dashboard"))
