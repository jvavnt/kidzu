import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.companion import CompanionType


class CompanionCatalogItem(BaseModel):
    companion_type: str
    name: str
    avatar: str
    personality: str
    greeting: str
    learning_style: str
    encouragement_style: str


class CompanionSelectRequest(BaseModel):
    child_id: uuid.UUID
    companion_type: CompanionType
    nickname: str | None = None


class ChildCompanionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    child_id: uuid.UUID
    companion_type: CompanionType
    nickname: str | None
    created_at: datetime
