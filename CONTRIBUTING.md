# Contributing

Thanks for thinking about contributing! This project welcomes issues, fixes,
docs, and small features. Be kind — see [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).

## Quick start

```bash
git clone https://github.com/aashishbharti04/computer-sales-and-service-system.git
cd computer-sales-and-service-system
python -m venv .venv && source .venv/bin/activate   # or .\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
cp .env.example .env
python -m css_system.web
```

## Running the test suite

```bash
pytest -q
```

Each test gets a fresh in-memory SQLite database — no external services needed.

## Code style

- Format: `black .`
- Lint: `ruff check . --fix`
- Type-check (optional): `mypy src`

CI runs all three. Please run them locally before opening a PR.

## Regenerating screenshots

The README's screenshots are captured automatically with Playwright. To refresh
them after a UI change:

```bash
pip install playwright && python -m playwright install chromium

# In one terminal:
python -m css_system.web

# In another:
python scripts/capture_screenshots.py
```

PNGs land in `docs/screenshots/`. The script reads `ADMIN_USERNAME` /
`ADMIN_PASSWORD` from the environment so it stays in sync with the running app.

## Project layout

See [`docs/folder-structure.md`](docs/folder-structure.md) — short version:

```
src/css_system/      ← installable Python package
  config.py          ← env-driven settings
  db.py              ← SQLAlchemy engine / session factory
  models.py          ← ORM models
  schemas.py         ← Pydantic DTOs for input validation
  services.py        ← only place that touches the ORM
  web/               ← Flask app, blueprints, templates, static
  cli/               ← interactive + legacy CLIs (both use services.py)
legacy/              ← original Class XII project, kept unchanged
tests/               ← pytest, hits SQLite in-memory
docs/                ← architecture, deployment, folder-structure, development
```

## Opening a pull request

1. **One PR per change**. Don't bundle a refactor with a bugfix.
2. **Write a test** when fixing a bug or adding behavior.
3. **Keep diffs small**. If a change feels too big, split it.
4. **Update the docs** if you change behavior, env vars, or routes.
5. **Mention the issue** in the PR description (e.g. `Closes #12`).

The PR template will prompt you for these. CI must be green before review.

## Reporting bugs

Use the [bug report template](.github/ISSUE_TEMPLATE/bug_report.md).
Please include: Python version, OS, exact command you ran, full traceback,
and what you expected.

## Suggesting features

Use the [feature request template](.github/ISSUE_TEMPLATE/feature_request.md).
Start with the problem you're trying to solve before proposing a solution.

## Security issues

Do **not** open a public issue. See [SECURITY.md](SECURITY.md).

## Licensing of contributions

By contributing you agree that your contributions are licensed under the
project's [MIT License](LICENSE).
