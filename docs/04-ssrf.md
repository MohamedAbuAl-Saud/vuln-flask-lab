# 04 — SSRF in the URL preview

| | |
| --- | --- |
| Severity | High |
| CVSS 3.1 | 7.5 — `CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:N/A:N` |
| CWE | CWE-918 Server-Side Request Forgery |
| Route | `GET /ssrf/?url=` |
| Code | `app/vulnerabilities/ssrf.py` |

## Description

The preview feature fetches any URL the user supplies:

```python
response = requests.get(url, timeout=5)
```

The request leaves from the server, so it reaches hosts the browser cannot: `127.0.0.1`, private ranges, and cloud metadata addresses. The lab ships an internal endpoint that is meant to answer only to localhost:

```python
@bp.route("/internal/secret")
def internal_secret():
    if request.remote_addr not in ("127.0.0.1", "::1"):
        return jsonify({"error": "this endpoint is internal only"}), 403
    return jsonify({"service": "billing-internal", "token": current_app.config["INTERNAL_TOKEN"]})
```

## Exploitation

```
http://127.0.0.1:5000/ssrf/?url=http://127.0.0.1:5000/internal/secret
```

```bash
curl -s "http://127.0.0.1:5000/ssrf/?url=http://127.0.0.1:5000/internal/secret"
```

The same shape reaches a cloud metadata service on a real deployment:

```
http://169.254.169.254/latest/meta-data/iam/security-credentials/
```

`localhost`, decimal IPs (`2130706433`), IPv6 forms and DNS names that resolve to private addresses are the usual bypasses for naive filters.

## Evidence

![SSRF reading the internal endpoint](screenshots/04-ssrf.png)

The page shows the internal JSON with `service: billing-internal` and the internal token, from a request the attacker could not make directly.

## Impact

- Reach internal services that trust the network: admin panels, caches, databases over HTTP.
- Steal cloud credentials from metadata endpoints.
- Port scan the internal network through response timing and error text.

## Fix

Do not accept arbitrary URLs. Resolve the host, reject anything that is not a public address, and pin the connection to the resolved IP:

```python
import ipaddress
import socket
from urllib.parse import urlparse

def is_public(host):
    infos = socket.getaddrinfo(host, None)
    for info in infos:
        address = ipaddress.ip_address(info[4][0])
        if address.is_private or address.is_loopback or address.is_link_local or address.is_reserved:
            return False
    return True

parsed = urlparse(url)
if parsed.scheme not in ("http", "https") or not is_public(parsed.hostname):
    abort(400)
```

Add an egress allowlist at the network layer, disable redirects (`allow_redirects=False`), and never forward credentials to a fetched URL.

## References

- OWASP SSRF Prevention Cheat Sheet
- CWE-918
