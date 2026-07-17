import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_parent
from app.db.session import get_db
from app.models.child import Child
from app.models.parent import Parent
from app.schemas.child import ChildCreate, ChildRead, ChildUpdate

router = APIRouter(prefix="/children", tags=["children"])


def _get_owned_child(db: Session, parent: Parent, child_id: uuid.UUID) -> Child:
    child = db.get(Child, child_id)
    if child is None or child.parent_id != parent.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Child not found")
    return child


@router.get("", response_model=list[ChildRead])
async def list_children(
    parent: Parent = Depends(get_current_parent),
    db: Session = Depends(get_db),
):
    children = db.scalars(
        select(Child).where(Child.parent_id == parent.id).order_by(Child.created_at)
    ).all()
    return children


@router.post("", response_model=ChildRead, status_code=status.HTTP_201_CREATED)
async def create_child(
    payload: ChildCreate,
    parent: Parent = Depends(get_current_parent),
    db: Session = Depends(get_db),
):
    child = Child(parent_id=parent.id, **payload.model_dump())
    db.add(child)
    db.commit()
    db.refresh(child)
    return child


@router.get("/{child_id}", response_model=ChildRead)
async def get_child(
    child_id: uuid.UUID,
    parent: Parent = Depends(get_current_parent),
    db: Session = Depends(get_db),
):
    return _get_owned_child(db, parent, child_id)


@router.patch("/{child_id}", response_model=ChildRead)
async def update_child(
    child_id: uuid.UUID,
    payload: ChildUpdate,
    parent: Parent = Depends(get_current_parent),
    db: Session = Depends(get_db),
):
    child = _get_owned_child(db, parent, child_id)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(child, field, value)
    db.commit()
    db.refresh(child)
    return child


@router.delete("/{child_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_child(
    child_id: uuid.UUID,
    parent: Parent = Depends(get_current_parent),
    db: Session = Depends(get_db),
):
    child = _get_owned_child(db, parent, child_id)
    db.delete(child)
    db.commit()
