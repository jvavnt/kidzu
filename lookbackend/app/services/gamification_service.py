import uuid
from datetime import date, datetime, timedelta, timezone

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.gamification import (
    Achievement,
    Badge,
    DailyStreak,
    GamificationProfile,
    Reward,
    RewardType,
    XPHistory,
)
from app.models.story import MissionProgress, MissionStatus, Story

XP_PER_LEVEL = 100


def _get_or_create_profile(db: Session, child_id: uuid.UUID) -> GamificationProfile:
    profile = db.scalar(select(GamificationProfile).where(GamificationProfile.child_id == child_id))
    if profile is None:
        profile = GamificationProfile(child_id=child_id)
        db.add(profile)
        db.flush()
    return profile


def grant_xp(db: Session, child_id: uuid.UUID, amount: int, reason: str, reference_id: uuid.UUID | None) -> GamificationProfile:
    profile = _get_or_create_profile(db, child_id)
    profile.total_xp += amount
    profile.level = 1 + profile.total_xp // XP_PER_LEVEL
    db.add(XPHistory(child_id=child_id, amount=amount, reason=reason, reference_id=reference_id, created_at=datetime.now(timezone.utc)))
    db.add(Reward(
        child_id=child_id, reward_type=RewardType.XP, amount=amount, description=f"+{amount} XP for {reason}",
        granted_at=datetime.now(timezone.utc),
    ))
    return profile


def grant_coins(db: Session, child_id: uuid.UUID, amount: int, reason: str) -> GamificationProfile:
    profile = _get_or_create_profile(db, child_id)
    profile.coins += amount
    db.add(Reward(
        child_id=child_id, reward_type=RewardType.COINS, amount=amount, description=f"+{amount} coins for {reason}",
        granted_at=datetime.now(timezone.utc),
    ))
    return profile


def record_daily_activity(db: Session, child_id: uuid.UUID) -> DailyStreak:
    streak = db.scalar(select(DailyStreak).where(DailyStreak.child_id == child_id))
    if streak is None:
        streak = DailyStreak(child_id=child_id, current_streak=0, longest_streak=0)
        db.add(streak)
        db.flush()

    today = date.today()
    if streak.last_activity_date == today:
        return streak
    if streak.last_activity_date == today - timedelta(days=1):
        streak.current_streak += 1
    else:
        streak.current_streak = 1
    streak.longest_streak = max(streak.longest_streak, streak.current_streak)
    streak.last_activity_date = today
    return streak


def set_current_world(db: Session, child_id: uuid.UUID, world: str) -> None:
    profile = _get_or_create_profile(db, child_id)
    profile.current_world = world


BADGE_CRITERIA_CHECKS: dict[str, str] = {
    "FIRST_MISSION": "completed_missions>=1",
    "MISSION_MASTER": "completed_missions>=10",
    "STREAK_3": "streak>=3",
    "STREAK_7": "streak>=7",
    "STORY_EXPLORER": "stories>=3",
}


def check_and_grant_achievements(db: Session, child_id: uuid.UUID) -> list[Achievement]:
    completed_missions = db.scalar(
        select(func.count()).select_from(MissionProgress).where(
            MissionProgress.child_id == child_id, MissionProgress.status == MissionStatus.COMPLETED
        )
    ) or 0
    streak = db.scalar(select(DailyStreak).where(DailyStreak.child_id == child_id))
    current_streak = streak.current_streak if streak else 0
    stories_count = db.scalar(
        select(func.count()).select_from(Story).where(Story.child_id == child_id)
    ) or 0

    stats = {"completed_missions": completed_missions, "streak": current_streak, "stories": stories_count}
    already_earned_ids = set(
        db.scalars(select(Achievement.badge_id).where(Achievement.child_id == child_id)).all()
    )

    newly_earned: list[Achievement] = []
    badges = list(db.scalars(select(Badge)).all())
    for badge in badges:
        if badge.id in already_earned_ids:
            continue
        expr = BADGE_CRITERIA_CHECKS.get(badge.code)
        if not expr:
            continue
        key, _, threshold = expr.partition(">=")
        if stats.get(key, 0) >= int(threshold):
            achievement = Achievement(child_id=child_id, badge_id=badge.id, earned_at=datetime.now(timezone.utc))
            db.add(achievement)
            db.add(Reward(
                child_id=child_id, reward_type=RewardType.BADGE, badge_code=badge.code,
                description=f"Earned the {badge.name} badge!", granted_at=datetime.now(timezone.utc),
            ))
            newly_earned.append(achievement)

    return newly_earned


def get_profile(db: Session, child_id: uuid.UUID) -> dict:
    profile = _get_or_create_profile(db, child_id)
    streak = db.scalar(select(DailyStreak).where(DailyStreak.child_id == child_id))
    achievements_count = db.scalar(
        select(func.count()).select_from(Achievement).where(Achievement.child_id == child_id)
    ) or 0

    return {
        "child_id": child_id,
        "total_xp": profile.total_xp,
        "coins": profile.coins,
        "level": profile.level,
        "xp_to_next_level": XP_PER_LEVEL - (profile.total_xp % XP_PER_LEVEL),
        "current_world": profile.current_world,
        "current_streak": streak.current_streak if streak else 0,
        "longest_streak": streak.longest_streak if streak else 0,
        "achievements_count": achievements_count,
    }


def list_achievements(db: Session, child_id: uuid.UUID) -> list[dict]:
    badges = list(db.scalars(select(Badge)).all())
    earned = {
        a.badge_id: a.earned_at
        for a in db.scalars(select(Achievement).where(Achievement.child_id == child_id)).all()
    }
    return [
        {
            "badge_id": badge.id,
            "code": badge.code,
            "name": badge.name,
            "description": badge.description,
            "icon": badge.icon,
            "earned": badge.id in earned,
            "earned_at": earned.get(badge.id),
        }
        for badge in badges
    ]
