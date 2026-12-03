# F01 — SQL Injection in Login (Authentication Bypass)

**Affected route/function:** `POST /login`, `app.py` line 142

## Reproduction Steps
1. Navigate to `/login`.
2. Generate a password hash locally (not on the server): using `werkzeug.security.generate_password_hash("hack123")`.
3. In the "Username or email" field, submit:
x' UNION SELECT 1,'attacker','attacker@evil.com','<generated hash>','admin'-- -
4. In the password field, submit: `hack123`.
5. Submit the form.

See: `docs/evidence/before/F01-before-payload.png`, `F01-before-network-tab.png`, `F01-before-dashboard.png`.

## Expected vs Actual Behavior
- **Expected:** login only succeeds for an existing user with their correct password.
- **Actual:** an attacker authenticates as a role of their choosing (`admin`), using a username/email that does not exist in the `users` table at all.

## Impact
Complete authentication bypass and privilege escalation to any role, without needing any valid account. An attacker can impersonate an administrator with no prior access.

## STRIDE Mapping
Spoofing, Elevation of Privilege.

## Severity Rationale
**Critical.** No authentication is required, the attack is trivially repeatable, and it grants the highest privilege level in the system. (CWE-89: SQL Injection)

## Root Cause
Line 142 builds the SQL query with Python string formatting instead of parameterized placeholders:
```python
sql = "SELECT * FROM users WHERE username = '%s' OR email = '%s'" % (identity, identity)
```
Unlike the safe pattern already used elsewhere in the same file (e.g. line 103, which uses `?` placeholders), user input here becomes part of the query itself rather than being treated as data.

## Remediation
Replace with a parameterized query:
```python
user = db().execute(
    "SELECT * FROM users WHERE username = ? OR email = ?",
    (identity, identity)
).fetchone()
```

## Regression Test
See `tests/test_f01_sql_injection_login.py` — submits the UNION payload and asserts the login does not succeed and no session is created for a nonexistent user.