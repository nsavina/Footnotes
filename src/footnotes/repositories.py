import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from footnotes.models import Account


class AccountRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, account: Account) -> Account:
        self.session.add(account)
        await self.session.flush()
        return account

    async def save(self, account: Account) -> Account:
        await self.session.flush()
        await self.session.refresh(account)
        return account

    async def get_by_id(self, account_id: uuid.UUID) -> Account | None:
        return await self.session.get(Account, account_id)

    async def get_by_email(self, email: str) -> Account | None:
        result = await self.session.scalars(
            select(Account).where(Account.email == email)
        )
        return result.first()

    async def delete(self, account: Account) -> None:
        await self.session.delete(account)
        await self.session.flush()
