import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.story import MissionStatus


class MissionStartRequest(BaseModel):
    mission_id: uuid.UUID
    child_id: uuid.UUID


class MissionCompleteRequest(BaseModel):
    mission_progress_id: uuid.UUID
    child_id: uuid.UUID
    answer_text: str


class MissionProgressRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    mission_id: uuid.UUID
    child_id: uuid.UUID
    status: MissionStatus
    answer_text: str | None
    started_at: datetime
    completed_at: datetime | None


class MissionCompleteResponse(BaseModel):
    progress: MissionProgressRead
    xp_earned: int
    coins_earned: int
    new_achievements: list[str]
    next_mission_id: uuid.UUID | None


class GamificationProfileRead(BaseModel):
    child_id: uuid.UUID
    total_xp: int
    coins: int
    level: int
    xp_to_next_level: int
    current_world: str | None
    current_streak: int
    longest_streak: int
    achievements_count: int


class AchievementRead(BaseModel):
    badge_id: uuid.UUID
    code: str
    name: str
    description: str
    icon: str
    earned: bool
    earned_at: datetime | None
