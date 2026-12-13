import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from footnotes.auth.domain import User, UserCreate
from footnotes.auth.models import User as UserModel


def map_model_to_entity(model: UserModel) -> User:
    return User.model_validate(model)


class UserRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, data: UserCreate) -> User:
        model = UserModel(
            email=data.email,
            password_hash=data.password_hash,
        )
        self.session.add(model)
        await self.session.flush()
        return map_model_to_entity(model)

    async def get_by_id(self, user_id: uuid.UUID) -> User | None:
        result = await self.session.get(UserModel, user_id)
        return None if result is None else map_model_to_entity(result)

    async def get_by_email(self, email: str) -> User | None:
        result = await self.session.execute(
            select(UserModel).where(UserModel.email == email).limit(1)
        )
        user = result.scalars().first()
        return None if user is None else map_model_to_entity(user)
