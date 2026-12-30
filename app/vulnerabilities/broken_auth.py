import base64
import hashlib
import hmac
import json

from flask import Blueprint, current_app, make_response, redirect, render_template, request, url_for

from app.db import get_db

bp = Blueprint("broken_auth", __name__, url_prefix="/broken-auth")

TOKEN_COOKIE = "lab_token"


def encode_part(raw):
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode()


def decode_part(text):
    padding = "=" * (-len(text) % 4)
    return base64.urlsafe_b64decode(text + padding)


def issue_token(payload, secret):
    header = encode_part(json.dumps({"alg": "HS256", "typ": "JWT"}, separators=(",", ":")).encode())
    body = encode_part(json.dumps(payload, separators=(",", ":")).encode())
    signature = encode_part(hmac.new(secret.encode(), f"{header}.{body}".encode(), hashlib.sha256).digest())
    return f"{header}.{body}.{signature}"


def verify_token(token, secret):
    try:
        header_part, body_part, signature = token.split(".")
    except ValueError:
        return None
    try:
        header = json.loads(decode_part(header_part))
    except Exception:
        return None
    if header.get("alg") == "none":
        return json.loads(decode_part(body_part))
    expected = encode_part(hmac.new(secret.encode(), f"{header_part}.{body_part}".encode(), hashlib.sha256).digest())
    if signature != expected:
        return None
    return json.loads(decode_part(body_part))


def read_claims():
    token = request.cookies.get(TOKEN_COOKIE, "")
    if not token:
        return None
    return verify_token(token, current_app.config["AUTH_SECRET"])


@bp.route("/", methods=["GET", "POST"])
def index():
    error = ""
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        user = get_db().execute(
            "SELECT id, username, role FROM users WHERE username = ? AND password = ?",
            (username, password),
        ).fetchone()
        if user is None:
            error = "wrong username or password"
        else:
            token = issue_token({"sub": user["id"], "user": user["username"], "role": user["role"]}, current_app.config["AUTH_SECRET"])
            response = make_response(redirect(url_for("broken_auth.me")))
            response.set_cookie(TOKEN_COOKIE, token)
            return response
    return render_template("broken_auth.html", error=error, claims=read_claims(), panel=None)


@bp.route("/me")
def me():
    claims = read_claims()
    if claims is None:
        return redirect(url_for("broken_auth.index"))
    return render_template("broken_auth.html", error="", claims=claims, panel=None)


@bp.route("/admin")
def admin():
    claims = read_claims()
    if claims is None or claims.get("role") != "admin":
        return render_template("broken_auth.html", error="admin role required", claims=claims, panel=None), 403
    users = get_db().execute("SELECT id, username, password, role, email FROM users ORDER BY id").fetchall()
    return render_template("broken_auth.html", error="", claims=claims, panel=[dict(row) for row in users])


@bp.route("/logout")
def logout():
    response = make_response(redirect(url_for("broken_auth.index")))
    response.delete_cookie(TOKEN_COOKIE)
    return response
