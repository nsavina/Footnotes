import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class Account(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    email: str
    bio: str | None
    avatar_key: str | None
    user_id: uuid.UUID | None
    created_at: datetime
    updated_at: datetime


class AccountCreate(BaseModel):
    name: str
    email: str
    bio: str | None = None
    user_id: uuid.UUID | None = None


class AccountUpdate(BaseModel):
    name: str | None = None
    email: str | None = None
    bio: str | None = None
