import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.story import StoryWorld


class StoryGenerateRequest(BaseModel):
    homework_id: uuid.UUID


class MissionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    story_id: uuid.UUID
    sequence_index: int
    title: str
    mission_text: str
    hint_text: str | None
    mini_challenge: str | None
    reward_text: str | None
    xp_reward: int
    coin_reward: int


class StoryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    homework_id: uuid.UUID
    child_id: uuid.UUID
    world: StoryWorld
    title: str
    narrative: str
    companion_intro: str | None
    created_at: datetime
    missions: list[MissionRead]


class StoryListItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    homework_id: uuid.UUID
    child_id: uuid.UUID
    world: StoryWorld
    title: str
    created_at: datetime
