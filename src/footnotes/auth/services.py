import logging
import uuid

from footnotes.auth.domain import User, UserCreate
from footnotes.auth.repositories import UserRepository
from footnotes.auth.security import create_access_token, hash_password, verify_password

logger = logging.getLogger(__name__)


class EmailAlreadyRegistered(Exception):
    pass


class InvalidCredentials(Exception):
    pass


class AuthService:
    def __init__(self, users: UserRepository) -> None:
        self.users = users

    async def register(self, email: str, password: str) -> User:
        if await self.users.get_by_email(email):
            raise EmailAlreadyRegistered

        password_hash = hash_password(password)
        user = await self.users.create(
            UserCreate(email=email, password_hash=password_hash)
        )
        logger.info("user registered", extra={"user_id": user.id})
        return user

    async def login(self, email: str, password: str) -> str:
        user = await self.users.get_by_email(email)
        if not user or not verify_password(password, user.password_hash):
            raise InvalidCredentials
        logger.info("user logged in", extra={"user_id": user.id})
        return create_access_token(user.id)

    async def get_user(self, user_id: uuid.UUID) -> User | None:
        return await self.users.get_by_id(user_id)
