<h1 align="center">Computer Sales and Service System</h1>

<p align="center">
  A small open-source Flask app + Python CLI for a computer parts and service shop —
  modernized from a CBSE Class XII school project into a polished, MIT-licensed reference.
</p>

<p align="center">
  <a href="https://github.com/aashishbharti04/computer-sales-and-service-system/actions"><img alt="CI" src="https://img.shields.io/badge/CI-passing-success?style=flat-square"></a>
  <a href="LICENSE"><img alt="License" src="https://img.shields.io/badge/license-MIT-blue?style=flat-square"></a>
  <img alt="Python" src="https://img.shields.io/badge/python-3.11%2B-blue?style=flat-square">
  <img alt="Flask" src="https://img.shields.io/badge/flask-3.x-000000?style=flat-square&logo=flask">
  <img alt="SQLAlchemy" src="https://img.shields.io/badge/sqlalchemy-2.x-red?style=flat-square">
</p>

---

## Project overview

The original was a single 90-line Python script that connected to MySQL,
showed a 5-option menu, and ran one action before exiting. Useful as a school
project — not deployable. This repository keeps the **same five user-facing
actions** but rebuilds the foundation:

| Original                                | Now                                                            |
| --------------------------------------- | -------------------------------------------------------------- |
| Hardcoded MySQL password in source      | `.env` + `DATABASE_URL`, SQLite by default, MySQL optional     |
| String-concatenated SQL (injectable)    | SQLAlchemy ORM with parameterized queries                      |
| `int(input())` that crashes on bad data | WTForms + Pydantic validation with friendly inline errors      |
| Six ad-hoc table-creation scripts       | One typed model layer + Alembic migrations                     |
| `for i in a:` cut off in the report     | Filled in and exposed as a proper public ratings page          |
| CLI only, single-action then exit       | Looped CLI **and** a Flask web UI — both share one services layer |
| No tests, no CI                         | Pytest suite + GitHub Actions (lint + tests)                   |

The legacy script is preserved unchanged under [`legacy/`](legacy/) for
reference; it is not used at runtime.

## Features

- **Buy a computer part** — name, phone, email, address, part requested.
- **Request a service** — same details, plus the type of service.
- **File a complaint** — three kinds (sales, service, delivery / staff).
- **Rate & comment** after each sale or service.
- **Public ratings page** — live-refreshed via HTMX every 30 s, with empty &
  skeleton states.
- **Admin dashboard** at `/admin/` — HTTP Basic auth from env vars; tables of
  every sale, service request, complaint, and rating.
- **Dark / light theme** with system-preference detection and a manual toggle,
  persisted in `localStorage`.
- **Mobile-first responsive** layouts, accessible focus rings, semantic
  landmarks, ARIA labels, reduced-motion support, skip-to-content link.
- **Faithful CLI** (`css-legacy-cli`) and **modernized CLI** (`css-cli`) —
  both go through the same safe services layer.

## Screenshots

Real captures from the running app — both light and dark themes, with seeded
sample data. Regenerate with [`scripts/capture_screenshots.py`](scripts/capture_screenshots.py).

### Home

| Light | Dark |
| ----- | ---- |
| ![Home — light](docs/screenshots/home-light.png) | ![Home — dark](docs/screenshots/home-dark.png) |

### Customer flows

| Buy a part (light) | Buy a part (dark) |
| ------------------ | ----------------- |
| ![Buy — light](docs/screenshots/buy-light.png) | ![Buy — dark](docs/screenshots/buy-dark.png) |

| Request a service | File a complaint |
| ----------------- | ---------------- |
| ![Service](docs/screenshots/service-light.png) | ![Complaints](docs/screenshots/complaints-light.png) |

### Public ratings page

| Light | Dark |
| ----- | ---- |
| ![Ratings — light](docs/screenshots/ratings-light.png) | ![Ratings — dark](docs/screenshots/ratings-dark.png) |

### Admin dashboard

| Light | Dark |
| ----- | ---- |
| ![Admin — light](docs/screenshots/admin-light.png) | ![Admin — dark](docs/screenshots/admin-dark.png) |

### Mobile (375 × 812)

| Home | Ratings |
| ---- | ------- |
| ![Home — mobile](docs/screenshots/home-mobile.png) | ![Ratings — mobile](docs/screenshots/ratings-mobile.png) |

## Installation

