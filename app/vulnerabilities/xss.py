from flask import Blueprint, redirect, render_template, request, url_for

from app.db import get_db

bp = Blueprint("xss", __name__, url_prefix="/xss")


@bp.route("/")
def index():
    query = request.args.get("q", "")
    comments = get_db().execute("SELECT id, author, body FROM comments ORDER BY id DESC").fetchall()
    return render_template("xss.html", query=query, comments=comments)


@bp.route("/comment", methods=["POST"])
def comment():
    author = request.form.get("author", "anonymous")[:40]
    body = request.form.get("body", "")
    if body.strip():
        db = get_db()
        db.execute("INSERT INTO comments (author, body) VALUES (?, ?)", (author, body))
        db.commit()
    return redirect(url_for("xss.index"))
