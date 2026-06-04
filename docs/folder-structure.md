# Folder structure

```
computer-sales-and-service-system/
├── README.md                       # project overview, install, usage, FAQ
├── CONTRIBUTING.md                 # dev setup, PR rules
├── CHANGELOG.md                    # Keep-a-Changelog format
├── CODE_OF_CONDUCT.md              # Contributor Covenant
├── SECURITY.md                     # disclosure policy
├── LICENSE                         # MIT
├── .env.example                    # template — copy to .env
├── .gitignore
├── pyproject.toml                  # build config + dependencies + ruff/black/pytest
│
├── .github/
│   ├── ISSUE_TEMPLATE/
│   │   ├── bug_report.md
│   │   ├── feature_request.md
│   │   └── config.yml
│   ├── PULL_REQUEST_TEMPLATE.md
│   └── workflows/
│       ├── ci.yml                  # pytest matrix (3.11, 3.12)
│       └── lint.yml                # ruff + black --check
│
├── docs/
│   ├── architecture.md             # layer diagram + migration map
│   ├── folder-structure.md         # this file
│   ├── development.md              # local dev loop
│   ├── deployment.md               # production + Docker
│   └── screenshots/                # PNGs referenced from README
│
├── src/
│   └── css_system/                 # the installable Python package
│       ├── __init__.py             # __version__
│       ├── config.py               # pydantic-settings, loaded from .env
│       ├── db.py                   # SQLAlchemy engine + session_scope()
│       ├── models.py               # ORM: Sale, ServiceRequest, Rating, Complaint
│       ├── schemas.py              # Pydantic DTOs (input validation)
│       ├── services.py             # the ONLY layer that touches the ORM
│       │
│       ├── web/
│       │   ├── __init__.py
│       │   ├── __main__.py         # `python -m css_system.web` launcher
│       │   ├── app.py              # Flask application factory
│       │   ├── forms.py            # WTForms classes
│       │   ├── routes/
│       │   │   ├── home.py
│       │   │   ├── sales.py
│       │   │   ├── service.py
│       │   │   ├── complaints.py
│       │   │   ├── ratings.py
│       │   │   └── admin.py
│       │   ├── templates/
│       │   │   ├── base.html
│       │   │   ├── home.html
│       │   │   ├── _partials/      # nav, footer, flashes
│       │   │   ├── _macros/        # reusable form-field macros
│       │   │   ├── sales/
│       │   │   ├── service/
│       │   │   ├── complaints/
│       │   │   ├── ratings/        # index.html + _list.html (HTMX partial)
│       │   │   ├── admin/
│       │   │   └── errors/         # 404.html, 500.html
│       │   └── static/
│       │       └── css/app.css     # small custom layer on top of Tailwind CDN
│       │
│       └── cli/
│           ├── __init__.py
│           ├── interactive.py      # modernized, looped, validated CLI
│           └── legacy.py           # faithful original behavior (safe SQL)
│
├── tests/
│   ├── conftest.py                 # in-memory SQLite per test
│   ├── test_services.py
│   └── test_web.py
│
├── legacy/                         # preserved reference; not used at runtime
│   ├── README.md                   # what's in here and why
│   └── original_main.py            # original CLI, reconstructed from .docx
│
├── tables/                         # original ad-hoc CREATE TABLE scripts
│   └── *.py
│
├── Dockerfile
├── docker-compose.yml
│
└── (untouched original artifacts)
    ├── 6025---computer sales and service system.docx
    ├── 6025---computer sales and service systa.pptx
    └── 6025---computer sales and service system.lnk
```

## Rules of thumb when adding files

- New ORM table → add to `models.py`, mirror DTO in `schemas.py`, add a
  function to `services.py`. **Don't** import models from web/CLI directly.
- New page → blueprint in `web/routes/`, template under
  `web/templates/<feature>/`, register in `web/app.py`.
- New CLI subcommand → add to `cli/interactive.py`; call services, not the ORM.
- Tests live in `tests/` mirroring the package layout.
