import uuid
from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.child import Child
from app.models.parent import Parent
from app.models.story import Mission, MissionProgress, MissionStatus, Story
from app.services import gamification_service


def _get_owned_child(db: Session, parent: Parent, child_id: uuid.UUID) -> Child:
    child = db.get(Child, child_id)
    if child is None or child.parent_id != parent.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Child not found")
    return child


def _get_owned_mission(db: Session, parent: Parent, mission_id: uuid.UUID) -> Mission:
    mission = db.get(Mission, mission_id)
    if mission is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Mission not found")
    story = db.get(Story, mission.story_id)
    child = db.get(Child, story.child_id) if story else None
    if child is None or child.parent_id != parent.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Mission not found")
    return mission


def list_missions_for_story(db: Session, parent: Parent, story_id: uuid.UUID) -> list[Mission]:
    story = db.get(Story, story_id)
    if story is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Story not found")
    child = db.get(Child, story.child_id)
    if child is None or child.parent_id != parent.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Story not found")
    return list(
        db.scalars(select(Mission).where(Mission.story_id == story_id).order_by(Mission.sequence_index)).all()
    )


def start_mission(db: Session, parent: Parent, mission_id: uuid.UUID, child_id: uuid.UUID) -> MissionProgress:
    _get_owned_child(db, parent, child_id)
    mission = _get_owned_mission(db, parent, mission_id)

    existing = db.scalar(
        select(MissionProgress).where(MissionProgress.mission_id == mission.id, MissionProgress.child_id == child_id)
    )
    if existing is not None:
        return existing

    progress = MissionProgress(
        mission_id=mission.id,
        child_id=child_id,
        status=MissionStatus.ACTIVE,
        started_at=datetime.now(timezone.utc),
    )
    db.add(progress)
    db.commit()
    db.refresh(progress)
    return progress


def complete_mission(
    db: Session, parent: Parent, mission_progress_id: uuid.UUID, child_id: uuid.UUID, answer_text: str
) -> dict:
    _get_owned_child(db, parent, child_id)

    progress = db.get(MissionProgress, mission_progress_id)
    if progress is None or progress.child_id != child_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Mission progress not found")
    mission = _get_owned_mission(db, parent, progress.mission_id)

    if progress.status == MissionStatus.COMPLETED:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Mission already completed")

    progress.answer_text = answer_text
    progress.status = MissionStatus.COMPLETED
    progress.completed_at = datetime.now(timezone.utc)

    gamification_service.grant_xp(db, child_id, mission.xp_reward, "mission_complete", mission.id)
    gamification_service.grant_coins(db, child_id, mission.coin_reward, "mission_complete")
    gamification_service.record_daily_activity(db, child_id)
    new_achievements = gamification_service.check_and_grant_achievements(db, child_id)

    next_mission = db.scalar(
        select(Mission).where(
            Mission.story_id == mission.story_id, Mission.sequence_index == mission.sequence_index + 1
        )
    )

    db.commit()
    db.refresh(progress)

    return {
        "progress": progress,
        "xp_earned": mission.xp_reward,
        "coins_earned": mission.coin_reward,
        "new_achievements": [a.badge.code for a in new_achievements],
        "next_mission_id": next_mission.id if next_mission else None,
    }
