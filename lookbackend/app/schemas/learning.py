import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class LearningProgressRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    subject: str
    topic: str
    mastery_score: float
    attempts_count: int
    correct_count: int
    last_practiced_at: datetime | None


class LearningReportResponse(BaseModel):
    child_id: uuid.UUID
    total_homework: int
    total_practice_attempts: int
    overall_accuracy: float
    progress: list[LearningProgressRead]
