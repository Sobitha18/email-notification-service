import os
from functools import lru_cache

class Settings:
    # SendGrid Configuration
    sendgrid_api_key: str = os.getenv("SENDGRID_API_KEY", "")
    sender_email: str = os.getenv("SENDER_EMAIL", "noreply@company.com")  # BUG: Hardcoded domain

    # Server Configuration
    backend_port: int = int(os.getenv("BACKEND_PORT", 8001))

    # Database (optional for this service)
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./email_service.db")

@lru_cache
def get_settings():
    return Settings()
