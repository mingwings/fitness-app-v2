from __future__ import annotations

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    SECRET_KEY: str = "change-me"
    DATABASE_URL: str = "sqlite:///./stride.db"
    PORT: int = 8000
    ENVIRONMENT: str = "development"

    # Atlassian OAuth (future)
    ATLASSIAN_CLIENT_ID: str = ""
    ATLASSIAN_CLIENT_SECRET: str = ""
    ATLASSIAN_CALLBACK_URL: str = ""
    ATLASSIAN_OAUTH_URL: str = "https://auth.atlassian.com/authorize"
    ATLASSIAN_TOKEN_URL: str = "https://auth.atlassian.com/oauth/token"

    # dbllm — AI Coach
    DBLLM_API_URL: str = ""
    DBLLM_API_KEY: str = ""
    DBLLM_MODEL_NAME: str = ""

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
