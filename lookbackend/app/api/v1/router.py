from fastapi import APIRouter

from app.api.v1 import (
    admin,
    ai,
    auth,
    children,
    companions,
    gamification,
    homework,
    learning,
    missions,
    ocr,
    parents,
    practice,
    story,
    subscriptions,
)

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(auth.router)
api_router.include_router(parents.router)
api_router.include_router(children.router)
api_router.include_router(subscriptions.router)
api_router.include_router(admin.router)
api_router.include_router(homework.router)
api_router.include_router(ocr.router)
api_router.include_router(ai.router)
api_router.include_router(practice.router)
api_router.include_router(learning.router)
api_router.include_router(companions.router)
api_router.include_router(story.router)
api_router.include_router(missions.router)
api_router.include_router(gamification.router)
