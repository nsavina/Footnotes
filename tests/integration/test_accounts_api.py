import uuid

import pytest

from footnotes.accounts.services import MAX_AVATAR_SIZE

pytestmark = pytest.mark.anyio


async def test_get_my_account_returns_200(client, sign_up):
    headers, account_id = await sign_up()

    response = await client.get("/accounts/me", headers=headers)

    assert response.status_code == 200
    body = response.json()
    assert body["id"] == account_id
    assert body["email"] == "name@example.com"
    assert body["name"] == "Name"


async def test_get_account_returns_200(client, sign_up):
    headers, account_id = await sign_up()

    response = await client.get(f"/accounts/{account_id}", headers=headers)

    assert response.status_code == 200
    body = response.json()
    assert body["email"] == "name@example.com"
    assert body["id"] == account_id


async def test_get_account_without_token_returns_401(client, sign_up):
    _, account_id = await sign_up()

    response = await client.get(f"/accounts/{account_id}")

    assert response.status_code == 401


async def test_get_account_with_invalid_token_returns_401(client, sign_up):
    _, account_id = await sign_up()
    headers = {"Authorization": "Bearer not-a-token"}

    response = await client.get(f"/accounts/{account_id}", headers=headers)

    assert response.status_code == 401


async def test_get_account_of_another_user_returns_404(client, sign_up):
    _, account_id = await sign_up()
    other_headers, _ = await sign_up(email="other@example.com", name="Other")

    response = await client.get(f"/accounts/{account_id}", headers=other_headers)

    assert response.status_code == 404


async def test_get_unknown_account_returns_404(client, sign_up):
    headers, _ = await sign_up()
    unknown_id = uuid.uuid4()

    response = await client.get(f"/accounts/{unknown_id}", headers=headers)

    assert response.status_code == 404


async def test_update_account_changes_only_sent_fields(client, sign_up):
    headers, account_id = await sign_up()

    response = await client.patch(
        f"/accounts/{account_id}", json={"name": "New Name"}, headers=headers
    )

    assert response.status_code == 200
    body = response.json()
    assert body["name"] == "New Name"
    assert body["email"] == "name@example.com"
    assert body["id"] == account_id


async def test_update_account_of_another_user_returns_404(client, sign_up):
    _, account_id = await sign_up()
    other_headers, _ = await sign_up(email="other@example.com", name="Other")

    response = await client.patch(
        f"/accounts/{account_id}", json={"name": "Hacked"}, headers=other_headers
    )

    assert response.status_code == 404


@pytest.mark.parametrize(
    "payload",
    [
        {"name": ""},
        {"name": "a" * 101},
        {"name": "   "},
        {"name": None},
        {"email": "not-an-email"},
        {"bio": "a" * 501},
    ],
)
async def test_update_account_with_invalid_data_returns_422(client, sign_up, payload):
    headers, account_id = await sign_up()

    response = await client.patch(
        f"/accounts/{account_id}", json=payload, headers=headers
    )

    assert response.status_code == 422


async def test_delete_account_returns_204_then_404(client, sign_up):
    headers, account_id = await sign_up()

    response = await client.delete(f"/accounts/{account_id}", headers=headers)

    assert response.status_code == 204
    response_get = await client.get(f"/accounts/{account_id}", headers=headers)
    assert response_get.status_code == 404


async def test_upload_avatar_returns_url_and_stores_file(client, sign_up, storage):
    headers, account_id = await sign_up()

    response = await client.put(
        f"/accounts/{account_id}/avatar",
        files={"file": ("avatar.jpg", b"fake image bytes", "image/jpeg")},
        headers=headers,
    )

    assert response.status_code == 200
    body = response.json()
    assert body["avatar_url"].startswith("http://storage.test/avatars/")
    assert len(storage.files) == 1


async def test_upload_avatar_for_unknown_account_returns_404(client, sign_up):
    headers, _ = await sign_up()
    unknown_id = uuid.uuid4()

    response = await client.put(
        f"/accounts/{unknown_id}/avatar",
        files={"file": ("avatar.jpg", b"fake image bytes", "image/jpeg")},
        headers=headers,
    )

    assert response.status_code == 404


async def test_upload_avatar_with_unsupported_type_returns_415(client, sign_up):
    headers, account_id = await sign_up()

    response = await client.put(
        f"/accounts/{account_id}/avatar",
        files={"file": ("avatar.txt", b"fake image bytes", "text/plain")},
        headers=headers,
    )

    assert response.status_code == 415


async def test_upload_avatar_too_large_returns_413(client, sign_up):
    headers, account_id = await sign_up()
    too_large = b"x" * (MAX_AVATAR_SIZE + 1)

    response = await client.put(
        f"/accounts/{account_id}/avatar",
        files={"file": ("avatar.jpg", too_large, "image/jpeg")},
        headers=headers,
    )

    assert response.status_code == 413


async def test_get_account_returns_avatar_url_after_upload(client, sign_up):
    headers, account_id = await sign_up()
    await client.put(
        f"/accounts/{account_id}/avatar",
        files={"file": ("avatar.jpg", b"fake image bytes", "image/jpeg")},
        headers=headers,
    )

    response = await client.get(f"/accounts/{account_id}", headers=headers)

    assert response.status_code == 200
    body = response.json()
    assert body["avatar_url"].startswith("http://storage.test/avatars/")
