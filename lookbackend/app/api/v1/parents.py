from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_parent
from app.db.session import get_db
from app.models.parent import Parent
from app.schemas.parent import ParentRead, ParentUpdate

router = APIRouter(prefix="/parents", tags=["parents"])


@router.get("/me", response_model=ParentRead)
async def get_me(parent: Parent = Depends(get_current_parent)):
    return ParentRead(
        id=parent.id,
        email=parent.email,
        full_name=parent.full_name,
        is_active=parent.is_active,
        is_verified=parent.is_verified,
        role=parent.role.name,
        created_at=parent.created_at,
    )


@router.patch("/me", response_model=ParentRead)
async def update_me(
    payload: ParentUpdate,
    parent: Parent = Depends(get_current_parent),
    db: Session = Depends(get_db),
):
    if payload.full_name is not None:
        parent.full_name = payload.full_name
        db.commit()
        db.refresh(parent)

    return ParentRead(
        id=parent.id,
        email=parent.email,
        full_name=parent.full_name,
        is_active=parent.is_active,
        is_verified=parent.is_verified,
        role=parent.role.name,
        created_at=parent.created_at,
    )
