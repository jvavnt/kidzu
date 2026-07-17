from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_parent
from app.db.session import get_db
from app.models.parent import Parent
from app.schemas.homework import (
    AnalyzeHomeworkRequest,
    GeneratePracticeRequest,
    HomeworkAnalysisRead,
)
from app.schemas.practice import PracticeQuestionRead
from app.services import homework_service
from app.services.ai import get_ai_provider

router = APIRouter(prefix="/ai", tags=["ai"])


@router.post("/analyze-homework", response_model=HomeworkAnalysisRead)
async def analyze_homework(
    payload: AnalyzeHomeworkRequest,
    parent: Parent = Depends(get_current_parent),
    db: Session = Depends(get_db),
):
    homework = homework_service.get_owned_homework(db, parent, payload.homework_id)
    return await homework_service.analyze_homework(db, homework, get_ai_provider())


@router.post("/generate-practice", response_model=list[PracticeQuestionRead])
async def generate_practice(
    payload: GeneratePracticeRequest,
    parent: Parent = Depends(get_current_parent),
    db: Session = Depends(get_db),
):
    homework = homework_service.get_owned_homework(db, parent, payload.homework_id)
    return await homework_service.generate_practice(
        db, homework, get_ai_provider(), payload.difficulty, payload.count
    )
