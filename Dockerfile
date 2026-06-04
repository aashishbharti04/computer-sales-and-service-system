FROM python:3.12-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Non-root user
RUN useradd --create-home --shell /bin/bash app

WORKDIR /app

# Install deps first for better layer caching
COPY pyproject.toml README.md /app/
COPY src/ /app/src/

RUN pip install --upgrade pip && \
    pip install ".[mysql]" gunicorn

# Drop privileges
USER app

# Default to SQLite under /data (mount a volume here in production)
VOLUME ["/data"]
ENV DATABASE_URL=sqlite:////data/css_system.sqlite3 \
    FLASK_ENV=production \
    FLASK_DEBUG=0

EXPOSE 8000

CMD ["gunicorn", "-w", "4", "-k", "gthread", "-b", "0.0.0.0:8000", "css_system.web.app:create_app()"]
