import pytest
from httpx2 import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from footnotes.app import app
from footnotes.db import engine, get_session
from footnotes.dependencies import get_storage


@pytest.fixture
async def test_db():
    async with engine.connect() as conn:
        trans = await conn.begin()
        session = AsyncSession(
            bind=conn,
            join_transaction_mode="create_savepoint",
            expire_on_commit=False,
        )
        yield session
        await session.close()
        await trans.rollback()
    await engine.dispose()


@pytest.fixture
async def client(test_db, storage):
    async def override_get_session():
        yield test_db

    app.dependency_overrides[get_session] = override_get_session
    app.dependency_overrides[get_storage] = lambda: storage

    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def sign_up(client):
    """Registers a user, logs in and returns (auth headers, own account id)."""

    async def _sign_up(email: str = "name@example.com", name: str = "Name"):
        await client.post(
            "/auth/register",
            json={"email": email, "password": "password", "name": name},
        )
        login = await client.post(
            "/auth/login", data={"username": email, "password": "password"}
        )
        headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
        account = await client.get("/accounts/me", headers=headers)
        return headers, account.json()["id"]

    return _sign_up
