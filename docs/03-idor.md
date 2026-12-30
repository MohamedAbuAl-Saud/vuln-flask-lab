# 03 — IDOR on the invoice detail route

| | |
| --- | --- |
| Severity | Medium |
| CVSS 3.1 | 6.5 — `CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:U/C:H/I:N/A:N` |
| CWE | CWE-639 Authorization Bypass Through User-Controlled Key |
| Route | `GET /idor/invoice/<id>` |
| Code | `app/vulnerabilities/idor.py` |

## Description

The list page filters by the session user, so the UI looks correct. The detail route fetches the row by the number in the URL and returns it, with no ownership check:

```python
row = db.execute("SELECT * FROM invoices WHERE id = ?", (invoice_id,)).fetchone()
```

The only thing protecting another customer's invoice is that the attacker has to guess a number.

## Exploitation

Sign in as `mohamed` / `Password123`, open `/idor/`, note that only invoice `1001` is listed, then change the URL:

```
http://127.0.0.1:5000/idor/invoice/1003
```

```bash
curl -s -b cookies.txt http://127.0.0.1:5000/idor/invoice/1003
```

Sequential ids make enumeration trivial: `for i in $(seq 1000 1100); do curl -s -b cookies.txt .../idor/invoice/$i; done`.

## Evidence

![IDOR reading an admin invoice](screenshots/03-idor.png)

Invoice `1003` belongs to `owner_id 1` and shows `Lab Admin`, `15400.75` and the card last four digits to a user who owns none of it.

## Impact

- Disclosure of other customers' billing data: names, amounts, card fragments, internal notes.
- Combined with predictable ids, the whole table can be dumped in minutes.

## Fix

Scope the query by the session user instead of trusting the URL:

```python
row = db.execute(
    "SELECT * FROM invoices WHERE id = ? AND owner_id = ?",
    (invoice_id, session["user_id"]),
).fetchone()
if row is None:
    abort(404)
```

Returning 404 rather than 403 avoids confirming that the record exists. For object storage, use unguessable ids as defence in depth, never as the only control.

## References

- OWASP Top 10 2021 — A01 Broken Access Control
- OWASP IDOR Prevention Cheat Sheet
