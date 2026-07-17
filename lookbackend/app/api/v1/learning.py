import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_parent
from app.db.session import get_db
from app.models.parent import Parent
from app.schemas.learning import LearningReportResponse
from app.services import homework_service

router = APIRouter(prefix="/learning", tags=["learning"])


@router.get("/report/{child_id}", response_model=LearningReportResponse)
async def get_learning_report(
    child_id: uuid.UUID,
    parent: Parent = Depends(get_current_parent),
    db: Session = Depends(get_db),
):
    return homework_service.build_learning_report(db, parent, child_id)
