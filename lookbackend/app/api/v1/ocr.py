from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_parent
from app.db.session import get_db
from app.models.parent import Parent
from app.schemas.homework import OcrExtractRequest, OcrExtractResponse
from app.services import homework_service
from app.services.ocr import get_ocr_provider

router = APIRouter(prefix="/ocr", tags=["ocr"])


@router.post("/extract", response_model=OcrExtractResponse)
async def extract(
    payload: OcrExtractRequest,
    parent: Parent = Depends(get_current_parent),
    db: Session = Depends(get_db),
):
    homework = homework_service.get_owned_homework(db, parent, payload.homework_id)
    text = await homework_service.run_ocr(db, homework, get_ocr_provider())
    return OcrExtractResponse(homework_id=homework.id, extracted_text=text)
