"""
Application configuration using Pydantic Settings.
"""
from pydantic_settings import BaseSettings
from pydantic import Field
from typing import List


class Settings(BaseSettings):
    """Application settings."""

    # Application
    app_name: str = Field(default="B2T Voice Platform", alias="APP_NAME")
    app_env: str = Field(default="development", alias="APP_ENV")
    debug: bool = Field(default=True, alias="DEBUG")
    api_host: str = Field(default="0.0.0.0", alias="API_HOST")
    api_port: int = Field(default=8000, alias="API_PORT")

    # Database
    database_url: str = Field(..., alias="DATABASE_URL")

    # Redis
    redis_url: str = Field(..., alias="REDIS_URL")

    # OpenAI (Whisper STT)
    openai_api_key: str = Field(..., alias="OPENAI_API_KEY")

    # Anthropic (Claude NLU)
    anthropic_api_key: str = Field(..., alias="ANTHROPIC_API_KEY")

    # ElevenLabs (TTS)
    elevenlabs_api_key: str = Field(..., alias="ELEVENLABS_API_KEY")
    elevenlabs_default_voice_id: str = Field(
        default="21m00Tcm4TlvDq8ikWAM",
        alias="ELEVENLABS_DEFAULT_VOICE_ID"
    )

    # Twilio
    twilio_account_sid: str = Field(..., alias="TWILIO_ACCOUNT_SID")
    twilio_auth_token: str = Field(..., alias="TWILIO_AUTH_TOKEN")
    twilio_phone_number: str = Field(..., alias="TWILIO_PHONE_NUMBER")

    # Service Providers
    stt_provider: str = Field(default="whisper", alias="STT_PROVIDER")
    tts_provider: str = Field(default="elevenlabs", alias="TTS_PROVIDER")
    nlu_provider: str = Field(default="claude", alias="NLU_PROVIDER")

    # Session
    session_ttl: int = Field(default=3600, alias="SESSION_TTL")

    # Webhook
    webhook_base_url: str = Field(..., alias="WEBHOOK_BASE_URL")

    # CORS
    cors_origins: List[str] = Field(
        default=["http://localhost:3000"],
        alias="CORS_ORIGINS"
    )

    # Logging
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")

    class Config:
        env_file = ".env"
        case_sensitive = False

        @classmethod
        def parse_env_var(cls, field_name: str, raw_val: str):
            """Parse environment variables."""
            if field_name == "cors_origins":
                return [origin.strip() for origin in raw_val.split(",")]
            return raw_val


# Global settings instance
settings = Settings()
