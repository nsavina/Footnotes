import pytest

pytestmark = pytest.mark.anyio


async def test_health_with_database(client):
    response = await client.get("/health")
    assert response.status_code == 200
