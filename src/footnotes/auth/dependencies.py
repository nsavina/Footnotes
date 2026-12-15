from typing import Annotated

from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession

from footnotes.auth.domain import User
from footnotes.auth.repositories import UserRepository
from footnotes.auth.security import decode_access_token
from footnotes.auth.services import AuthService
from footnotes.db import get_session

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")


def get_auth_service(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> AuthService:
    return AuthService(UserRepository(session))


AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]


async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    auth: AuthServiceDep,
) -> User:
    unauthorized = HTTPException(
        status_code=401,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    user_id = decode_access_token(token)
    if not user_id:
        raise unauthorized

    user = await auth.get_user(user_id)
    if not user:
        raise unauthorized
    return user


CurrentUserDep = Annotated[User, Depends(get_current_user)]
