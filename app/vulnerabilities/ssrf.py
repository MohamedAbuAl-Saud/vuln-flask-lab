import requests
from flask import Blueprint, render_template, request

bp = Blueprint("ssrf", __name__, url_prefix="/ssrf")

SAMPLE_URLS = [
    "http://127.0.0.1:5000/internal/secret",
    "http://localhost:5000/health",
    "https://example.com",
]


@bp.route("/")
def index():
    url = request.args.get("url", "")
    body = ""
    status = ""
    error = ""
    if url:
        try:
            response = requests.get(url, timeout=5)
            status = str(response.status_code)
            body = response.text[:4000]
        except requests.RequestException as failure:
            error = f"{type(failure).__name__}: {failure}"
    return render_template("ssrf.html", url=url, body=body, status=status, error=error, samples=SAMPLE_URLS)
