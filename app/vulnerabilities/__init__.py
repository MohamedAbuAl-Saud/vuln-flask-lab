from app.vulnerabilities import broken_auth, cmdi, deserialization, idor, sqli, ssrf, traversal, xss

BLUEPRINTS = (
    sqli.bp,
    xss.bp,
    idor.bp,
    ssrf.bp,
    cmdi.bp,
    traversal.bp,
    deserialization.bp,
    broken_auth.bp,
)


def register_blueprints(app):
    for blueprint in BLUEPRINTS:
        app.register_blueprint(blueprint)
