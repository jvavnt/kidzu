import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.practice import DifficultyLevel


class PracticeQuestionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    homework_id: uuid.UUID
    difficulty: DifficultyLevel
    question_text: str
    hints: list[str]
    created_at: datetime


class PracticeAttemptCreate(BaseModel):
    answer_text: str


class PracticeAttemptRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    practice_question_id: uuid.UUID
    answer_text: str
    is_correct: bool | None
    feedback: str | None
    attempted_at: datetime
