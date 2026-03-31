"""
BOA-Tracker Configuration
Application configuration management using Pydantic Settings
"""

from typing import Optional

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    # Plaid Configuration
    PLAID_CLIENT_ID: str
    PLAID_SECRET: str
    PLAID_ACCESS_TOKEN: Optional[str] = None
    PLAID_ENV: str = "sandbox"

    # Anthropic API (Claude)
    ANTHROPIC_API_KEY: str

    # Resend API (Email)
    RESEND_API_KEY: str
    RESEND_FROM_EMAIL: str
    ALERT_EMAIL: str

    # Budget Configuration
    MONTHLY_BUDGET: float = 1200.0
    FOOD_WEEKLY_LIMIT: float = 80.0
    WARN_THRESHOLD: float = 0.80

    # Application Configuration
    APP_NAME: str = "BOA-Tracker"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = False
    LOG_LEVEL: str = "INFO"

    # Database Configuration
    DATABASE_URL: str = "sqlite:///./data/tracker.db"

    # CORS Configuration (Vercel frontend)
    FRONTEND_URL: str = "http://localhost:3000"
    ALLOWED_ORIGINS: str = "http://localhost:3000,https://your-vercel-app.vercel.app"

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
