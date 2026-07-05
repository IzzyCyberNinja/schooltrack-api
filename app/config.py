from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env', extra='ignore')

    DATABASE_URL: str = None
    SECRET_KEY: str = None
    ALGORITHM: str = None
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    ANTHROPIC_API_KEY: str = None

    # Resend email API
    RESEND_API_KEY: str = None
    # Sender shown to recipients. Must be a verified domain in Resend.
    # Use "onboarding@resend.dev" for testing (Resend's shared test domain).
    EMAILS_FROM: str = None

    CORS_ORIGINS: str = None

    def get_cors_origins(self) -> List[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(',')]

settings = Settings()
