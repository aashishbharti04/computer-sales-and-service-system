# Security policy

## Supported versions

| Version | Supported |
| ------- | --------- |
| 1.x     | ✅        |
| < 1.0   | ❌ (legacy school-project code under `legacy/` is **not** maintained) |

## Reporting a vulnerability

**Please do not open a public GitHub issue for security problems.**

Instead, email **aashish@marketdoctorsonline.com** with:

- A short description of the vulnerability.
- Steps to reproduce (commands, payloads, requests).
- The version / commit hash you tested against.
- Any suggested mitigation, if you have one.

You should expect an acknowledgement within **5 business days**. We will work
with you on a disclosure timeline. If a fix takes longer than 90 days we will
coordinate a public advisory.

## Scope

In scope:
- The Python package under `src/css_system/` (web + CLI).
- Configuration, environment handling, and Docker images shipped from this repo.

Out of scope:
- The original Class XII script under `legacy/` — it intentionally ships with
  its historical SQL-injection and credential-in-source issues, **disabled by
  default and not reachable at runtime**. It exists for reference only.
- Third-party dependencies (please report upstream).
- DoS via excessive form submissions — rate-limiting is a deployment concern.

## Hardening notes

- Always set a strong, random `SECRET_KEY` in production.
- Change `ADMIN_USERNAME` / `ADMIN_PASSWORD` away from defaults before
  exposing `/admin/` publicly.
- Put the app behind HTTPS — Flask's dev server is not for production.
- See [`docs/deployment.md`](docs/deployment.md) for a hardened example.
