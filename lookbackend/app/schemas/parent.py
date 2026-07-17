import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ParentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    email: str
    full_name: str
    is_active: bool
    is_verified: bool
    role: str
    created_at: datetime


class ParentUpdate(BaseModel):
    full_name: str | None = None
