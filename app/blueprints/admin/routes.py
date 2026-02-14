from flask import Blueprint, render_template, session, current_app, request, redirect, url_for, flash
from ...utils.auth import login_required, role_required
from ...db import users, complaints, rooms, B_BLOCK_ROOMS, G_BLOCK_ROOMS
from bson.objectid import ObjectId

bp = Blueprint("admin", __name__, template_folder="../../templates")

VALID_ROOM_NUMBERS = set(B_BLOCK_ROOMS + G_BLOCK_ROOMS)

def _gender_matches_room(student_gender, room_gender):
    """Male -> Boys, Female -> Girls"""
    if not student_gender or not room_gender:
        return False
    return (student_gender == "Male" and room_gender == "Boys") or (student_gender == "Female" and room_gender == "Girls")

def _remove_student_from_room(db, roll_number, room_number):
    """Remove student from a room and update room status."""
    r = rooms(db).find_one({"room_number": room_number})
    if not r or "occupants" not in r:
        return
    occ = r.get("occupants") or []
    if roll_number not in occ:
        return
    occ = [x for x in occ if x != roll_number]
    new_count = len(occ)
    new_status = "Full" if new_count >= 3 else "Available"  # Should not happen for removal
    new_status = "Available"  # After removal, always has space
    rooms(db).update_one(
        {"room_number": room_number},
        {"$set": {"occupants": occ, "occupied_count": new_count, "status": new_status}}
    )

@bp.get("/dashboard")
@login_required
@role_required("admin")
def dashboard():
    db = current_app.config["DB"]
    total_students = users(db).count_documents({"role": "student"})
    # New room model: Full = status "Full", Available = status "Available"
    full_rooms = rooms(db).count_documents({"status": "Full"})
    available_rooms = rooms(db).count_documents({"status": "Available", "block": {"$in": ["B", "G"]}})
    # Also count legacy rooms (no block)
    legacy_occupied = rooms(db).count_documents({"block": {"$exists": False}, "occupied_by": {"$ne": None}})
    legacy_vacant = rooms(db).count_documents({"block": {"$exists": False}, "occupied_by": None})
    occupied = full_rooms + legacy_occupied
    vacant = available_rooms + legacy_vacant
    pending_complaints = complaints(db).count_documents({"status": "Pending"})
    return render_template("admin_dashboard.html", stats={"students": total_students, "occupied": occupied, "vacant": vacant, "pending": pending_complaints})

@bp.get("/students")
@login_required
@role_required("admin")
def students_list():
    db = current_app.config["DB"]
    roll_search = request.args.get("roll_no", "").strip()
    if roll_search:
        import re
        pattern = re.escape(roll_search)
        all_students = list(users(db).find({"role": "student", "roll_number": {"$regex": pattern, "$options": "i"}}).sort("full_name", 1))
    else:
        all_students = list(users(db).find({"role": "student"}).sort("full_name", 1))
    return render_template("admin_students.html", students=all_students, roll_search=roll_search)

@bp.get("/students/view")
@login_required
@role_required("admin")
def student_detail():
    db = current_app.config["DB"]
    roll_number = request.args.get("roll_number", "").strip()
    if not roll_number:
        flash("Roll number is required")
        return redirect(url_for("admin.students_list"))
    student = users(db).find_one({"roll_number": roll_number, "role": "student"})
    if not student:
        flash("Student not found")
        return redirect(url_for("admin.students_list"))
    room = None
    if student.get("room_number"):
        room = rooms(db).find_one({"room_number": student["room_number"]})
    student_complaints = list(complaints(db).find({"student_roll": roll_number}).sort("created_at", -1))
    return render_template("admin_student_detail.html", student=student, room=room, complaints=student_complaints)

@bp.post("/students/delete")
@login_required
@role_required("admin")
def delete_student():
    db = current_app.config["DB"]
    roll_number = request.form.get("roll_number", "").strip()
    if not roll_number:
        flash("Invalid request")
        return redirect(url_for("admin.students_list"))
    student = users(db).find_one({"roll_number": roll_number, "role": "student"})
    if not student:
        flash("Student not found")
        return redirect(url_for("admin.students_list"))
    # Remove from room if allocated
    room_number = student.get("room_number")
    if room_number:
        if room_number in VALID_ROOM_NUMBERS:
            _remove_student_from_room(db, roll_number, room_number)
        else:
            rooms(db).update_one({"room_number": room_number}, {"$set": {"occupied_by": None}})
    users(db).delete_one({"_id": student["_id"]})
    flash("Student deleted successfully.", "success")
    return redirect(url_for("admin.students_list"))

@bp.post("/students/set-gender")
@login_required
@role_required("admin")
def set_student_gender():
    db = current_app.config["DB"]
    roll_number = request.form.get("roll_number", "").strip()
    gender = request.form.get("gender", "").strip()
    if not roll_number or gender not in ("Male", "Female"):
        flash("Invalid request")
        return redirect(url_for("admin.students_list"))
    result = users(db).update_one({"roll_number": roll_number, "role": "student"}, {"$set": {"gender": gender}})
    if result.modified_count:
        flash("Gender updated successfully.", "success")
    else:
        flash("Student not found or gender unchanged")
    return redirect(url_for("admin.students_list"))

