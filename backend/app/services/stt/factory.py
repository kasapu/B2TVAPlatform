"""
STT Provider Factory.

Allows creating STT providers based on configuration.
"""
import structlog
from typing import Optional

from app.services.stt.base import STTProvider
from app.services.stt.whisper import WhisperSTT
from app.config import settings

logger = structlog.get_logger()


class STTFactory:
    """Factory for creating STT provider instances."""

    @staticmethod
    def create(provider: Optional[str] = None) -> STTProvider:
        """
        Create an STT provider based on configuration.

        Args:
            provider: Provider name (whisper, deepgram, assemblyai)
                     If None, uses settings.stt_provider

        Returns:
            STTProvider instance

        Raises:
            ValueError: If provider is not supported
        """
        provider = provider or settings.stt_provider

        providers = {
            "whisper": lambda: WhisperSTT(
                api_key=settings.openai_api_key,
                model="whisper-1"
            ),
            # Add other providers here as needed
            # "deepgram": lambda: DeepgramSTT(api_key=settings.deepgram_api_key),
            # "assemblyai": lambda: AssemblyAISTT(api_key=settings.assemblyai_api_key),
        }

        if provider not in providers:
            raise ValueError(
                f"Unsupported STT provider: {provider}. "
                f"Supported providers: {list(providers.keys())}"
            )

        logger.info("Creating STT provider", provider=provider)
        return providers[provider]()


# Global STT instance (lazy initialized)
_stt_instance: Optional[STTProvider] = None


def get_stt() -> STTProvider:
    """
    Get or create the global STT provider instance.

    Returns:
        STTProvider instance
    """
    global _stt_instance

    if _stt_instance is None:
        _stt_instance = STTFactory.create()

    return _stt_instance
