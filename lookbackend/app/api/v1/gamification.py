import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_parent
from app.db.session import get_db
from app.models.child import Child
from app.models.parent import Parent
from app.schemas.gamification import AchievementRead, GamificationProfileRead
from app.services import gamification_service

router = APIRouter(tags=["gamification"])


def _assert_owned_child(db: Session, parent: Parent, child_id: uuid.UUID) -> None:
    child = db.get(Child, child_id)
    if child is None or child.parent_id != parent.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Child not found")


@router.get("/gamification/profile", response_model=GamificationProfileRead)
async def gamification_profile(
    child_id: uuid.UUID,
    parent: Parent = Depends(get_current_parent),
    db: Session = Depends(get_db),
):
    _assert_owned_child(db, parent, child_id)
    return gamification_service.get_profile(db, child_id)


@router.get("/achievements", response_model=list[AchievementRead])
async def achievements(
    child_id: uuid.UUID,
    parent: Parent = Depends(get_current_parent),
    db: Session = Depends(get_db),
):
    _assert_owned_child(db, parent, child_id)
    return gamification_service.list_achievements(db, child_id)
