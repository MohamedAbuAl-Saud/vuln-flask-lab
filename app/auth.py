from functools import wraps

from flask import redirect, session, url_for


def current_user():
    user_id = session.get("user_id")
    if not user_id:
        return None
    return {"id": user_id, "username": session.get("username", "unknown"), "role": session.get("role", "user")}


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("user_id"):
            return redirect(url_for("sqli.login"))
        return view(*args, **kwargs)

    return wrapped


def login_user(user):
    session["user_id"] = user["id"]
    session["username"] = user["username"]
    session["role"] = user["role"]


def logout_user():
    session.clear()
