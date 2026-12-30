# 06 — Path traversal in the file download

| | |
| --- | --- |
| Severity | High |
| CVSS 3.1 | 7.5 — `CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:N/A:N` |
| CWE | CWE-22 Improper Limitation of a Pathname to a Restricted Directory |
| Route | `GET /files/?name=` |
| Code | `app/vulnerabilities/traversal.py` |

## Description

The download route joins the user's filename to the upload directory and opens the result:

```python
resolved = os.path.join(current_app.config["UPLOAD_DIR"], name)
with open(resolved, "r", encoding="utf-8", errors="replace") as handle:
    content = handle.read()
```

`os.path.join` happily walks upwards when the name starts with `..`, and nothing normalises or confines the final path. The page also prints the resolved path, which makes the traversal visible while learning.

## Exploitation

```
http://127.0.0.1:5000/files/?name=../app/config.py
```

```bash
curl -s "http://127.0.0.1:5000/files/?name=../app/config.py"
```

Reads the application source, including `SECRET_KEY` and `AUTH_SECRET` defaults. Further up reaches anything the process can read:

```
../../../../etc/passwd
../instance/lab.db
```

On Windows the same idea uses `..\..\` and absolute paths such as `C:\Windows\win.ini`.

## Evidence

![Path traversal reading config.py](screenshots/06-path-traversal.png)

The response contains the source of `app/config.py` and the secrets block, from a route that is supposed to serve two text files.

## Impact

- Disclosure of source code, configuration and secrets, which usually escalates to account takeover.
- Reading the SQLite database hands over every user row and every invoice.
- With a write-side sibling route, the same flaw becomes code execution.

## Fix

Resolve the final path and require it to stay inside the base directory:

```python
from pathlib import Path

base = Path(current_app.config["UPLOAD_DIR"]).resolve()
target = (base / name).resolve()
if base not in target.parents and target != base:
    abort(404)
if not target.is_file():
    abort(404)
```

For new code, do not take a path from the user at all: store a random id, keep the mapping in the database, and look the file up by id.

## References

- OWASP Path Traversal
- CWE-22
