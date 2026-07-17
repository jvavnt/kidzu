from abc import ABC, abstractmethod
from typing import Any, TypedDict


class HomeworkAnalysisResult(TypedDict):
    subject: str
    topic: str
    chapter: str | None
    difficulty: str
    estimated_grade: str
    question_type: str
    learning_objectives: list[str]
    summary: str
    raw: dict[str, Any]


class PracticeQuestionResult(TypedDict):
    difficulty: str
    question_text: str
    hints: list[str]


class StoryMissionResult(TypedDict):
    title: str
    mission_text: str
    mini_challenge: str
    reward_text: str


class StoryResult(TypedDict):
    title: str
    narrative: str
    companion_intro: str
    missions: list[StoryMissionResult]
    raw: dict[str, Any]


class AIProvider(ABC):
    """A tutor, never an answer key: implementations must analyze homework
    and generate practice/hints that teach, not solved answers."""

    @abstractmethod
    async def analyze_homework(self, ocr_text: str) -> HomeworkAnalysisResult: ...

    @abstractmethod
    async def generate_practice(
        self, analysis: HomeworkAnalysisResult, difficulty: str, count: int
    ) -> list[PracticeQuestionResult]: ...

    @abstractmethod
    async def generate_story(self, system_prompt: str, user_prompt: str) -> StoryResult: ...
