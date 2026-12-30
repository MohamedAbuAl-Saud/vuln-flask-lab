import subprocess

from flask import Blueprint, render_template, request

bp = Blueprint("cmdi", __name__, url_prefix="/cmdi")


@bp.route("/")
def index():
    host = request.args.get("host", "")
    command = ""
    output = ""
    if host:
        command = f"ping -c 1 -W 1 {host}"
        try:
            output = subprocess.check_output(
                command, shell=True, stderr=subprocess.STDOUT, timeout=10
            ).decode(errors="replace")
        except subprocess.CalledProcessError as failure:
            output = failure.output.decode(errors="replace")
        except subprocess.TimeoutExpired:
            output = "command timed out after 10 seconds"
    return render_template("cmdi.html", host=host, command=command, output=output)
