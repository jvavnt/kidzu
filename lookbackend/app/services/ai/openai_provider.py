from fastapi import HTTPException, status

from app.core.config import settings
from app.services.ai.base import AIProvider, HomeworkAnalysisResult, PracticeQuestionResult, StoryResult
from app.services.ai.json_utils import parse_llm_json
from app.services.ai.prompts import ANALYSIS_SYSTEM_PROMPT, build_practice_prompt


class OpenAIProvider(AIProvider):
    def __init__(self) -> None:
        if not settings.OPENAI_API_KEY:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="OPENAI_API_KEY is not configured.",
            )

    async def _chat(self, system_prompt: str, user_prompt: str) -> str:
        try:
            from openai import AsyncOpenAI
        except ImportError as exc:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="The `openai` package is not installed.",
            ) from exc

        client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        try:
            response = await client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                response_format={"type": "json_object"},
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            )
        except Exception as exc:  # openai raises its own exception hierarchy
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY, detail=f"OpenAI error: {exc}"
            ) from exc
        return response.choices[0].message.content or "{}"

    async def analyze_homework(self, ocr_text: str) -> HomeworkAnalysisResult:
        raw = await self._chat(ANALYSIS_SYSTEM_PROMPT, ocr_text)
        data = parse_llm_json(raw)
        return {**data, "raw": data}  # type: ignore[typeddict-item]

    async def generate_practice(
        self, analysis: HomeworkAnalysisResult, difficulty: str, count: int
    ) -> list[PracticeQuestionResult]:
        prompt = build_practice_prompt(analysis["topic"], analysis["subject"], difficulty, count)
        raw = await self._chat(prompt, "Generate the practice questions now, as a JSON object with a `questions` array.")
        data = parse_llm_json(raw)
        items = data if isinstance(data, list) else data.get("questions", [])
        return [{"difficulty": difficulty, **item} for item in items]

    async def generate_story(self, system_prompt: str, user_prompt: str) -> StoryResult:
        raw = await self._chat(system_prompt, user_prompt)
        data = parse_llm_json(raw)
        return {**data, "raw": data}  # type: ignore[typeddict-item]