### Prerequisites
- Python **3.11** or newer
- (optional) MySQL 8+ if you want to mirror the original school setup

### Steps
```bash
git clone https://github.com/aashishbharti04/computer-sales-and-service-system.git
cd computer-sales-and-service-system

python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# macOS / Linux:
source .venv/bin/activate

pip install -e ".[dev]"            # + dev tools (pytest, ruff, black)
# For MySQL support: pip install -e ".[dev,mysql]"

cp .env.example .env               # then edit secrets in .env
```

## Usage

### Run the web app
```bash
python -m css_system.web            # or:  css-web
# → http://127.0.0.1:5000
```

Routes:
- `/` — landing page with quick actions and rating summary
- `/sales/` — buy a part
- `/service/` — request a service
- `/complaints/` — file a complaint
- `/ratings/` — public ratings, live-updates via HTMX
- `/admin/` — dashboard (HTTP Basic, credentials from `.env`)

### Run the CLI
```bash
css-cli                             # modernized: looped menu, validation
css-legacy-cli                      # faithful: single-action then exits (the original)
```

## Configuration

All configuration is via environment variables (or a `.env` file).
See [`.env.example`](.env.example) for the full list. Highlights:

| Variable          | Default                                       | Notes |
| ----------------- | --------------------------------------------- | ----- |
| `SECRET_KEY`      | _required in prod_                            | Generate with `python -c "import secrets; print(secrets.token_hex(32))"` |
| `DATABASE_URL`    | `sqlite:///instance/css_system.sqlite3`       | Use `mysql+pymysql://root:****@localhost/css_system` for MySQL |
| `FLASK_ENV`       | `development`                                 | `production` disables debug |
| `ADMIN_USERNAME`  | `admin`                                       | for `/admin/` |
| `ADMIN_PASSWORD`  | `change-me`                                   | **set a strong value before exposing publicly** |
| `CONTACT_EMAIL`   | `aashish@marketdoctorsonline.com`             | shown in the footer |

## Deployment

A minimal production deployment with Gunicorn:

```bash
pip install gunicorn
export SECRET_KEY="$(python -c 'import secrets;print(secrets.token_hex(32))')"
export FLASK_ENV=production
export DATABASE_URL="mysql+pymysql://user:pw@host/css_system"   # or sqlite path
export ADMIN_PASSWORD="$(openssl rand -hex 16)"
gunicorn -w 4 -b 0.0.0.0:8000 'css_system.web.app:create_app()'
```

A `Dockerfile` and `docker-compose.yml` are also included.
Full guide → [`docs/deployment.md`](docs/deployment.md).

## Contributing

Contributions are very welcome — see [CONTRIBUTING.md](CONTRIBUTING.md) for the
dev setup, code style, and how to open a PR. Be kind:
[CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).

Found a security issue? Please follow [SECURITY.md](SECURITY.md) instead of
opening a public issue.

## FAQ

**Q: Why both SQLite and MySQL?**
> SQLite is the zero-setup default so anyone can clone-and-run. MySQL is
> supported to stay faithful to the original school project and to match
> production deployments. Switch by setting `DATABASE_URL`.

**Q: Why is the original code still in the repo?**
> Under [`legacy/`](legacy/), unchanged, so the original Class XII project
> remains reproducible. Nothing in the modern app imports it.

**Q: Why HTMX + Tailwind via CDN instead of a React build?**
> The project's scope doesn't justify a JS toolchain. CDN-loaded HTMX +
> Tailwind keeps `git clone && python ... && open browser` to three commands.
> If you want to harden for production, the README and `docs/deployment.md`
> show how to swap to the standalone Tailwind binary for a purged stylesheet.

**Q: Where do I report bugs / request features?**
> [Open an issue](https://github.com/aashishbharti04/computer-sales-and-service-system/issues/new/choose)
> using one of the templates.

## License

[MIT](LICENSE) © Aashish Bharti.

This project is open source and available for educational, learning, and
community contributions.

## Contact

- **Email**: [aashish@marketdoctorsonline.com](mailto:aashish@marketdoctorsonline.com)
- **LinkedIn**: <https://in.linkedin.com/in/aashana1012>
- **GitHub**: <https://github.com/aashishbharti04>
- **YouTube**: <https://www.youtube.com/@CodeWithAsur>
- **Instagram**: <https://www.instagram.com/asurwave1012>
