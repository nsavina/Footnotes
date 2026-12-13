import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class User(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    email: str
    password_hash: str
    created_at: datetime
    updated_at: datetime


class UserCreate(BaseModel):
    email: str
    password_hash: str
