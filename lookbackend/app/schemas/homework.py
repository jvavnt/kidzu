import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.homework import HomeworkStatus


class HomeworkFileRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    original_filename: str
    mime_type: str
    size_bytes: int


class HomeworkAnalysisRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    subject: str
    topic: str
    chapter: str | None
    difficulty: str
    estimated_grade: str
    question_type: str
    learning_objectives: list[str]
    summary: str | None


class HomeworkRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    child_id: uuid.UUID
    status: HomeworkStatus
    error_message: str | None
    created_at: datetime
    files: list[HomeworkFileRead]
    analysis: HomeworkAnalysisRead | None


class HomeworkListItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    child_id: uuid.UUID
    status: HomeworkStatus
    created_at: datetime
    file_count: int
    subject: str | None = None


class OcrExtractRequest(BaseModel):
    homework_id: uuid.UUID


class OcrExtractResponse(BaseModel):
    homework_id: uuid.UUID
    extracted_text: str


class AnalyzeHomeworkRequest(BaseModel):
    homework_id: uuid.UUID


class GeneratePracticeRequest(BaseModel):
    homework_id: uuid.UUID
    difficulty: str = "medium"
    count: int = 3
