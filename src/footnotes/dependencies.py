from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from footnotes.accounts.repositories import AccountRepository
from footnotes.accounts.services import AccountService
from footnotes.auth.repositories import UserRepository
from footnotes.auth.services import AuthService
from footnotes.config import get_settings
from footnotes.db import get_session
from footnotes.storage import ObjectStorage, S3ObjectStorage


def get_storage() -> ObjectStorage:
    settings = get_settings()
    return S3ObjectStorage(
        endpoint_url=settings.s3_endpoint_url,
        access_key=settings.s3_access_key,
        secret_key=settings.s3_secret_key,
        bucket=settings.s3_bucket,
        public_url=settings.s3_public_url,
    )


StorageDep = Annotated[ObjectStorage, Depends(get_storage)]


def get_account_service(
    session: Annotated[AsyncSession, Depends(get_session)],
    storage: StorageDep,
) -> AccountService:
    return AccountService(AccountRepository(session), storage)


def get_auth_service(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> AuthService:
    return AuthService(UserRepository(session))


AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]
AccountServiceDep = Annotated[AccountService, Depends(get_account_service)]
