from fastapi import HTTPException, status

from app.core.config import settings
from app.services.ai.base import AIProvider, HomeworkAnalysisResult, PracticeQuestionResult, StoryResult
from app.services.ai.json_utils import parse_llm_json
from app.services.ai.prompts import ANALYSIS_SYSTEM_PROMPT, build_practice_prompt


class GeminiProvider(AIProvider):
    def __init__(self) -> None:
        if not settings.GEMINI_API_KEY:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="GEMINI_API_KEY is not configured.",
            )

    async def _generate(self, system_prompt: str, user_prompt: str) -> str:
        try:
            import google.generativeai as genai
        except ImportError as exc:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="The `google-generativeai` package is not installed.",
            ) from exc

        genai.configure(api_key=settings.GEMINI_API_KEY)
        model = genai.GenerativeModel(
            settings.GEMINI_MODEL,
            system_instruction=system_prompt,
            generation_config={"response_mime_type": "application/json"},
        )
        try:
            response = await model.generate_content_async(user_prompt)
        except Exception as exc:  # google-generativeai raises its own exceptions
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY, detail=f"Gemini error: {exc}"
            ) from exc
        return response.text

    async def analyze_homework(self, ocr_text: str) -> HomeworkAnalysisResult:
        raw = await self._generate(ANALYSIS_SYSTEM_PROMPT, ocr_text)
        data = parse_llm_json(raw)
        return {**data, "raw": data}  # type: ignore[typeddict-item]

    async def generate_practice(
        self, analysis: HomeworkAnalysisResult, difficulty: str, count: int
    ) -> list[PracticeQuestionResult]:
        prompt = build_practice_prompt(analysis["topic"], analysis["subject"], difficulty, count)
        raw = await self._generate(prompt, "Generate the practice questions now.")
        data = parse_llm_json(raw)
        items = data if isinstance(data, list) else data.get("questions", [])
        return [{"difficulty": difficulty, **item} for item in items]

    async def generate_story(self, system_prompt: str, user_prompt: str) -> StoryResult:
        raw = await self._generate(system_prompt, user_prompt)
        data = parse_llm_json(raw)
        return {**data, "raw": data}  # type: ignore[typeddict-item]
