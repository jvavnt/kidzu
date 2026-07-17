import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_parent
from app.db.session import get_db
from app.models.parent import Parent
from app.schemas.gamification import (
    MissionCompleteRequest,
    MissionCompleteResponse,
    MissionProgressRead,
    MissionStartRequest,
)
from app.schemas.story import MissionRead
from app.services import mission_agent

router = APIRouter(prefix="/missions", tags=["missions"])


@router.get("", response_model=list[MissionRead])
async def list_missions(
    story_id: uuid.UUID,
    parent: Parent = Depends(get_current_parent),
    db: Session = Depends(get_db),
):
    return mission_agent.list_missions_for_story(db, parent, story_id)


@router.post("/start", response_model=MissionProgressRead)
async def start_mission(
    payload: MissionStartRequest,
    parent: Parent = Depends(get_current_parent),
    db: Session = Depends(get_db),
):
    return mission_agent.start_mission(db, parent, payload.mission_id, payload.child_id)


@router.post("/complete", response_model=MissionCompleteResponse)
async def complete_mission(
    payload: MissionCompleteRequest,
    parent: Parent = Depends(get_current_parent),
    db: Session = Depends(get_db),
):
    result = mission_agent.complete_mission(
        db, parent, payload.mission_progress_id, payload.child_id, payload.answer_text
    )
    return MissionCompleteResponse(
        progress=result["progress"],
        xp_earned=result["xp_earned"],
        coins_earned=result["coins_earned"],
        new_achievements=result["new_achievements"],
        next_mission_id=result["next_mission_id"],
    )
