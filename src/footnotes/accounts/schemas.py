import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class AccountCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr = Field(max_length=320)
    bio: str | None = Field(default=None, max_length=500)


class AccountUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    name: str | None = Field(default=None, min_length=1, max_length=100)
    email: EmailStr | None = Field(default=None, max_length=320)
    bio: str | None = Field(default=None, max_length=500)

    @field_validator("name", "email")
    @classmethod
    def must_not_be_null(cls, value: str | None) -> str:
        if value is None:
            raise ValueError("must not be null")
        return value

    @field_validator("bio")
    @classmethod
    def must_not_be_too_long(cls, value: str | None) -> str | None:
        if value is not None and len(value) > 500:
            raise ValueError("must not be too long")
        return value


class AccountRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    email: str
    bio: str | None
    avatar_url: str | None = None
    created_at: datetime
    updated_at: datetime
