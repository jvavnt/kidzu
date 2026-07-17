import uuid

from fastapi import APIRouter, Depends
from redis.asyncio import Redis
from sqlalchemy.orm import Session

from app.api.deps import get_current_parent
from app.core.rate_limit import enforce_rate_limit
from app.core.redis import get_redis
from app.db.session import get_db
from app.models.parent import Parent
from app.schemas.story import StoryGenerateRequest, StoryListItem, StoryRead
from app.services import story_agent
from app.services.ai import get_ai_provider

router = APIRouter(prefix="/story", tags=["story"])


@router.post("/generate", response_model=StoryRead)
async def generate_story(
    payload: StoryGenerateRequest,
    parent: Parent = Depends(get_current_parent),
    db: Session = Depends(get_db),
    redis: Redis = Depends(get_redis),
):
    await enforce_rate_limit(redis, key=f"rl:story-generate:{parent.id}", limit=20, window_seconds=3600)
    return await story_agent.generate_story(db, parent, payload.homework_id, get_ai_provider())


@router.get("/history", response_model=list[StoryListItem])
async def story_history(
    child_id: uuid.UUID,
    parent: Parent = Depends(get_current_parent),
    db: Session = Depends(get_db),
):
    return story_agent.list_story_history(db, parent, child_id)


@router.get("/{story_id}", response_model=StoryRead)
async def get_story(
    story_id: uuid.UUID,
    parent: Parent = Depends(get_current_parent),
    db: Session = Depends(get_db),
):
    return story_agent.get_owned_story(db, parent, story_id)
