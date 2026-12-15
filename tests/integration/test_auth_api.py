import pytest

pytestmark = pytest.mark.anyio


@pytest.fixture
def register(client):
    async def _register(
        email: str = "test@example.com",
        password: str = "password",
        name: str = "Test User",
    ):
        return await client.post(
            "/auth/register",
            json={"email": email, "password": password, "name": name},
        )

    return _register


async def test_register_returns_201_without_password(register):
    response = await register()

    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "test@example.com"
    assert "id" in body
    assert "password" not in body
    assert "password_hash" not in body


async def test_register_with_taken_email_returns_409(register):
    first = await register()

    second = await register()

    assert first.status_code == 201
    assert second.status_code == 409


async def test_register_with_short_password_returns_422(register):
    response = await register(password="short")

    assert response.status_code == 422


async def test_login_returns_token(client, register):
    user = await register()

    response = await client.post(
        "/auth/login",
        data={"username": user.json()["email"], "password": "password"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["access_token"]
    assert body["token_type"] == "bearer"


async def test_login_with_wrong_password_returns_401(client, register):
    user = await register()
    body = user.json()

    response = await client.post(
        "/auth/login",
        data={"username": body["email"], "password": "wrong_password"},
    )

    assert response.status_code == 401


async def test_login_with_unknown_email_returns_401(client):
    response = await client.post(
        "/auth/login",
        data={"username": "unknown@example.com", "password": "password"},
    )

    assert response.status_code == 401
