import pytest

from footnotes.app import app
from footnotes.db import get_session

pytestmark = pytest.mark.anyio


async def test_root_redirects_to_docs(client):
    response = await client.get("/", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "/docs"


async def test_health_with_database(client):
    """Needs PostgreSQL running: make db"""
    response = await client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ok"}


async def test_health_reports_unavailable_database(client):
    class BrokenSession:
        async def execute(self, *args, **kwargs):
            raise OSError("connection refused")

    async def broken_session():
        yield BrokenSession()

    app.dependency_overrides[get_session] = broken_session

    response = await client.get("/health")
    assert response.status_code == 503
    assert response.json() == {"status": "error", "database": "unavailable"}


async def test_hello_default(client):
    response = await client.get("/hello")
    assert response.status_code == 200
    assert response.json() == {"message": "Hello, world!"}


async def test_hello_with_name(client):
    response = await client.get("/hello", params={"name": "Footnotes"})
    assert response.json() == {"message": "Hello, Footnotes!"}
