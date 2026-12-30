from pathlib import Path

from flask import Flask, render_template

from app.config import build_config
from app.db import close_db, init_db
from app.vulnerabilities import register_blueprints

LABS = [
    {"slug": "sqli", "title": "SQL Injection", "endpoint": "sqli.login", "severity": "Critical"},
    {"slug": "xss", "title": "Cross-Site Scripting", "endpoint": "xss.index", "severity": "High"},
    {"slug": "idor", "title": "IDOR", "endpoint": "idor.invoice_list", "severity": "High"},
    {"slug": "ssrf", "title": "SSRF", "endpoint": "ssrf.index", "severity": "High"},
    {"slug": "cmdi", "title": "Command Injection", "endpoint": "cmdi.index", "severity": "Critical"},
    {"slug": "traversal", "title": "Path Traversal", "endpoint": "traversal.index", "severity": "High"},
    {"slug": "deserialization", "title": "Insecure Deserialization", "endpoint": "deserialization.index", "severity": "Critical"},
    {"slug": "broken-auth", "title": "Broken Authentication", "endpoint": "broken_auth.index", "severity": "Critical"},
]


def create_app(overrides=None):
    app = Flask(__name__)
    app.config.update(build_config(overrides))

    Path(app.config["DATABASE"]).parent.mkdir(parents=True, exist_ok=True)
    Path(app.config["UPLOAD_DIR"]).mkdir(parents=True, exist_ok=True)

    from app.main import bp as main_bp

    app.register_blueprint(main_bp)
    register_blueprints(app)
    app.teardown_appcontext(close_db)
    init_db(app)

    @app.context_processor
    def inject_labs():
        return {"labs": LABS}

    @app.errorhandler(404)
    def not_found(error):
        return render_template("error.html", code=404, message="Page not found"), 404

    return app
