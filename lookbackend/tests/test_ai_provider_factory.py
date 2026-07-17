import pytest

from app.core.config import settings
from app.services.ai import get_ai_provider
from app.services.ai.ollama_provider import OllamaProvider


def test_default_provider_is_ollama():
    assert settings.AI_PROVIDER == "ollama"
    assert isinstance(get_ai_provider(), OllamaProvider)


def test_openai_provider_requires_api_key(monkeypatch):
    monkeypatch.setattr(settings, "AI_PROVIDER", "openai")
    monkeypatch.setattr(settings, "OPENAI_API_KEY", None)
    with pytest.raises(Exception):
        get_ai_provider()


def test_unknown_provider_raises(monkeypatch):
    monkeypatch.setattr(settings, "AI_PROVIDER", "not-a-real-provider")
    with pytest.raises(ValueError):
        get_ai_provider()
