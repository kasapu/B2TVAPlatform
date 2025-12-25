"""
Abstract base class for Speech-to-Text (STT) providers.

This allows swapping between different STT providers (Whisper, Deepgram, etc.)
without changing the core application logic.
"""
from abc import ABC, abstractmethod
from typing import AsyncIterator, Optional


class STTProvider(ABC):
    """Abstract Speech-to-Text provider interface."""

    @abstractmethod
    async def transcribe(
        self,
        audio_data: bytes,
        language: str = "en-US",
        audio_format: str = "wav"
    ) -> str:
        """
        Transcribe audio to text.

        Args:
            audio_data: Raw audio bytes
            language: Language code (e.g., "en-US", "es-ES")
            audio_format: Audio format (wav, mp3, mulaw, etc.)

        Returns:
            Transcribed text
        """
        pass

    @abstractmethod
    async def transcribe_stream(
        self,
        audio_stream: AsyncIterator[bytes],
        language: str = "en-US"
    ) -> AsyncIterator[str]:
        """
        Real-time streaming transcription.

        Args:
            audio_stream: Async iterator of audio chunks
            language: Language code

        Yields:
            Transcribed text chunks
        """
        pass

    async def detect_language(self, audio_data: bytes) -> Optional[str]:
        """
        Detect language from audio (optional feature).

        Args:
            audio_data: Raw audio bytes

        Returns:
            Detected language code or None
        """
        return None
