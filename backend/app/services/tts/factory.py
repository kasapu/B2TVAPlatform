"""
TTS Provider Factory.

Allows creating TTS providers based on configuration.
"""
import structlog
from typing import Optional

from app.services.tts.base import TTSProvider
from app.services.tts.elevenlabs import ElevenLabsTTS
from app.config import settings

logger = structlog.get_logger()


class TTSFactory:
    """Factory for creating TTS provider instances."""

    @staticmethod
    def create(provider: Optional[str] = None) -> TTSProvider:
        """
        Create a TTS provider based on configuration.

        Args:
            provider: Provider name (elevenlabs, google, amazon)
                     If None, uses settings.tts_provider

        Returns:
            TTSProvider instance

        Raises:
            ValueError: If provider is not supported
        """
        provider = provider or settings.tts_provider

        providers = {
            "elevenlabs": lambda: ElevenLabsTTS(
                api_key=settings.elevenlabs_api_key,
                default_voice_id=settings.elevenlabs_default_voice_id
            ),
            # Add other providers here as needed
            # "google": lambda: GoogleTTS(api_key=settings.google_api_key),
            # "amazon": lambda: AmazonPollTTS(api_key=settings.aws_api_key),
        }

        if provider not in providers:
            raise ValueError(
                f"Unsupported TTS provider: {provider}. "
                f"Supported providers: {list(providers.keys())}"
            )

        logger.info("Creating TTS provider", provider=provider)
        return providers[provider]()


# Global TTS instance (lazy initialized)
_tts_instance: Optional[TTSProvider] = None


def get_tts() -> TTSProvider:
    """
    Get or create the global TTS provider instance.

    Returns:
        TTSProvider instance
    """
    global _tts_instance

    if _tts_instance is None:
        _tts_instance = TTSFactory.create()

    return _tts_instance
