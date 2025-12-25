"""
Abstract base class for Text-to-Speech (TTS) providers.

This allows swapping between different TTS providers (ElevenLabs, Google, etc.)
without changing the core application logic.
"""
from abc import ABC, abstractmethod
from typing import AsyncIterator, Optional, Dict, List


class TTSProvider(ABC):
    """Abstract Text-to-Speech provider interface."""

    @abstractmethod
    async def synthesize(
        self,
        text: str,
        voice_id: Optional[str] = None,
        model_id: Optional[str] = None,
        voice_settings: Optional[Dict] = None
    ) -> bytes:
        """
        Convert text to speech audio.

        Args:
            text: Text to convert to speech
            voice_id: Voice identifier (provider-specific)
            model_id: Model identifier (provider-specific)
            voice_settings: Additional voice settings (speed, pitch, etc.)

        Returns:
            Audio bytes (typically MP3 or PCM)
        """
        pass

    @abstractmethod
    async def synthesize_stream(
        self,
        text: str,
        voice_id: Optional[str] = None
    ) -> AsyncIterator[bytes]:
        """
        Stream text-to-speech audio for lower latency.

        Args:
            text: Text to convert to speech
            voice_id: Voice identifier

        Yields:
            Audio chunks as bytes
        """
        pass

    @abstractmethod
    async def get_voices(self) -> List[Dict]:
        """
        Get available voices from the provider.

        Returns:
            List of voice dictionaries with id, name, and metadata
        """
        pass
