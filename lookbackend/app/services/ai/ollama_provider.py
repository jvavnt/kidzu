import httpx
from fastapi import HTTPException, status

from app.core.config import settings
from app.services.ai.base import AIProvider, HomeworkAnalysisResult, PracticeQuestionResult, StoryResult
from app.services.ai.json_utils import parse_llm_json
from app.services.ai.prompts import ANALYSIS_SYSTEM_PROMPT, build_practice_prompt


class OllamaProvider(AIProvider):
    async def _generate(self, system_prompt: str, user_prompt: str) -> str:
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(
                    f"{settings.OLLAMA_BASE_URL}/api/generate",
                    json={
                        "model": settings.OLLAMA_MODEL,
                        "system": system_prompt,
                        "prompt": user_prompt,
                        "stream": False,
                        "format": "json",
                    },
                )
        except httpx.RequestError as exc:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=f"Could not reach Ollama at {settings.OLLAMA_BASE_URL}. Is it running?",
            ) from exc

        if response.status_code >= 400:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY, detail=f"Ollama error: {response.text}"
            )
        return response.json()["response"]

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
