from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from footnotes.db import get_session
from footnotes.repositories import AccountRepository
from footnotes.services import AccountService


def get_account_service(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> AccountService:
    return AccountService(AccountRepository(session))


AccountServiceDep = Annotated[AccountService, Depends(get_account_service)]
