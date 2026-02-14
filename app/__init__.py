import os
from flask import Flask
from pymongo import MongoClient
from .db import init_indexes, init_rooms
from dotenv import load_dotenv

def create_app():
    load_dotenv()
    app = Flask(__name__)
    app.secret_key = os.environ.get("SECRET_KEY", "dev_secret_key")
    mongo_uri = os.environ.get("MONGO_URI", "")
    mongo_db_name = os.environ.get("MONGO_DB_NAME", "hostel_management")
    client = MongoClient(mongo_uri) if mongo_uri else MongoClient()
    db = client[mongo_db_name]
    app.config["DB"] = db
    init_indexes(db)
    init_rooms(db)
    from .blueprints.auth.routes import bp as auth_bp
    from .blueprints.student.routes import bp as student_bp
    from .blueprints.admin.routes import bp as admin_bp
    app.register_blueprint(auth_bp, url_prefix="/auth")
    from flask import redirect, url_for, session
    @app.route("/")
    def index():
        if session.get("user"):
            if session["user"].get("role") == "admin":
                return redirect(url_for("admin.dashboard"))
            return redirect(url_for("student.dashboard"))
        return redirect(url_for("auth.login"))
    app.register_blueprint(student_bp, url_prefix="/student")
    app.register_blueprint(admin_bp, url_prefix="/admin")
    return app
