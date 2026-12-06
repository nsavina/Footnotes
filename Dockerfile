# syntax=docker/dockerfile:1
FROM python:3.12-slim AS base

WORKDIR /app

# Unbuffered logs; put the project's virtualenv first on PATH
ENV PYTHONUNBUFFERED=1 \
    UV_LINK_MODE=copy \
    PATH="/app/.venv/bin:$PATH"

COPY --from=ghcr.io/astral-sh/uv:0.13.4 /uv /usr/local/bin/uv

# Explicit mode: the files may be owner-only on the host, and runtime runs as non-root
COPY --chmod=644 pyproject.toml uv.lock README.md ./

# ------------------------------------------------------------------------------
# runtime: production image. Only production dependencies, no dev group.
# ------------------------------------------------------------------------------
FROM base AS runtime

RUN useradd --create-home --uid 1000 app

RUN --mount=type=cache,target=/root/.cache uv sync --locked --no-dev --no-install-project

COPY --chown=app:app src ./src
COPY --chown=app:app migrations ./migrations
COPY --chown=app:app alembic.ini ./

RUN --mount=type=cache,target=/root/.cache uv sync --locked --no-dev

USER app

# ------------------------------------------------------------------------------
# dev: local/test image. All dependency groups (pytest, ruff, mypy).
# ------------------------------------------------------------------------------
FROM base AS dev

RUN --mount=type=cache,target=/root/.cache uv sync --locked --no-install-project

COPY src ./src
COPY migrations ./migrations
COPY alembic.ini ./

RUN --mount=type=cache,target=/root/.cache uv sync --locked
