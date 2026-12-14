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
