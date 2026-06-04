"""`python -m css_system.web` — convenience launcher for dev."""

from __future__ import annotations

from ..config import get_settings
from .app import create_app


def main() -> None:
    settings = get_settings()
    app = create_app()
    app.run(host="127.0.0.1", port=5000, debug=settings.flask_debug)


if __name__ == "__main__":
    main()
