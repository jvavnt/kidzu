import uuid
from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field


class ChildCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    date_of_birth: date
    avatar_url: str | None = None


class ChildUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    date_of_birth: date | None = None
    avatar_url: str | None = None


class ChildRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    parent_id: uuid.UUID
    name: str
    date_of_birth: date
    avatar_url: str | None
    created_at: datetime
    updated_at: datetime
