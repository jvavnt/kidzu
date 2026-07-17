from app.core.config import settings
from app.services.ai.base import AIProvider


def get_ai_provider() -> AIProvider:
    if settings.AI_PROVIDER == "ollama":
        from app.services.ai.ollama_provider import OllamaProvider

        return OllamaProvider()
    if settings.AI_PROVIDER == "openai":
        from app.services.ai.openai_provider import OpenAIProvider

        return OpenAIProvider()
    if settings.AI_PROVIDER == "gemini":
        from app.services.ai.gemini_provider import GeminiProvider

        return GeminiProvider()
    raise ValueError(f"Unknown AI_PROVIDER: {settings.AI_PROVIDER}")


__all__ = ["AIProvider", "get_ai_provider"]
