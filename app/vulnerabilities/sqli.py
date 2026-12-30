import sqlite3

from flask import Blueprint, redirect, render_template, request, session, url_for

from app.auth import login_user
from app.db import get_db

bp = Blueprint("sqli", __name__, url_prefix="/sqli")


@bp.route("/", methods=["GET", "POST"])
def login():
    query = ""
    result = None
    error = None
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        query = f"SELECT id, username, role, email FROM users WHERE username = '{username}' AND password = '{password}'"
        try:
            rows = get_db().execute(query).fetchall()
        except sqlite3.Error as failure:
            error = str(failure)
            rows = []
        if rows:
            result = [dict(row) for row in rows]
            login_user(result[0])
    return render_template("sqli.html", query=query, result=result, error=error)


@bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("sqli.login"))
