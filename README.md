# Footnotes

Routes shared by friends: describe a walk or a trip in your own words, attach photos, and let an AI agent turn it into steps with real places that friends can find, comment on and improve.

> Early stage. Right now the project has account CRUD with avatar upload on FastAPI, PostgreSQL and S3-compatible storage, covered by unit and integration tests.

## Stack

- Python 3.12, managed with [uv](https://docs.astral.sh/uv/)
- [FastAPI](https://fastapi.tiangolo.com/) served by uvicorn
- PostgreSQL 17 (in Docker), SQLAlchemy 2 (async, asyncpg), Alembic migrations
- S3-compatible object storage: [RustFS](https://rustfs.com/) in Docker locally, accessed with aioboto3
- pytest for tests

## Getting started

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) (it downloads Python 3.12 automatically) and Docker Desktop (for PostgreSQL and the object storage).

```sh
make install   # create .venv and install dependencies
make db        # start PostgreSQL and the object storage in Docker
make migrate   # apply database migrations
make storage   # create the storage bucket and make it publicly readable
make dev       # start the API with auto-reload
```

Settings come from environment variables or a `.env` file (see `.env.example`). The defaults already match the database and the storage from `compose.yaml`, so `.env` is optional locally.

Then open http://localhost:8000/docs for the interactive API docs. The storage console is at http://localhost:9001 (keys are in `compose.yaml`).

## Commands

| Command        | What it does                                  |
| -------------- | --------------------------------------------- |
| `make install` | Create `.venv` and install dependencies       |
| `make dev`     | Run the API on http://localhost:8000 with reload |
| `make test`    | Run all tests (needs `make db` and `make test-db`) |
| `make test-unit` | Run unit tests, no database needed          |
| `make test-integration` | Run integration tests (needs `make db` and `make test-db`) |
| `make test-db` | Create the test database if missing and apply migrations to it |
| `make db`      | Start PostgreSQL and the object storage in Docker |
| `make storage` | Create the storage bucket if missing and make it publicly readable |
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
| POST   | `/auth/register` | Create a user and their account, 409 if the email is taken |
| POST   | `/auth/login` | OAuth2 password form (`username` is the email); returns a bearer token, 401 on wrong credentials |
| GET    | `/auth/me` | The signed-in user |
| GET    | `/accounts/me` | The signed-in user's account |
| GET    | `/accounts/{id}` | Get an account, 404 if not found |
| PATCH  | `/accounts/{id}` | Update the sent fields, 404 / 409 |
| DELETE | `/accounts/{id}` | Delete an account and its avatar file, 204, 404 if not found |
| PUT    | `/accounts/{id}/avatar` | Upload or replace the avatar (multipart `file`; JPEG, PNG or WebP up to 5 MB), 404 / 413 / 415 |

`/auth/me` and every `/accounts` route need `Authorization: Bearer <token>`: 401 without a valid token, 404 for an account that belongs to another user.

Account responses include `avatar_url`: a public link built from the storage address and the stored key, or `null` when there is no avatar.

## Project structure

```
src/footnotes/
  __init__.py      # marks the folder as a package (empty)
  app.py           # FastAPI app, /health, router wiring
  config.py        # settings from env / .env
  db.py            # SQLAlchemy engine, session per request, Base for models
  storage.py       # ObjectStorage interface and its S3 implementation
  dependencies.py  # FastAPI dependencies shared by modules (the storage)
  accounts/
    domain.py        # domain objects passed between the layers
    models.py        # SQLAlchemy models (database tables)
    schemas.py       # Pydantic schemas (request and response bodies)
    repositories.py  # database queries
    services.py      # business rules and domain errors
    routers.py       # HTTP endpoints, errors mapped to status codes
    dependencies.py  # builds the account service
  auth/
    security.py      # password hashing and JWT helpers
    domain.py, models.py, schemas.py, repositories.py, services.py, routers.py
    dependencies.py  # builds the auth service; current-user dependency
migrations/        # Alembic migrations
scripts/
  init_storage.py  # creates the bucket and applies the public-read policy
tests/
  conftest.py      # fixtures shared by all tests, incl. the fake storage
  unit/            # service tests with a fake repository and storage, no infrastructure
  integration/     # tests over HTTP against the test database, storage is faked
compose.yaml    # PostgreSQL, object storage (and the API) for local Docker
pyproject.toml  # project metadata, dependencies, tool config
uv.lock         # locked dependency versions
```

## Tests

Unit tests run without any infrastructure. Integration tests use a separate database, `footnotes_test`, on the same PostgreSQL server, and roll back after each test. The object storage is replaced with an in-memory fake in both, so tests do not need RustFS running.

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
