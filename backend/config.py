from __future__ import annotations

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    SECRET_KEY: str = "change-me"
    DATABASE_URL: str = "sqlite:///./stride.db"
    PORT: int = 8000
    ENVIRONMENT: str = "development"

    # Atlassian Confluence OAuth 2.0
    ATLASSIAN_CLIENT_ID: str = ""
    ATLASSIAN_CLIENT_SECRET: str = ""
    ATLASSIAN_CALLBACK_URL: str = "http://localhost:8000/auth/callback"
    ATLASSIAN_OAUTH_URL: str = "https://auth.atlassian.com/authorize"
    ATLASSIAN_TOKEN_URL: str = "https://auth.atlassian.com/oauth/token"

    # dbllm — AI Coach
    DBLLM_API_URL: str = ""
    DBLLM_API_KEY: str = ""
    DBLLM_MODEL_NAME: str = ""

    # Wearable Sync (test feature — toggle on/off)
    WEARABLE_SYNC_ENABLED: bool = False

    # Garmin Health API (OAuth 1.0a)
    GARMIN_CONSUMER_KEY: str = ""
    GARMIN_CONSUMER_SECRET: str = ""

    # Fitbit Web API (OAuth 2.0)
    FITBIT_CLIENT_ID: str = ""
    FITBIT_CLIENT_SECRET: str = ""
    FITBIT_REDIRECT_URI: str = "http://localhost:8000/api/wearables/fitbit/callback"

    # Whoop API (OAuth 2.0)
    WHOOP_CLIENT_ID: str = ""
    WHOOP_CLIENT_SECRET: str = ""
    WHOOP_REDIRECT_URI: str = "http://localhost:8000/api/wearables/whoop/callback"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
