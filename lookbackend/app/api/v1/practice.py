import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_parent
from app.db.session import get_db
from app.models.parent import Parent
from app.schemas.practice import PracticeAttemptCreate, PracticeAttemptRead
from app.services import homework_service

router = APIRouter(prefix="/practice", tags=["practice"])


@router.post("/{question_id}/attempt", response_model=PracticeAttemptRead)
async def submit_attempt(
    question_id: uuid.UUID,
    child_id: uuid.UUID,
    payload: PracticeAttemptCreate,
    parent: Parent = Depends(get_current_parent),
    db: Session = Depends(get_db),
):
    return homework_service.submit_practice_attempt(
        db, parent, question_id, child_id, payload.answer_text
    )
