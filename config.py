# backend/app/config.py

import os

class Settings:
    DATABASE_URL: str = os.getenv("DATABASE_URL", "postgresql://postgres:Ktejas10@localhost:5432/chatbot_db")
    OPENROUTER_API_KEY: str = os.getenv("OPENROUTER_API_KEY", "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")
    OPENROUTER_MODEL: str = os.getenv("OPENROUTER_MODEL", "openrouter/auto")
    CORS_ORIGINS: str = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://localhost:8080")

settings = Settings()
