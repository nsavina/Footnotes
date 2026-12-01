import uuid

import pytest

from footnotes.models import Account
from footnotes.schemas import AccountCreate, AccountUpdate
from footnotes.services import AccountNotFound, AccountService, EmailAlreadyTaken

pytestmark = pytest.mark.anyio


class FakeAccountRepository:
    def __init__(self) -> None:
        self.items: dict[uuid.UUID, Account] = {}

    async def create(self, account: Account) -> Account:
        account.id = uuid.uuid4()
        self.items[account.id] = account
        return account

    async def get_by_email(self, email: str) -> Account | None:
        for account in self.items.values():
            if account.email == email:
                return account
        return None

    async def get_by_id(self, account_id: uuid.UUID) -> Account | None:
        return self.items.get(account_id)

    async def save(self, account: Account) -> Account:
        return account

    async def delete(self, account: Account) -> None:
        self.items.pop(account.id)


@pytest.fixture
def service() -> AccountService:
    return AccountService(FakeAccountRepository())


async def test_create_returns_account_with_id(service: AccountService) -> None:
    account = await service.create(AccountCreate(name="Name", email="name@example.com"))

    assert account.id is not None
    assert account.email == "name@example.com"


async def test_create_rejects_taken_email(service: AccountService) -> None:
    await service.create(AccountCreate(name="Name", email="name@example.com"))

    with pytest.raises(EmailAlreadyTaken):
        await service.create(AccountCreate(name="Name 2", email="name@example.com"))


async def test_get_unknown_id_raises_not_found(service):
    with pytest.raises(AccountNotFound):
        await service.get(uuid.uuid4())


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


async def test_delete_removes_account(service):
    account = await service.create(AccountCreate(name="Name", email="name@example.com"))
    await service.delete(account.id)

    with pytest.raises(AccountNotFound):
        await service.get(account.id)


async def test_update_allows_own_email(service):
    account = await service.create(AccountCreate(name="Name", email="name@example.com"))
    updated = await service.update(
        account.id, AccountUpdate(name="New Name", email="name@example.com")
    )

    assert updated.name == "New Name"
