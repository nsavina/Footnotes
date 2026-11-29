import uuid

from footnotes.models import Account
from footnotes.repositories import AccountRepository
from footnotes.schemas import AccountCreate, AccountUpdate


class AccountNotFound(Exception):
    pass


class EmailAlreadyTaken(Exception):
    pass


class AccountService:
    def __init__(self, accounts: AccountRepository) -> None:
        self.accounts = accounts

    async def create(self, data: AccountCreate) -> Account:
        if await self.accounts.get_by_email(data.email) is not None:
            raise EmailAlreadyTaken(data.email)
        account = Account(**data.model_dump())
        return await self.accounts.create(account)

    async def get(self, account_id: uuid.UUID) -> Account:
        account = await self.accounts.get_by_id(account_id)
        if account is None:
            raise AccountNotFound(account_id)
        return account

    async def update(self, account_id: uuid.UUID, data: AccountUpdate) -> Account:
        account = await self.get(account_id)
        changes = data.model_dump(exclude_unset=True)
        new_email = changes.get("email")
        if new_email is not None and new_email != account.email:
            if await self.accounts.get_by_email(new_email) is not None:
                raise EmailAlreadyTaken(new_email)
        for field, value in changes.items():
            setattr(account, field, value)
        return await self.accounts.save(account)

    async def delete(self, account_id: uuid.UUID) -> None:
        account = await self.get(account_id)
        await self.accounts.delete(account)
