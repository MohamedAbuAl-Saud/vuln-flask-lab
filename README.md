# vuln-flask-lab

A small Flask application that is vulnerable on purpose. Eight real flaws, one page each, and a written report for every one: what the flaw is, its CVSS score, how to exploit it step by step, the evidence it worked, and the code that fixes it.

> **Warning.** This application is intentionally insecure. Run it on your own machine or a lab network only. Never deploy it to a public server, never point a real user at it, and never reuse its secrets. It is a teaching tool.

![home](docs/screenshots/00-home.png)

## The labs

| # | Vulnerability | CVSS | Page | Report |
| --- | --- | --- | --- | --- |
| 01 | SQL injection in the login form | 9.1 Critical | `/sqli/` | [docs/01-sql-injection.md](docs/01-sql-injection.md) |
| 02 | Reflected and stored XSS | 6.1 Medium | `/xss/` | [docs/02-xss.md](docs/02-xss.md) |
| 03 | IDOR on the invoice route | 6.5 Medium | `/idor/` | [docs/03-idor.md](docs/03-idor.md) |
| 04 | SSRF in the URL preview | 7.5 High | `/ssrf/` | [docs/04-ssrf.md](docs/04-ssrf.md) |
| 05 | Command injection in the ping tool | 9.8 Critical | `/cmdi/` | [docs/05-command-injection.md](docs/05-command-injection.md) |
| 06 | Path traversal in the file download | 7.5 High | `/files/` | [docs/06-path-traversal.md](docs/06-path-traversal.md) |
| 07 | Insecure deserialization of a cookie | 9.8 Critical | `/prefs/` | [docs/07-insecure-deserialization.md](docs/07-insecure-deserialization.md) |
| 08 | Broken authentication, `alg: none` | 9.8 Critical | `/broken-auth/` | [docs/08-broken-authentication.md](docs/08-broken-authentication.md) |

Every finding is covered by a test in `tests/test_vulnerabilities.py`. The tests assert that each attack **works**, so the suite fails loudly if a lab is accidentally patched.

## Quick start

```bash
git clone https://github.com/MohamedAbuAlSaud/vuln-flask-lab.git
cd vuln-flask-lab
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python run.py
```

Open <http://127.0.0.1:5000>. The database and the sample files are created on first start.

With Docker:

```bash
docker compose up --build
```

Test accounts (seeded, not secrets):

| Username | Password | Role |
| --- | --- | --- |
| `mohamed` | `Password123` | user |
| `sara` | `Sara2026!` | user |
| `admin` | `Sup3rAdm1n!` | admin |

## The eight labs

### 01 SQL injection

![sql injection](docs/screenshots/01-sqli.png)

The login query is built by string concatenation. `' OR '1'='1' -- ` returns the admin row and signs you in without a password.

```bash
curl -s -X POST http://127.0.0.1:5000/sqli/ -d "username=' OR '1'='1' -- " -d "password=anything"
```

### 02 Cross-site scripting

![xss](docs/screenshots/02-xss.png)

The search box and the guestbook render input with `|safe`. A stored payload runs for every visitor: the red `XSS EXECUTED` heading at the top of the screenshot is injected JavaScript, not page markup.

### 03 IDOR

![idor](docs/screenshots/03-idor.png)

Sign in as `mohamed`, then open `/idor/invoice/1003`. The list shows only your invoice; the detail route never checks the owner, so another customer's invoice and card digits are one URL away.

### 04 SSRF

![ssrf](docs/screenshots/04-ssrf.png)

`/ssrf/?url=http://127.0.0.1:5000/internal/secret` makes the server fetch a localhost-only endpoint and hand back its internal token.

### 05 Command injection

![command injection](docs/screenshots/05-command-injection.png)

`/cmdi/?host=127.0.0.1;id` runs `id` after the ping because the host goes into a shell.

### 06 Path traversal

![path traversal](docs/screenshots/06-path-traversal.png)

`/files/?name=../app/config.py` reads the application source, secrets included.

### 07 Insecure deserialization

![deserialization](docs/screenshots/07-deserialization.png)

The preferences cookie is a pickled object. A crafted cookie runs a command while it loads and still renders as a normal preferences page.

### 08 Broken authentication

![broken authentication](docs/screenshots/08-broken-authentication.png)

The token verifier accepts `alg: none`, so a token with no signature and `role: admin` opens the admin panel with every account and password.

## How it fits together

```
run.py                  development entry point
app/__init__.py         application factory, blueprint registration, lab index
app/config.py           settings from the environment
app/db.py               SQLite schema, seed data, connection handling
app/auth.py             session helpers used by the IDOR lab
app/main.py             home page, health, internal endpoint, file listing
app/vulnerabilities/    one module per vulnerability, one blueprint each
app/templates/          Jinja templates, one per lab
app/static/style.css    the whole design
docs/                   eight reports plus an index
lab_files/              the two sample files the traversal lab starts from
tests/                  pytest suite that proves each flaw is exploitable
```

Each vulnerability lives in its own blueprint with its own route, template and report. Nothing is shared between labs on purpose: you can read one file and understand one flaw.

## Tests

```bash
pip install -r requirements-dev.txt
python -m pytest tests -q
```

```
15 passed
```

## Configuration

| Variable | Default | Meaning |
| --- | --- | --- |
| `SECRET_KEY` | `vuln-lab-secret-key-change-me` | Flask session key, weak on purpose |
| `DATABASE` | `instance/lab.db` | SQLite file |
| `UPLOAD_DIR` | `lab_files` | Folder the traversal lab reads from |
| `INTERNAL_TOKEN` | `internal-service-token-lab` | The token the SSRF lab leaks |
| `AUTH_SECRET` | `jwt-secret-lab` | HMAC key for the lab token |
| `HOST` / `PORT` | `127.0.0.1` / `5000` | Bind address |
| `FLASK_DEBUG` | `0` | Debug mode |

All of these are lab values. None of them should exist in production code.

## Learning path

1. Read the lab page, then try the documented payload yourself.
2. Read the report and match the payload to the vulnerable line.
3. Apply the fix from the report in your own copy and confirm the test for that lab now fails, which means the attack stopped working.
4. Re-read the fixed snippet and note what the fix removed: concatenation, `|safe`, `shell=True`, `pickle.loads`, a trusted URL, a trusted path, a trusted `alg`.

## Legal

This project exists for education and for practising web exploitation in a controlled environment. Use it on systems you own or have written permission to test. Running these attacks against systems you do not own is illegal in most countries. The author takes no responsibility for misuse.

## License

MIT. See [LICENSE](LICENSE).

## Author

Mohamed Abu Al-Saud Izzat
Telegram: @A_Y_TR

## Copyright

© 2026 Mohamed Abu Al-Saud Izzat. All rights reserved.
