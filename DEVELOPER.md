# DEVELOPER — how this lab is built

This project is built to be learned from: every page carries a real, working flaw, and every flaw has a report in `docs/` explaining it and how to fix it. This file explains what each file does and how to add a lab.

## Read this first

This application is **intentionally** weak. Do not run it on a public server and do not put real data in it. Run it on your machine or on a lab network.

## Files one by one

**`run.py`**
Starts the app on `HOST` and `PORT` from the environment (default `127.0.0.1:5000`). It disables the reloader so a demo run does not spawn two servers.

**`app/__init__.py`**
`create_app()` builds the application: loads settings, creates the database and file folders if they are missing, registers every blueprint, seeds the database, and exposes the `LABS` list so the home page can render one card per lab. The 404 handler lives here too.

**`app/config.py`**
All settings in one place, every one read from the environment with a weak default on purpose (such as `SECRET_KEY`). If you run the lab somewhere else, override the values from outside the file, not inside it.

**`app/db.py`**
The tables (`users`, `invoices`, `comments`), the seed data (lab accounts, invoices, guestbook entries), and `get_db`, `close_db`, `init_db`. Any lab that needs data reads it from here.

**`app/auth.py`**
Session helpers: `current_user`, `login_required`, `login_user`, `logout_user`. The IDOR lab uses `login_required` so the point is visible: you are signed in and still read someone else's data.

**`app/main.py`**
Home page, `/health`, `/lab-files`, and `/internal/secret` — the internal endpoint that answers only to localhost, which is the target of the SSRF lab.

**`app/vulnerabilities/`** — one file per flaw:

- **`sqli.py`**: builds the login query with an f-string. The flaw is one line: `f"SELECT ... WHERE username = '{username}' ..."`.
- **`xss.py`**: takes `q` from the URL and comments from the table and hands them to the template, which renders them with `|safe`.
- **`idor.py`**: the list page filters by `owner_id`, but the detail page fetches by id with no ownership check.
- **`ssrf.py`**: fetches any URL with `requests.get`, with no filtering.
- **`cmdi.py`**: builds a `ping` command with an f-string and runs it with `shell=True`.
- **`traversal.py`**: `os.path.join(UPLOAD_DIR, name)` followed by `open`, with no check that the path stayed inside the folder.
- **`deserialization.py`**: the `prefs` cookie is a pickled object in base64, loaded with `pickle.loads` on every request.
- **`broken_auth.py`**: a JWT-shaped token whose verifier trusts the `alg` named inside the token, so `none` passes without a signature.

**`app/vulnerabilities/__init__.py`**
Collects the blueprints in `BLUEPRINTS` and registers them on the app. Adding a lab means adding it here.

**`app/templates/`**
One base template (`base.html`) with the bar, the warning banner and the footer, plus one template per lab. Each template shows the payload to try, the query or command that ran, and the result, so a learner sees what happened instead of imagining it.

**`app/static/style.css`**
The whole design: dark theme, cards, tables, code blocks. There is no JavaScript anywhere in the project; the pages are plain HTML.

**`docs/`**
One report per flaw: description, CVSS (vector and score), exploitation steps with commands, evidence (screenshot), impact, and the fix in code. `docs/index.md` is the table of all eight.

**`docs/screenshots/`**
Captured from the running app: each flaw was exploited and the result photographed. Not mockups.

**`lab_files/`**
The two sample files the path traversal lab starts from. `../app/config.py` walks out of this folder into the application source.

**`tests/`**
`conftest.py` builds the app on a temporary database and starts a real server on a free port, so the SSRF and command injection labs run for real rather than against a mock. `test_vulnerabilities.py` asserts that every flaw **works**, which means the suite fails loudly if a lab is accidentally patched.

## Adding a lab

1. Create a file in `app/vulnerabilities/` with a `bp = Blueprint(...)` and the vulnerable route.
2. Add a template in `app/templates/` that extends `base.html`.
3. Register the blueprint in `app/vulnerabilities/__init__.py`.
4. Add it to the `LABS` list in `app/__init__.py` so it appears on the home page.
5. Write a report in `docs/` in the same shape: description, CVSS, exploitation, evidence, fix.
6. Add a test in `tests/test_vulnerabilities.py` that proves the flaw is exploitable.

## Taking a new screenshot

Start the app, then:

1. Open the page and perform the exploit (the form or URL in the report).
2. Capture the full page.
3. Save it into `docs/screenshots/` with the name the report already points at.

## Design notes

- Every flaw is isolated in its own file: no shared helper between two flaws, so one file explains one flaw.
- There are no comments in the code; the explanation lives here and in the reports.
- All data is fake: accounts, invoices, card digits.
- The tests fail on purpose when a flaw is fixed. That is intended: the lab has to stay exploitable.
