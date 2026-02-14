from flask import Blueprint, render_template, request, redirect, url_for, session, current_app, flash
from werkzeug.security import generate_password_hash, check_password_hash
from ...db import users

bp = Blueprint("auth", __name__, template_folder="../../templates")

ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"

@bp.get("/register")
def register():
    return render_template("register.html")

@bp.post("/register")
def register_post():
    db = current_app.config["DB"]
    full_name = request.form.get("full_name", "").strip()
    roll_number = request.form.get("roll_number", "").strip()
    gender = request.form.get("gender", "").strip()
    branch = request.form.get("branch", "").strip()
    mobile_no = request.form.get("mobile_no", "").strip()
    address = request.form.get("address", "").strip()
    password = request.form.get("password", "")
    if not full_name or not roll_number or not password or not gender or not branch or not mobile_no or not address:
        flash("All fields are required")
        return redirect(url_for("auth.register"))
    if gender not in ("Male", "Female"):
        flash("Invalid gender selection")
        return redirect(url_for("auth.register"))
    password_hash = generate_password_hash(password)
    try:
        users(db).insert_one({
            "full_name": full_name, "roll_number": roll_number, "gender": gender,
            "branch": branch, "mobile_no": mobile_no, "address": address,
            "password_hash": password_hash, "role": "student",
            "room_number": None, "block": None
        })
    except Exception:
        flash("Roll number already exists")
        return redirect(url_for("auth.register"))
    session["user"] = {"role": "student", "roll_number": roll_number, "full_name": full_name}
    return redirect(url_for("student.dashboard"))

@bp.get("/login")
def login():
    return render_template("login.html")

@bp.post("/login")
def login_post():
    db = current_app.config["DB"]
    roll_number = request.form.get("roll_number", "").strip()
    password = request.form.get("password", "")
    user = users(db).find_one({"roll_number": roll_number, "role": "student"})
    if not user or not check_password_hash(user.get("password_hash", ""), password):
        flash("Invalid credentials")
        return redirect(url_for("auth.login"))
    session["user"] = {"role": "student", "roll_number": user["roll_number"], "full_name": user["full_name"]}
    return redirect(url_for("student.dashboard"))

@bp.get("/admin/login")
def admin_login():
    return render_template("admin_login.html")

@bp.post("/admin/login")
def admin_login_post():
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")
    if username != ADMIN_USERNAME or password != ADMIN_PASSWORD:
        flash("Invalid admin credentials")
        return redirect(url_for("auth.admin_login"))
    session["user"] = {"role": "admin", "username": username}
    return redirect(url_for("admin.dashboard"))

@bp.get("/logout")
def logout():
    session.pop("user", None)
    return redirect(url_for("auth.login"))
