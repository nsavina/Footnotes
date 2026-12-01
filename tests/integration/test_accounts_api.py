import uuid

import pytest

pytestmark = pytest.mark.anyio


@pytest.fixture
def create_account(client):
    async def _create(name: str = "Name", email: str = "name@example.com"):
        response = await client.post("/accounts", json={"name": name, "email": email})
        return response

    return _create


async def test_create_account_returns_201(create_account):
    response = await create_account()

    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "name@example.com"
    assert "id" in body


async def test_create_account_with_taken_email_returns_409(create_account):
    response = await create_account()
    response2 = await create_account("Name 2")

    assert response.status_code == 201
    assert response2.status_code == 409


async def test_get_account_returns_200(client, create_account):
    response = await create_account()
    assert response.status_code == 201

    account_id = response.json()["id"]
    response_get = await client.get(f"/accounts/{account_id}")

    assert response_get.status_code == 200
    body = response_get.json()
    assert body["email"] == "name@example.com"
    assert body["id"] == account_id


async def test_get_unknown_account_returns_404(client):
    response = await client.get(f"/accounts/{uuid.uuid4()}")

    assert response.status_code == 404


async def test_update_account_changes_only_sent_fields(client, create_account):
    response = await create_account()
    assert response.status_code == 201

    account_id = response.json()["id"]
    response_update = await client.patch(
        f"/accounts/{account_id}", json={"name": "New Name"}
    )

    assert response_update.status_code == 200
    body = response_update.json()
    assert body["name"] == "New Name"
    assert body["email"] == "name@example.com"
    assert body["id"] == account_id


async def test_delete_account_returns_204_then_404(client, create_account):
    response = await create_account()
    assert response.status_code == 201

    account_id = response.json()["id"]
    response_delete = await client.delete(f"/accounts/{account_id}")
    assert response_delete.status_code == 204

    response_get = await client.get(f"/accounts/{account_id}")
    assert response_get.status_code == 404


@pytest.mark.parametrize(
    "payload",
    [
        {"name": "", "email": "name@example.com"},
        {"name": "a" * 101, "email": "name@example.com"},
        {"name": "Name", "email": "not-an-email"},
        {"name": "Name"},
        {
            "name": "Name",
            "email": "name@example.com",
            "bio": "Sed ut perspiciatis unde omnis iste natus error sit voluptatem accusantium doloremque laudantium, totam rem aperiam, eaque ipsa quae ab illo inventore veritatis et quasi architecto beatae vitae dicta sunt explicabo. Nemo enim ipsam voluptatem quia voluptas sit aspernatur aut odit aut fugit, sed quia consequuntur magni dolores eos qui ratione voluptatem sequi nesciunt. Neque porro quisquam est, qui dolorem ipsum quia dolor sit amet, consectetur, adipisci velit, sed quia non numquam eius modi tempora incidunt ut labore et dolore magnam aliquam quaerat voluptatem. Ut enim ad minima veniam, quis nostrum exercitationem ullam corporis suscipit laboriosam, nisi ut aliquid ex ea commodi consequatur? Quis autem vel eum iure reprehenderit qui in ea voluptate velit esse quam nihil molestiae consequatur, vel illum qui dolorem eum fugiat quo voluptas nulla pariatur?",
        },
        {"name": "   ", "email": "name@example.com"},
    ],
)
async def test_create_account_with_invalid_data_returns_422(client, payload):
    response = await client.post("/accounts", json=payload)

    assert response.status_code == 422
