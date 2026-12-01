# Footnotes

Routes shared by friends: describe a walk or a trip in your own words, attach photos, and let an AI agent turn it into steps with real places that friends can find, comment on and improve.

> Early stage. Right now the project has account CRUD on FastAPI and PostgreSQL, covered by unit and integration tests.

## Stack

- Python 3.12, managed with [uv](https://docs.astral.sh/uv/)
- [FastAPI](https://fastapi.tiangolo.com/) served by uvicorn
- PostgreSQL 17 (in Docker), SQLAlchemy 2 (async, asyncpg), Alembic migrations
- pytest for tests

## Getting started

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) (it downloads Python 3.12 automatically) and Docker Desktop (for PostgreSQL).

```sh
make install   # create .venv and install dependencies
make db        # start PostgreSQL in Docker
make migrate   # apply database migrations
make dev       # start the API with auto-reload
```

Settings come from environment variables or a `.env` file (see `.env.example`). The defaults already match the database from `compose.yaml`, so `.env` is optional locally.

Then open http://localhost:8000/docs for the interactive API docs.

## Commands

| Command        | What it does                                  |
| -------------- | --------------------------------------------- |
| `make install` | Create `.venv` and install dependencies       |
| `make dev`     | Run the API on http://localhost:8000 with reload |
| `make test`    | Run all tests (needs `make db` and `make test-db`) |
| `make test-unit` | Run unit tests, no database needed          |
| `make test-integration` | Run integration tests (needs `make db` and `make test-db`) |
| `make test-db` | Create the test database if missing and apply migrations to it |
| `make db`      | Start PostgreSQL in Docker                    |
| `make db-down` | Stop Docker containers, keep the data         |
| `make migrate` | Apply database migrations                     |
| `make migration m="..."` | Create a migration from model changes |
| `make docker-build` | Build the Docker image `footnotes`       |
| `make docker-run`   | Run API + PostgreSQL in Docker on http://localhost:8000 |
| `make clean`   | Remove `.venv` and caches                     |
| `make help`    | List all commands                             |

## API

| Method | Path      | Description                          |
| ------ | --------- | ------------------------------------ |
| GET    | `/`       | Redirects to `/docs`                 |
| GET    | `/health` | Health check incl. database, 503 if the database is down |
| POST   | `/accounts` | Create an account, 409 if the email is taken |
| GET    | `/accounts/{id}` | Get an account, 404 if not found |
| PATCH  | `/accounts/{id}` | Update the sent fields, 404 / 409 |
| DELETE | `/accounts/{id}` | Delete an account, 204, 404 if not found |

## Project structure

```
src/footnotes/
  __init__.py      # marks the folder as a package (empty)
  app.py           # FastAPI app, /health, router wiring
  config.py        # settings from env / .env
  db.py            # SQLAlchemy engine, session per request, Base for models
  models.py        # SQLAlchemy models (database tables)
  schemas.py       # Pydantic schemas (request and response bodies)
  repositories.py  # database queries
  services.py      # business rules and domain errors
  dependencies.py  # FastAPI dependencies that build services
  routers.py       # HTTP endpoints, errors mapped to status codes
migrations/        # Alembic migrations
tests/
  conftest.py      # fixtures shared by all tests
  unit/            # service tests with a fake repository, no database
  integration/     # tests over HTTP against the test database
compose.yaml    # PostgreSQL (and the API) for local Docker
pyproject.toml  # project metadata, dependencies, tool config
uv.lock         # locked dependency versions
```

## Tests

Unit tests run without any infrastructure. Integration tests use a separate database, `footnotes_test`, on the same PostgreSQL server, and roll back after each test.

```sh
make db        # start PostgreSQL
make test-db   # create the test database and apply migrations (repeat after each new migration)
make test      # run everything
```

## Dependencies

```sh
uv add <package>          # runtime dependency
uv add --dev <package>    # dev-only dependency
```

Commit `uv.lock` together with `pyproject.toml`.
