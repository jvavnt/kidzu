"""Import order matters: later modules reference earlier ones by name."""

from app.models.role import Role, role_permissions
from app.models.permission import Permission
from app.models.parent import Parent
from app.models.child import Child
from app.models.subscription import Subscription, SubscriptionStatus
from app.models.refresh_token import RefreshToken
from app.models.verification_token import EmailVerificationToken, PasswordResetToken
from app.models.homework import Homework, HomeworkFile, HomeworkAnalysis, HomeworkStatus
from app.models.practice import PracticeQuestion, PracticeAttempt, DifficultyLevel
from app.models.learning_progress import LearningProgress
from app.models.companion import ChildCompanion, CompanionType
from app.models.story import Story, StoryWorld, Mission, MissionStatus, MissionProgress
from app.models.gamification import (
    Reward,
    RewardType,
    Badge,
    Achievement,
    XPHistory,
    DailyStreak,
    GamificationProfile,
)

__all__ = [
    "Role",
    "role_permissions",
    "Permission",
    "Parent",
    "Child",
    "Subscription",
    "SubscriptionStatus",
    "RefreshToken",
    "EmailVerificationToken",
    "PasswordResetToken",
    "Homework",
    "HomeworkFile",
    "HomeworkAnalysis",
    "HomeworkStatus",
    "PracticeQuestion",
    "PracticeAttempt",
    "DifficultyLevel",
    "LearningProgress",
    "ChildCompanion",
    "CompanionType",
    "Story",
    "StoryWorld",
    "Mission",
    "MissionStatus",
    "MissionProgress",
    "Reward",
    "RewardType",
    "Badge",
    "Achievement",
    "XPHistory",
    "DailyStreak",
    "GamificationProfile",
]
