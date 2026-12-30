import os

from flask import Blueprint, current_app, jsonify, render_template, request

bp = Blueprint("main", __name__)


@bp.route("/")
def index():
    return render_template("index.html")


@bp.route("/health")
def health():
    return jsonify({"status": "ok", "mode": current_app.config["LAB_MODE"]})


@bp.route("/internal/secret")
def internal_secret():
    remote = request.remote_addr or ""
    if remote not in ("127.0.0.1", "::1"):
        return jsonify({"error": "this endpoint is internal only"}), 403
    return jsonify(
        {
            "service": "billing-internal",
            "token": current_app.config["INTERNAL_TOKEN"],
            "note": "reachable only from localhost",
        }
    )


@bp.route("/lab-files")
def lab_files():
    directory = current_app.config["UPLOAD_DIR"]
    names = sorted(os.listdir(directory))
    return render_template("lab_files.html", names=names)
