from functools import wraps
from flask import session, redirect, url_for

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if "user" not in session:
            return redirect(url_for("auth.login"))
        return fn(*args, **kwargs)
    return wrapper

def role_required(role):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            u = session.get("user")
            if not u:
                return redirect(url_for("auth.login"))
            if u.get("role") != role:
                if u.get("role") == "admin":
                    return redirect(url_for("admin.dashboard"))
                return redirect(url_for("student.dashboard"))
            return fn(*args, **kwargs)
        return wrapper
    return decorator
