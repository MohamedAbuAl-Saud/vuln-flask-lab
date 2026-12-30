import os

from flask import Blueprint, current_app, render_template, request

bp = Blueprint("traversal", __name__, url_prefix="/files")


@bp.route("/")
def index():
    name = request.args.get("name", "")
    resolved = ""
    content = ""
    if name:
        resolved = os.path.join(current_app.config["UPLOAD_DIR"], name)
        try:
            with open(resolved, "r", encoding="utf-8", errors="replace") as handle:
                content = handle.read()[:4000]
        except OSError as failure:
            content = f"cannot read {name}: {failure}"
    listing = sorted(os.listdir(current_app.config["UPLOAD_DIR"]))
    return render_template("traversal.html", name=name, resolved=resolved, content=content, listing=listing)
