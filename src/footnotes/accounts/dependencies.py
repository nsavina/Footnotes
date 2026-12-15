from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from footnotes.accounts.repositories import AccountRepository
from footnotes.accounts.services import AccountService
from footnotes.db import get_session
from footnotes.dependencies import StorageDep


def get_account_service(
    session: Annotated[AsyncSession, Depends(get_session)],
    storage: StorageDep,
) -> AccountService:
    return AccountService(AccountRepository(session), storage)


AccountServiceDep = Annotated[AccountService, Depends(get_account_service)]
