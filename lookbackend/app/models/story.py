import enum
import uuid
from datetime import datetime

from sqlalchemy import JSON, Enum, ForeignKey, Integer, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.mixins import TimestampMixin


class StoryWorld(str, enum.Enum):
    TREASURE_HUNT = "treasure_hunt"
    SPACE_MISSION = "space_mission"
    MAGIC_FOREST = "magic_forest"
    TIME_TRAVEL = "time_travel"
    WORLD_EXPLORER = "world_explorer"
    ROBOT_FACTORY = "robot_factory"
    MYSTERY_QUEST = "mystery_quest"


class MissionStatus(str, enum.Enum):
    LOCKED = "locked"
    ACTIVE = "active"
    COMPLETED = "completed"


class Story(Base, TimestampMixin):
    __tablename__ = "stories"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    homework_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("homework.id", ondelete="CASCADE"), nullable=False)
    child_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("children.id", ondelete="CASCADE"), nullable=False)
    world: Mapped[StoryWorld] = mapped_column(Enum(StoryWorld, name="story_world"), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    narrative: Mapped[str] = mapped_column(Text, nullable=False)
    companion_intro: Mapped[str | None] = mapped_column(Text, nullable=True)
    raw_ai_response: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    missions: Mapped[list["Mission"]] = relationship(back_populates="story", cascade="all, delete-orphan")


class Mission(Base, TimestampMixin):
    __tablename__ = "missions"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    story_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("stories.id", ondelete="CASCADE"), nullable=False)
    practice_question_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("practice_questions.id", ondelete="SET NULL"), nullable=True
    )
    sequence_index: Mapped[int] = mapped_column(Integer, nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    mission_text: Mapped[str] = mapped_column(Text, nullable=False)
    hint_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    mini_challenge: Mapped[str | None] = mapped_column(Text, nullable=True)
    reward_text: Mapped[str | None] = mapped_column(String(255), nullable=True)
    xp_reward: Mapped[int] = mapped_column(Integer, default=20, nullable=False)
    coin_reward: Mapped[int] = mapped_column(Integer, default=10, nullable=False)

    story: Mapped["Story"] = relationship(back_populates="missions")
    progress: Mapped[list["MissionProgress"]] = relationship(back_populates="mission", cascade="all, delete-orphan")


class MissionProgress(Base, TimestampMixin):
    __tablename__ = "mission_progress"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    mission_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("missions.id", ondelete="CASCADE"), nullable=False)
    child_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("children.id", ondelete="CASCADE"), nullable=False)
    status: Mapped[MissionStatus] = mapped_column(
        Enum(MissionStatus, name="mission_status"), default=MissionStatus.ACTIVE, nullable=False
    )
    answer_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    started_at: Mapped[datetime] = mapped_column(nullable=False)
    completed_at: Mapped[datetime | None] = mapped_column(nullable=True)

    mission: Mapped["Mission"] = relationship(back_populates="progress")
