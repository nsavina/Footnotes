import logging

from footnotes.auth.domain import User, UserCreate
from footnotes.auth.repositories import UserRepository
from footnotes.auth.security import hash_password

logger = logging.getLogger(__name__)


class EmailAlreadyRegistered(Exception):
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
