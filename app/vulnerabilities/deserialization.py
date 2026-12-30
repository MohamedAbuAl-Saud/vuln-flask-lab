import base64
import pickle

from flask import Blueprint, make_response, render_template, request

bp = Blueprint("deserialization", __name__, url_prefix="/prefs")

COOKIE_NAME = "prefs"
DEFAULT_PREFS = {"theme": "dark", "language": "en"}


def decode_prefs(raw):
    if not raw:
        return dict(DEFAULT_PREFS)
    try:
        loaded = pickle.loads(base64.b64decode(raw))
    except Exception:
        return dict(DEFAULT_PREFS)
    if isinstance(loaded, dict):
        return loaded
    return dict(DEFAULT_PREFS)


@bp.route("/", methods=["GET", "POST"])
def index():
    raw_cookie = request.cookies.get(COOKIE_NAME, "")
    if request.method == "POST":
        prefs = {"theme": request.form.get("theme", "dark"), "language": request.form.get("language", "en")}
        encoded = base64.b64encode(pickle.dumps(prefs)).decode()
        response = make_response(
            render_template("deserialization.html", prefs=prefs, cookie=encoded, saved=True)
        )
        response.set_cookie(COOKIE_NAME, encoded)
        return response
    prefs = decode_prefs(raw_cookie)
    return render_template("deserialization.html", prefs=prefs, cookie=raw_cookie, saved=False)
