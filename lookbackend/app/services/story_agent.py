import uuid

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.child import Child
from app.models.homework import Homework
from app.models.parent import Parent
from app.models.story import Mission, Story, StoryWorld
from app.services import companion_service, gamification_service, homework_service
from app.services.ai.base import AIProvider
from app.services.ai.prompt_manager import PromptManager

SUBJECT_WORLD_MAP: dict[str, StoryWorld] = {
    "math": StoryWorld.TREASURE_HUNT,
    "mathematics": StoryWorld.TREASURE_HUNT,
    "science": StoryWorld.SPACE_MISSION,
    "english": StoryWorld.MAGIC_FOREST,
    "language arts": StoryWorld.MAGIC_FOREST,
    "history": StoryWorld.TIME_TRAVEL,
    "geography": StoryWorld.WORLD_EXPLORER,
    "coding": StoryWorld.ROBOT_FACTORY,
    "computer science": StoryWorld.ROBOT_FACTORY,
}

DEFAULT_MISSION_COUNT = 3


def _world_for_subject(subject: str) -> StoryWorld:
    return SUBJECT_WORLD_MAP.get(subject.strip().lower(), StoryWorld.MYSTERY_QUEST)


async def generate_story(db: Session, parent: Parent, homework_id: uuid.UUID, ai_provider: AIProvider) -> Story:
    homework: Homework = homework_service.get_owned_homework(db, parent, homework_id)
    if homework.analysis is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Homework must be analyzed first - run /ai/analyze-homework",
        )

    child = db.get(Child, homework.child_id)
    analysis = homework.analysis

    # Reuse Sprint 2's practice generation as the mission's academic content -
    # the story only ever wraps these questions, it never invents new ones.
    questions = homework.practice_questions
    if not questions:
        questions = await homework_service.generate_practice(
            db, homework, ai_provider, analysis.difficulty, DEFAULT_MISSION_COUNT
        )

    world = _world_for_subject(analysis.subject)
    companion_type, companion_meta = companion_service.get_or_default_companion(db, child.id)
    memory = companion_service.get_character_memory(db, child)

    system_prompt, user_prompt = PromptManager.build_story_prompt(
        companion_name=companion_meta["name"],
        companion_personality=companion_meta["personality"],
        companion_encouragement_style=companion_meta["encouragement_style"],
        child_name=child.name,
        world=world.value.replace("_", " "),
        subject=analysis.subject,
        topic=analysis.topic,
        summary=analysis.summary or analysis.topic,
        favorite_subject=memory["favorite_subject"],
        current_streak=memory["current_streak"],
        question_count=len(questions),
    )

    result = await ai_provider.generate_story(system_prompt, user_prompt)
    mission_wrappers = result.get("missions", [])

    story = Story(
        homework_id=homework.id,
        child_id=child.id,
        world=world,
        title=result.get("title", f"{child.name}'s Adventure"),
        narrative=result.get("narrative", ""),
        companion_intro=result.get("companion_intro"),
        raw_ai_response=result.get("raw"),
    )
    db.add(story)
    db.flush()

    for index, question in enumerate(questions):
        wrapper = mission_wrappers[index] if index < len(mission_wrappers) else {}
        mission = Mission(
            story_id=story.id,
            practice_question_id=question.id,
            sequence_index=index,
            title=wrapper.get("title", f"Mission {index + 1}"),
            mission_text=wrapper.get("mission_text", question.question_text),
            hint_text=" | ".join(question.hints) if question.hints else None,
            mini_challenge=wrapper.get("mini_challenge"),
            reward_text=wrapper.get("reward_text"),
        )
        db.add(mission)

    gamification_service.set_current_world(db, child.id, world.value)
    db.commit()
    db.refresh(story)
    return story


def list_story_history(db: Session, parent: Parent, child_id: uuid.UUID) -> list[Story]:
    child = db.get(Child, child_id)
    if child is None or child.parent_id != parent.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Child not found")
    return list(db.scalars(select(Story).where(Story.child_id == child_id).order_by(Story.created_at.desc())).all())


def get_owned_story(db: Session, parent: Parent, story_id: uuid.UUID) -> Story:
    story = db.get(Story, story_id)
    if story is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Story not found")
    child = db.get(Child, story.child_id)
    if child is None or child.parent_id != parent.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Story not found")
    return story
