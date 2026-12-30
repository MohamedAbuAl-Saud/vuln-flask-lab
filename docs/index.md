# Vulnerability reports

| # | Vulnerability | Severity | CVSS | Page |
| --- | --- | --- | --- | --- |
| 01 | SQL injection in the login form | Critical | 9.1 | `/sqli/` |
| 02 | Reflected and stored XSS in search and guestbook | Medium | 6.1 | `/xss/` |
| 03 | IDOR on the invoice detail route | Medium | 6.5 | `/idor/` |
| 04 | SSRF in the URL preview | High | 7.5 | `/ssrf/` |
| 05 | Command injection in the ping tool | Critical | 9.8 | `/cmdi/` |
| 06 | Path traversal in the file download | High | 7.5 | `/files/` |
| 07 | Insecure deserialization of the preferences cookie | Critical | 9.8 | `/prefs/` |
| 08 | Broken authentication: `alg: none` accepted | Critical | 9.8 | `/broken-auth/` |

Every report follows the same shape: where the flaw lives, what an attacker sends, what comes back, why it matters, and the code that fixes it. Every finding is also covered by a test in `tests/test_vulnerabilities.py`, so the lab fails loudly if a vulnerability is accidentally patched.
