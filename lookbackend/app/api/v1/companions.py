import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_parent
from app.db.session import get_db
from app.models.parent import Parent
from app.schemas.companion import ChildCompanionRead, CompanionCatalogItem, CompanionSelectRequest
from app.services import companion_service

router = APIRouter(prefix="/companions", tags=["companions"])


@router.get("", response_model=list[CompanionCatalogItem])
async def list_companions(parent: Parent = Depends(get_current_parent)):
    return companion_service.list_companion_catalog()


@router.post("/select", response_model=ChildCompanionRead)
async def select_companion(
    payload: CompanionSelectRequest,
    parent: Parent = Depends(get_current_parent),
    db: Session = Depends(get_db),
):
    return companion_service.select_companion(
        db, parent, payload.child_id, payload.companion_type, payload.nickname
    )


@router.get("/current", response_model=ChildCompanionRead)
async def current_companion(
    child_id: uuid.UUID,
    parent: Parent = Depends(get_current_parent),
    db: Session = Depends(get_db),
):
    return companion_service.get_current_companion(db, parent, child_id)
