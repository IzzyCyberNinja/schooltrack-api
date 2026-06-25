from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env', extra='ignore')

    DATABASE_URL: str = 'postgresql://edupredit_user:edupredit_password@localhost:5432/edupredit_db'
    SECRET_KEY: str = '***REMOVED_JWT_SECRET***'
    ALGORITHM: str = 'HS256'
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    ANTHROPIC_API_KEY: str = '***REMOVED_ANTHROPIC_KEY***'

    # Resend email API
    RESEND_API_KEY: str = '***REMOVED_RESEND_KEY***'
    # Sender shown to recipients. Must be a verified domain in Resend.
    # Use "onboarding@resend.dev" for testing (Resend's shared test domain).
    EMAILS_FROM: str = 'onboarding@scholartrack.ai'

    CORS_ORIGINS: str = 'http://localhost:5173,http://localhost:3000,https://scholartrack-frontend-klef.onrender.com'

    def get_cors_origins(self) -> List[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(',')]

settings = Settings()
