import uuid
from typing import TypedDict

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.child import Child
from app.models.companion import ChildCompanion, CompanionType
from app.models.gamification import DailyStreak, GamificationProfile
from app.models.learning_progress import LearningProgress
from app.models.parent import Parent


class CompanionMeta(TypedDict):
    name: str
    avatar: str
    personality: str
    greeting: str
    learning_style: str
    encouragement_style: str


COMPANION_CATALOG: dict[CompanionType, CompanionMeta] = {
    CompanionType.ROBOT: {
        "name": "Byte",
        "avatar": "🤖",
        "personality": "logical, curious, a little literal",
        "greeting": "Beep boop! Systems ready for adventure, friend!",
        "learning_style": "step-by-step and methodical",
        "encouragement_style": "counts progress out loud like a mission checklist",
    },
    CompanionType.DRAGON: {
        "name": "Ember",
        "avatar": "🐉",
        "personality": "bold, warm, a little dramatic",
        "greeting": "Roar! Ready to hunt some treasure together?",
        "learning_style": "big-picture and adventurous",
        "encouragement_style": "cheers loudly and calls the child 'brave hero'",
    },
    CompanionType.ASTRONAUT: {
        "name": "Nova",
        "avatar": "🧑‍🚀",
        "personality": "calm, wonder-filled, exploratory",
        "greeting": "Houston, we have a hero! Ready for liftoff?",
        "learning_style": "exploratory, connects ideas to space and discovery",
        "encouragement_style": "gives 'mission control' style countdowns and praise",
    },
    CompanionType.PIRATE: {
        "name": "Captain Sal",
        "avatar": "🏴‍☠️",
        "personality": "cheeky, brave, treasure-obsessed",
        "greeting": "Ahoy matey! Let's chart a course to victory!",
        "learning_style": "playful and treasure-hunt driven",
        "encouragement_style": "celebrates with pirate slang and gold-coin talk",
    },
    CompanionType.SCIENTIST: {
        "name": "Dr. Quinn",
        "avatar": "🧑‍🔬",
        "personality": "inquisitive, patient, loves experiments",
        "greeting": "Fascinating! Let's run some experiments today!",
        "learning_style": "hypothesis-driven, encourages testing ideas",
        "encouragement_style": "praises curiosity and careful thinking",
    },
    CompanionType.WIZARD: {
        "name": "Sage Willow",
        "avatar": "🧙",
        "personality": "wise, gentle, a little mysterious",
        "greeting": "Ah, a young spellcaster arrives! Let's learn some magic.",
        "learning_style": "story-driven, frames learning as spellcraft",
        "encouragement_style": "grants 'magic points' and speaks in gentle riddles",
    },
    CompanionType.TALKING_CAT: {
        "name": "Whiskers",
        "avatar": "🐱",
        "personality": "playful, witty, independent",
        "greeting": "Meow! I smell an adventure brewing.",
        "learning_style": "curious and snack-break friendly",
        "encouragement_style": "purrs approval and gives cheeky compliments",
    },
    CompanionType.TALKING_DOG: {
        "name": "Buddy",
        "avatar": "🐶",
        "personality": "loyal, enthusiastic, endlessly supportive",
        "greeting": "Woof! I'm SO excited to learn with you today!",
        "learning_style": "energetic and encouraging, celebrates every small win",
        "encouragement_style": "tail-wagging enthusiasm for every attempt",
    },
}


def _get_owned_child(db: Session, parent: Parent, child_id: uuid.UUID) -> Child:
    child = db.get(Child, child_id)
    if child is None or child.parent_id != parent.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Child not found")
    return child


def list_companion_catalog() -> list[dict]:
    return [{"companion_type": t.value, **meta} for t, meta in COMPANION_CATALOG.items()]


def select_companion(
    db: Session, parent: Parent, child_id: uuid.UUID, companion_type: CompanionType, nickname: str | None
) -> ChildCompanion:
    _get_owned_child(db, parent, child_id)

    companion = db.scalar(select(ChildCompanion).where(ChildCompanion.child_id == child_id))
    if companion is None:
        companion = ChildCompanion(child_id=child_id, companion_type=companion_type, nickname=nickname)
        db.add(companion)
    else:
        companion.companion_type = companion_type
        companion.nickname = nickname

    db.commit()
    db.refresh(companion)
    return companion


def get_current_companion(db: Session, parent: Parent, child_id: uuid.UUID) -> ChildCompanion:
    _get_owned_child(db, parent, child_id)
    companion = db.scalar(select(ChildCompanion).where(ChildCompanion.child_id == child_id))
    if companion is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No companion selected yet")
    return companion


def get_or_default_companion(db: Session, child_id: uuid.UUID) -> tuple[CompanionType, CompanionMeta]:
    """Used internally by StoryAgent - falls back to Robot if the child hasn't picked one."""
    companion = db.scalar(select(ChildCompanion).where(ChildCompanion.child_id == child_id))
    companion_type = companion.companion_type if companion else CompanionType.ROBOT
    return companion_type, COMPANION_CATALOG[companion_type]


def get_character_memory(db: Session, child: Child) -> dict:
    """Sprint 3 Feature 5 - character memory, built by reusing existing
    LearningProgress (Sprint 2) rather than storing subject stats twice."""
    progress_rows = list(db.scalars(select(LearningProgress).where(LearningProgress.child_id == child.id)).all())
    favorite_subject = None
    weak_subject = None
    if progress_rows:
        favorite_subject = max(progress_rows, key=lambda p: p.mastery_score).subject
        weak_subject = min(progress_rows, key=lambda p: p.mastery_score).subject

    profile = db.scalar(select(GamificationProfile).where(GamificationProfile.child_id == child.id))
    streak = db.scalar(select(DailyStreak).where(DailyStreak.child_id == child.id))
    companion_type, meta = get_or_default_companion(db, child.id)

    return {
        "child_name": child.name,
        "companion_type": companion_type.value,
        "companion_name": meta["name"],
        "favorite_subject": favorite_subject,
        "weak_subject": weak_subject,
        "current_level": profile.level if profile else 1,
        "current_world": profile.current_world if profile else None,
        "current_streak": streak.current_streak if streak else 0,
    }
