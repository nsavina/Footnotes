import uuid
from datetime import UTC, datetime

import pytest

from footnotes.accounts.domain import Account, AccountCreate, AccountUpdate
from footnotes.accounts.services import (
    MAX_AVATAR_SIZE,
    AccountNotFound,
    AccountService,
    AvatarTooLarge,
    EmailAlreadyTaken,
    UnsupportedAvatarType,
)

pytestmark = pytest.mark.anyio


class FakeAccountRepository:
    def __init__(self) -> None:
        self.items: dict[uuid.UUID, Account] = {}

    async def create(self, data: AccountCreate) -> Account:
        now = datetime.now(UTC)
        account = Account(
            id=uuid.uuid4(),
            name=data.name,
            email=data.email,
            bio=data.bio,
            avatar_key=None,
            user_id=data.user_id,
            created_at=now,
            updated_at=now,
        )
        self.items[account.id] = account
        return account

    async def save(self, account: Account) -> Account:
        self.items[account.id] = account
        return account

    async def get_by_email(self, email: str) -> Account | None:
        for account in self.items.values():
            if account.email == email:
                return account
        return None

    async def get_by_id(self, account_id: uuid.UUID) -> Account | None:
        account = self.items.get(account_id)
        if account is None:
            return None
        return account.model_copy(deep=True)

    async def delete(self, account: Account) -> None:
        self.items.pop(account.id)


@pytest.fixture
def service(storage) -> AccountService:
    return AccountService(FakeAccountRepository(), storage)


async def test_create_returns_account_with_id(service: AccountService) -> None:
    data = AccountCreate(name="Name", email="name@example.com")

    account = await service.create(data)

    assert account.id is not None
    assert account.email == "name@example.com"


async def test_create_rejects_taken_email(service: AccountService) -> None:
    await service.create(AccountCreate(name="Name", email="name@example.com"))

    with pytest.raises(EmailAlreadyTaken):
        await service.create(AccountCreate(name="Name 2", email="name@example.com"))


async def test_get_unknown_id_raises_not_found(service):
    unknown_id = uuid.uuid4()

    with pytest.raises(AccountNotFound):
        await service.get(unknown_id)


async def test_update_changes_only_sent_fields(service):
    account = await service.create(AccountCreate(name="Name", email="name@example.com"))

    updated = await service.update(account.id, AccountUpdate(name="New Name"))

    assert updated.name == "New Name"
    assert updated.email == "name@example.com"


async def test_update_rejects_email_of_another_account(service):
    account1 = await service.create(
        AccountCreate(name="Name", email="name@example.com")
    )
    account2 = await service.create(
        AccountCreate(name="Name 2", email="name2@example.com")
    )

    with pytest.raises(EmailAlreadyTaken):
        await service.update(account1.id, AccountUpdate(email=account2.email))


async def test_update_allows_own_email(service):
    account = await service.create(AccountCreate(name="Name", email="name@example.com"))

    updated = await service.update(
        account.id, AccountUpdate(name="New Name", email="name@example.com")
    )

    assert updated.name == "New Name"


async def test_delete_removes_account(service):
    account = await service.create(AccountCreate(name="Name", email="name@example.com"))

    await service.delete(account.id)

    with pytest.raises(AccountNotFound):
        await service.get(account.id)


async def test_set_avatar_saves_file_and_key(service, storage):
    account = await service.create(AccountCreate(name="Name", email="name@example.com"))

    updated = await service.set_avatar(account.id, b"test", "image/jpeg")

    assert updated.avatar_key.startswith("avatars/")
    assert updated.avatar_key.endswith(".jpg")
    assert storage.files[updated.avatar_key] == b"test"


async def test_set_avatar_replaces_old_file(service, storage):
    account = await service.create(AccountCreate(name="Name", email="name@example.com"))
    first = await service.set_avatar(account.id, b"test", "image/jpeg")
    old_key = first.avatar_key

    second = await service.set_avatar(account.id, b"test2", "image/jpeg")

    assert second.avatar_key != old_key
    assert old_key not in storage.files
    assert storage.files[second.avatar_key] == b"test2"


async def test_set_avatar_rejects_unsupported_type(service, storage):
    account = await service.create(AccountCreate(name="Name", email="name@example.com"))

    with pytest.raises(UnsupportedAvatarType):
        await service.set_avatar(account.id, b"test", "image/gif")

    assert account.avatar_key is None


async def test_set_avatar_rejects_too_large(service, storage):
    account = await service.create(AccountCreate(name="Name", email="name@example.com"))
    too_large = b"x" * (MAX_AVATAR_SIZE + 1)

    with pytest.raises(AvatarTooLarge):
        await service.set_avatar(account.id, too_large, "image/jpeg")

    assert account.avatar_key is None


async def test_set_avatar_for_unknown_account_raises_not_found(service, storage):
    unknown_id = uuid.uuid4()

    with pytest.raises(AccountNotFound):
        await service.set_avatar(unknown_id, b"test", "image/jpeg")


async def test_delete_removes_avatar_file(service, storage):
    account = await service.create(AccountCreate(name="Name", email="name@example.com"))
    updated = await service.set_avatar(account.id, b"test", "image/jpeg")

    await service.delete(account.id)

    assert updated.avatar_key is not None
    assert storage.files.get(updated.avatar_key) is None
