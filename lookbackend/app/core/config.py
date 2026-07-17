from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # App
    APP_NAME: str = "Kidzu AI API"
    ENVIRONMENT: str = "development"
    FRONTEND_URL: str = "http://localhost:5173"
    CORS_ORIGINS: str = "http://localhost:5173"

    # Database
    DATABASE_URL: str = "postgresql+psycopg2://kidzu:kidzu@localhost:5432/kidzu"

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # JWT
    JWT_SECRET_KEY: str = "change-me-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_EXPIRE_MINUTES: int = 15
    JWT_REFRESH_EXPIRE_DAYS: int = 30

    # Bootstrap admin (used by scripts/seed_roles.py)
    BOOTSTRAP_ADMIN_EMAIL: str = "admin@kidzu.ai"
    BOOTSTRAP_ADMIN_PASSWORD: str = "ChangeMe123!"

    # LemonSqueezy
    LEMONSQUEEZY_API_KEY: str | None = None
    LEMONSQUEEZY_STORE_ID: str | None = None
    LEMONSQUEEZY_VARIANT_ID: str | None = None
    LEMONSQUEEZY_WEBHOOK_SECRET: str | None = None

    # Uploads
    UPLOAD_DIR: str = "uploads"
    MAX_UPLOAD_SIZE_MB: int = 15
    ALLOWED_UPLOAD_MIME_TYPES: str = "image/jpeg,image/png,image/webp,application/pdf"

    # OCR
    OCR_PROVIDER: str = "tesseract"

    # AI provider (homework analysis / tutoring / practice generation)
    AI_PROVIDER: str = "ollama"
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "llama3"
    OPENAI_API_KEY: str | None = None
    OPENAI_MODEL: str = "gpt-4o-mini"
    GEMINI_API_KEY: str | None = None
    GEMINI_MODEL: str = "gemini-1.5-flash"

    @property
    def allowed_upload_mime_types_list(self) -> list[str]:
        return [t.strip() for t in self.ALLOWED_UPLOAD_MIME_TYPES.split(",") if t.strip()]

    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
