from pymongo import ASCENDING

ROOM_CAPACITY = 3
B_BLOCK_ROOMS = ["B-101", "B-102", "B-103", "B-104", "B-105", "B-106", "B-107", "B-108", "B-109", "B-110", "B-111", "B-112", "B-113", "B-114", "B-115"]
G_BLOCK_ROOMS = ["G-201", "G-202", "G-203", "G-204", "G-205", "G-206", "G-207", "G-208", "G-209", "G-210", "G-211", "G-212", "G-213", "G-214", "G-215"]

def init_indexes(db):
    db.users.create_index([("roll_number", ASCENDING)], unique=True)
    db.users.create_index([("role", ASCENDING)])
    db.users.create_index([("gender", ASCENDING)])
    db.rooms.create_index([("room_number", ASCENDING)], unique=True)
    db.rooms.create_index([("block", ASCENDING)])
    db.rooms.create_index([("status", ASCENDING)])
    db.complaints.create_index([("student_roll", ASCENDING)])
    db.complaints.create_index([("status", ASCENDING)])

def init_rooms(db):
    """Initialize B-Block and G-Block rooms if they do not exist."""
    rooms_col = db.rooms
    all_room_numbers = B_BLOCK_ROOMS + G_BLOCK_ROOMS
    existing = set(r["room_number"] for r in rooms_col.find({"room_number": {"$in": all_room_numbers}}, {"room_number": 1}))
    to_insert = []
    for rn in B_BLOCK_ROOMS:
        if rn not in existing:
            to_insert.append({
                "block": "B",
                "block_name": "B-Block",
                "room_number": rn,
                "gender": "Boys",
                "capacity": ROOM_CAPACITY,
                "occupants": [],
                "occupied_count": 0,
                "status": "Available"
            })
    for rn in G_BLOCK_ROOMS:
        if rn not in existing:
            to_insert.append({
                "block": "G",
                "block_name": "G-Block",
                "room_number": rn,
                "gender": "Girls",
                "capacity": ROOM_CAPACITY,
                "occupants": [],
                "occupied_count": 0,
                "status": "Available"
            })
    if to_insert:
        rooms_col.insert_many(to_insert)

def users(db):
    return db.users

def rooms(db):
    return db.rooms

def complaints(db):
    return db.complaints
