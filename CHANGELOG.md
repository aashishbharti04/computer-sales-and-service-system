# Changelog

All notable changes to this project are documented in this file.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/);
this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] — 2026-06-04

First public release — modernized from the original Class XII school project.

### Added
- Installable Python package `css_system` under `src/`.
- Flask web app: home, sales, service, complaints, ratings, admin.
- Dark / light theme with system-preference detection and manual toggle.
- HTMX live-refresh on the public ratings page (empty / skeleton states).
- Modernized interactive CLI (`css-cli`) with looped menu and validation.
- Faithful legacy CLI (`css-legacy-cli`) — original behavior, safe SQL.
- SQLAlchemy ORM + Pydantic schemas — no more string-concat SQL.
- Pytest suite covering services, schemas, and web routes.
- GitHub Actions: lint (`ruff` + `black --check`) and tests on Python 3.11/3.12.
- README, CONTRIBUTING, CODE_OF_CONDUCT, SECURITY, plus `docs/` for architecture,
  folder structure, deployment, and development.
- Docker / docker-compose for local MySQL + app.
- MIT License.

### Changed
- Schema redesign — six ad-hoc tables collapsed to four: `sales`,
  `service_requests`, `ratings`, `complaints` (with a `kind` discriminator).
- Phone numbers are `VARCHAR(20)` (was `BIGINT`, which dropped leading zeros).
- Ratings are constrained to `1..10` with a DB-level `CHECK`.
- Tables now have `id` primary keys, `created_at` timestamps, and indexes.
- Typo `servive_prob` fixed → `complaints.kind = "service"`.

### Security
- Credentials moved out of source code into `.env` (`SECRET_KEY`,
  `DATABASE_URL`, `ADMIN_PASSWORD`).
- All SQL is parameterized via SQLAlchemy — SQL-injection vectors closed.
- CSRF tokens on every form (Flask-WTF).
- Server-side input validation on every user-facing form (WTForms +
  Pydantic).
- Admin authentication via `hmac.compare_digest` (timing-safe).

### Preserved (legacy)
- Original `computer sales and service system.py` reconstructed from the
  `.docx` report and kept under `legacy/original_main.py`, unchanged.
- Original six `tables/*.py` creation scripts kept under `tables/`.

[1.0.0]: https://github.com/aashishbharti04/computer-sales-and-service-system/releases/tag/v1.0.0
