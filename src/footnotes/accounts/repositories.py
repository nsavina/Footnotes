import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from footnotes.accounts.domain import Account, AccountCreate
from footnotes.accounts.models import Account as AccountModel


def map_model_to_entity(model: AccountModel) -> Account:
    return Account.model_validate(model)


class AccountRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, data: AccountCreate) -> Account:
        account = AccountModel(
            name=data.name, email=data.email, bio=data.bio, user_id=data.user_id
        )
        self.session.add(account)
        await self.session.flush()
        return map_model_to_entity(account)

    async def save(self, account: Account) -> Account:
        model = await self.session.get(AccountModel, account.id)
        if model is None:
            raise ValueError(f"Account with id {account.id} not found")
        model.name = account.name
        model.email = account.email
        model.bio = account.bio
        model.avatar_key = account.avatar_key
        await self.session.flush()
        await self.session.refresh(model)
        return map_model_to_entity(model)

    async def get_by_id(self, account_id: uuid.UUID) -> Account | None:
        result = await self.session.get(AccountModel, account_id)
        return None if result is None else map_model_to_entity(result)

    async def get_by_email(self, email: str) -> Account | None:
        result = await self.session.scalars(
            select(AccountModel).where(AccountModel.email == email)
        )
        account = result.first()
        return None if account is None else map_model_to_entity(account)

    async def get_by_user_id(self, user_id: uuid.UUID) -> Account | None:
        result = await self.session.scalars(
            select(AccountModel).where(AccountModel.user_id == user_id)
        )
        account = result.first()
        return None if account is None else map_model_to_entity(account)

    async def delete(self, account: Account) -> None:
        model = await self.session.get(AccountModel, account.id)
        if model is None:
            raise ValueError(f"Account with id {account.id} not found")
        await self.session.delete(model)
        await self.session.flush()
