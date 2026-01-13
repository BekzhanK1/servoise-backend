"""
Application configuration
Uses Pydantic Settings for type-safe configuration management
"""

from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings"""

    # Project
    PROJECT_NAME: str = "Servoise API"
    VERSION: str = "0.1.0"
    DEBUG: bool = True  # Default to True for development

    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    WORKERS: int = 4  # Number of worker processes for production

    # CORS
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3000",
    ]

    @property
    def cors_origins_list(self) -> List[str]:
        """Get CORS origins as a list, handling both list and string formats"""
        if isinstance(self.CORS_ORIGINS, str):
            # If it's a string from env, parse it
            import json
            try:
                return json.loads(self.CORS_ORIGINS)
            except:
                return [origin.strip() for origin in self.CORS_ORIGINS.split(",")]
        return self.CORS_ORIGINS

    # Database
    DATABASE_URL: str = "sqlite:///./servoise.db"

    # Redis (for caching and rate limiting)
    REDIS_URL: str = "redis://localhost:6379/0"

    # Security
    SECRET_KEY: str = "change-me-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # Google OAuth
    GOOGLE_CLIENT_ID: str = ""
    GOOGLE_CLIENT_SECRET: str = ""
    # Backend callback URL (what Google redirects to)
    GOOGLE_REDIRECT_URI: str = "http://localhost:8000/api/v1/auth/google/callback"
    # Frontend callback URL (where backend redirects after auth)
    FRONTEND_CALLBACK_URL: str = "http://localhost:3000/callback"

    # API Keys (for future AI integrations)
    OPENAI_API_KEY: str = ""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
    )


settings = Settings()
