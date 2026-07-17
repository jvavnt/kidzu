import uuid

from fastapi import APIRouter, Depends, File, Form, UploadFile, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_parent
from app.db.session import get_db
from app.models.parent import Parent
from app.schemas.homework import HomeworkListItem, HomeworkRead
from app.services import homework_service

router = APIRouter(prefix="/homework", tags=["homework"])


@router.post("/upload", response_model=HomeworkRead, status_code=status.HTTP_201_CREATED)
async def upload_homework(
    child_id: uuid.UUID = Form(...),
    files: list[UploadFile] = File(...),
    parent: Parent = Depends(get_current_parent),
    db: Session = Depends(get_db),
):
    homework = await homework_service.create_homework(db, parent, child_id, files)
    return homework


@router.get("", response_model=list[HomeworkListItem])
async def list_homework(
    child_id: uuid.UUID | None = None,
    parent: Parent = Depends(get_current_parent),
    db: Session = Depends(get_db),
):
    items = homework_service.list_homework(db, parent, child_id)
    return [
        HomeworkListItem(
            id=h.id,
            child_id=h.child_id,
            status=h.status,
            created_at=h.created_at,
            file_count=len(h.files),
            subject=h.analysis.subject if h.analysis else None,
        )
        for h in items
    ]


@router.get("/{homework_id}", response_model=HomeworkRead)
async def get_homework(
    homework_id: uuid.UUID,
    parent: Parent = Depends(get_current_parent),
    db: Session = Depends(get_db),
):
    return homework_service.get_owned_homework(db, parent, homework_id)


@router.delete("/{homework_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_homework(
    homework_id: uuid.UUID,
    parent: Parent = Depends(get_current_parent),
    db: Session = Depends(get_db),
):
    homework_service.delete_homework(db, parent, homework_id)