@bp.get("/rooms")
@login_required
@role_required("admin")
def rooms_list():
    db = current_app.config["DB"]
    block_filter = request.args.get("block", "").strip()
    status_filter = request.args.get("status", "").strip()
    query = {}
    if block_filter == "B":
        query["block"] = "B"
    elif block_filter == "G":
        query["block"] = "G"
    if status_filter == "Available":
        query["status"] = "Available"
    elif status_filter == "Full":
        query["status"] = "Full"
    all_rooms = list(rooms(db).find(query).sort([("block", 1), ("room_number", 1)]))
    available_for_allocation = list(rooms(db).find({"status": "Available", "block": {"$in": ["B", "G"]}}).sort("room_number", 1))
    return render_template("admin_rooms.html", rooms=all_rooms, available_rooms=available_for_allocation, block_filter=block_filter, status_filter=status_filter)

@bp.post("/rooms/allocate")
@login_required
@role_required("admin")
def allocate_room():
    db = current_app.config["DB"]
    roll_number = request.form.get("roll_number", "").strip()
    room_number = request.form.get("room_number", "").strip()
    if not roll_number or not room_number:
        flash("Roll number and room number are required")
        return redirect(url_for("admin.rooms_list"))
    # Only allow new-format rooms
    if room_number not in VALID_ROOM_NUMBERS:
        flash("Invalid room number. Use B-101 to B-115 or G-201 to G-215.")
        return redirect(url_for("admin.rooms_list"))
    student = users(db).find_one({"roll_number": roll_number, "role": "student"})
    if not student:
        flash("Student not found")
        return redirect(url_for("admin.rooms_list"))
    student_gender = student.get("gender")
    if not student_gender:
        flash("Student gender is not set. Please ensure the student has a gender (re-register or update profile).")
        return redirect(url_for("admin.rooms_list"))
    room = rooms(db).find_one({"room_number": room_number})
    if not room:
        flash("Room not found")
        return redirect(url_for("admin.rooms_list"))
    room_gender = room.get("gender")
    if not _gender_matches_room(student_gender, room_gender):
        flash(f"Gender mismatch: Student is {student_gender}, but room is for {room_gender}.")
        return redirect(url_for("admin.rooms_list"))
    occupied_count = room.get("occupied_count", 0)
    occupants = room.get("occupants") or []
    if occupied_count >= 3 or room.get("status") == "Full":
        flash("Room is full. Cannot allocate.")
        return redirect(url_for("admin.rooms_list"))
    if roll_number in occupants:
        flash("Student is already in this room.")
        return redirect(url_for("admin.rooms_list"))
    # If student has existing room (new format), remove from old room
    old_room = student.get("room_number")
    if old_room and old_room in VALID_ROOM_NUMBERS:
        _remove_student_from_room(db, roll_number, old_room)
    # Legacy room (old format) - clear occupied_by if exists
    if old_room and old_room not in VALID_ROOM_NUMBERS:
        rooms(db).update_one({"room_number": old_room}, {"$set": {"occupied_by": None}})
    # Add to new room
    new_occupants = occupants + [roll_number]
    new_count = len(new_occupants)
    new_status = "Full" if new_count >= 3 else "Available"
    rooms(db).update_one(
        {"room_number": room_number},
        {"$set": {"occupants": new_occupants, "occupied_count": new_count, "status": new_status}}
    )
    block = room.get("block", "B" if room_number.startswith("B") else "G")
    users(db).update_one(
        {"_id": student["_id"]},
        {"$set": {"room_number": room_number, "block": block}}
    )
    flash("Room allocated successfully.", "success")
    return redirect(url_for("admin.rooms_list"))

@bp.get("/complaints")
@login_required
@role_required("admin")
def complaints_list():
    db = current_app.config["DB"]
    all_complaints = list(complaints(db).find({}).sort("created_at", -1))
    for c in all_complaints:
        c["id"] = str(c["_id"])
        student = users(db).find_one({"roll_number": c.get("student_roll"), "role": "student"}, {"room_number": 1})
        c["room_number"] = student.get("room_number") if student else None
    return render_template("admin_complaints.html", complaints=all_complaints)

@bp.post("/complaints/status")
@login_required
@role_required("admin")
def complaint_status():
    db = current_app.config["DB"]
    cid = request.form.get("id", "").strip()
    status = request.form.get("status", "").strip()
    if status not in ["Pending", "Resolved"]:
        flash("Invalid status")
        return redirect(url_for("admin.complaints_list"))
    complaints(db).update_one({"_id": ObjectId(cid)}, {"$set": {"status": status}})
    return redirect(url_for("admin.complaints_list"))
