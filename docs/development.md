# Development guide

## Prereqs

- Python 3.11+ (3.12 recommended)
- Git
- (optional) MySQL 8 if you want to test against the original database

## First-time setup

```bash
git clone https://github.com/aashishbharti04/computer-sales-and-service-system.git
cd computer-sales-and-service-system

python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
# macOS / Linux
source .venv/bin/activate

pip install -e ".[dev]"
cp .env.example .env
```

The default `DATABASE_URL` writes to `instance/css_system.sqlite3` — no
database server required. Tables are auto-created on first run when SQLite is
in use.

## Running it

```bash
# Web app
python -m css_system.web          # http://127.0.0.1:5000

# CLIs
css-cli                           # modernized
css-legacy-cli                    # faithful to the original
```

## Running tests

```bash
pytest -q
pytest --cov=src/css_system --cov-report=term-missing      # with coverage
```

Each test gets a fresh in-memory SQLite database via `tests/conftest.py`.

## Linting & formatting

```bash
ruff check . --fix
black .
mypy src                          # optional but recommended
```

## MySQL (matches the original school setup)

```bash
pip install -e ".[dev,mysql]"

# Start MySQL — for example:
docker run --rm -d --name css-mysql \
  -e MYSQL_ROOT_PASSWORD=manager \
  -e MYSQL_DATABASE=css_system \
  -p 3306:3306 mysql:8

# In .env:
DATABASE_URL=mysql+pymysql://root:manager@localhost:3306/css_system
```

## Debugging tips

- `FLASK_DEBUG=1` in `.env` gives the interactive debugger on errors.
- Bad form submissions re-render with inline error messages — check
  `forms.py` validators before touching templates.
- If you change models, drop the SQLite file and restart, or run
  `alembic upgrade head` once migrations are added.

## Where things live

See [`folder-structure.md`](folder-structure.md). The one-line summary:
**routes call services, services call the ORM — nothing else does.**
