import enum
import uuid

from sqlalchemy import Enum, ForeignKey, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.mixins import TimestampMixin


class CompanionType(str, enum.Enum):
    ROBOT = "robot"
    DRAGON = "dragon"
    ASTRONAUT = "astronaut"
    PIRATE = "pirate"
    SCIENTIST = "scientist"
    WIZARD = "wizard"
    TALKING_CAT = "talking_cat"
    TALKING_DOG = "talking_dog"


class ChildCompanion(Base, TimestampMixin):
    __tablename__ = "child_companions"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    child_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("children.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    companion_type: Mapped[CompanionType] = mapped_column(Enum(CompanionType, name="companion_type"), nullable=False)
    nickname: Mapped[str | None] = mapped_column(String(100), nullable=True)
