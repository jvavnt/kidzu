import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import require_role
from app.db.session import get_db
from app.models.child import Child
from app.models.parent import Parent
from app.models.subscription import Subscription, SubscriptionStatus
from app.schemas.admin import (
    AdminParentListResponse,
    AdminParentRead,
    AdminSetActiveRequest,
    AdminStatsResponse,
)

router = APIRouter(
    prefix="/admin", tags=["admin"], dependencies=[Depends(require_role("admin"))]
)


def _to_admin_parent_read(db: Session, parent: Parent) -> AdminParentRead:
    children_count = db.scalar(
        select(func.count()).select_from(Child).where(Child.parent_id == parent.id)
    )
    subscription = db.scalar(
        select(Subscription)
        .where(Subscription.parent_id == parent.id)
        .order_by(Subscription.created_at.desc())
    )
    return AdminParentRead(
        id=parent.id,
        email=parent.email,
        full_name=parent.full_name,
        is_active=parent.is_active,
        is_verified=parent.is_verified,
        role=parent.role.name,
        created_at=parent.created_at,
        children_count=children_count or 0,
        subscription_status=(subscription.status.value if subscription else SubscriptionStatus.FREE.value),
    )


@router.get("/parents", response_model=AdminParentListResponse)
async def list_parents(
    db: Session = Depends(get_db),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
):
    total = db.scalar(select(func.count()).select_from(Parent)) or 0
    parents = db.scalars(
        select(Parent)
        .order_by(Parent.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).all()
    return AdminParentListResponse(
        total=total,
        page=page,
        page_size=page_size,
        items=[_to_admin_parent_read(db, parent) for parent in parents],
    )


@router.get("/parents/{parent_id}", response_model=AdminParentRead)
async def get_parent(parent_id: uuid.UUID, db: Session = Depends(get_db)):
    parent = db.get(Parent, parent_id)
    if parent is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Parent not found")
    return _to_admin_parent_read(db, parent)


@router.patch("/parents/{parent_id}/active", response_model=AdminParentRead)
async def set_parent_active(
    parent_id: uuid.UUID,
    payload: AdminSetActiveRequest,
    db: Session = Depends(get_db),
):
    parent = db.get(Parent, parent_id)
    if parent is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Parent not found")
    parent.is_active = payload.is_active
    db.commit()
    db.refresh(parent)
    return _to_admin_parent_read(db, parent)


@router.get("/stats", response_model=AdminStatsResponse)
async def get_stats(db: Session = Depends(get_db)):
    total_parents = db.scalar(select(func.count()).select_from(Parent)) or 0
    verified_parents = db.scalar(
        select(func.count()).select_from(Parent).where(Parent.is_verified.is_(True))
    ) or 0
    total_children = db.scalar(select(func.count()).select_from(Child)) or 0
    active_subscriptions = db.scalar(
        select(func.count())
        .select_from(Subscription)
        .where(Subscription.status == SubscriptionStatus.ACTIVE)
    ) or 0
    return AdminStatsResponse(
        total_parents=total_parents,
        verified_parents=verified_parents,
        total_children=total_children,
        active_subscriptions=active_subscriptions,
    )
