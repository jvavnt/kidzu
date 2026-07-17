import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class AdminParentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    email: str
    full_name: str
    is_active: bool
    is_verified: bool
    role: str
    created_at: datetime
    children_count: int
    subscription_status: str


class AdminParentListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    items: list[AdminParentRead]


class AdminSetActiveRequest(BaseModel):
    is_active: bool


class AdminStatsResponse(BaseModel):
    total_parents: int
    verified_parents: int
    total_children: int
    active_subscriptions: int
