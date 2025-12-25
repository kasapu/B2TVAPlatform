"""
OpenAI Whisper Speech-to-Text implementation.
"""
import io
import structlog
from typing import AsyncIterator, Optional
from openai import AsyncOpenAI

from app.services.stt.base import STTProvider

logger = structlog.get_logger()


class WhisperSTT(STTProvider):
    """OpenAI Whisper API implementation for speech-to-text."""

    def __init__(self, api_key: str, model: str = "whisper-1"):
        """
        Initialize Whisper STT provider.

        Args:
            api_key: OpenAI API key
            model: Whisper model to use (whisper-1)
        """
        self.client = AsyncOpenAI(api_key=api_key)
        self.model = model
        logger.info("WhisperSTT initialized", model=model)

    async def transcribe(
        self,
        audio_data: bytes,
        language: str = "en-US",
        audio_format: str = "wav"
    ) -> str:
        """
        Transcribe audio using OpenAI Whisper API.

        Args:
            audio_data: Raw audio bytes
            language: Language code (e.g., "en-US")
            audio_format: Audio format (wav, mp3, mulaw, etc.)

        Returns:
            Transcribed text
        """
        try:
            # Convert language code to ISO 639-1 (e.g., "en-US" -> "en")
            lang_code = language.split("-")[0] if "-" in language else language

            # Create a file-like object from audio bytes
            audio_file = io.BytesIO(audio_data)
            audio_file.name = f"audio.{audio_format}"

            # Call Whisper API
            logger.info(
                "Transcribing audio",
                model=self.model,
                language=lang_code,
                audio_size=len(audio_data)
            )

            transcript = await self.client.audio.transcriptions.create(
                model=self.model,
                file=audio_file,
                language=lang_code,
                response_format="text"
            )

            result = transcript if isinstance(transcript, str) else transcript.text

            logger.info(
                "Transcription completed",
                text_length=len(result),
                preview=result[:100]
            )

            return result.strip()

        except Exception as e:
            logger.error(
                "Whisper transcription failed",
                error=str(e),
                audio_size=len(audio_data)
            )
            raise

    async def transcribe_stream(
        self,
        audio_stream: AsyncIterator[bytes],
        language: str = "en-US"
    ) -> AsyncIterator[str]:
        """
        Stream transcription (not supported by OpenAI Whisper API).

        For streaming, consider using Deepgram or AssemblyAI.
        This implementation collects all chunks and transcribes at once.

        Args:
            audio_stream: Async iterator of audio chunks
            language: Language code

        Yields:
            Transcribed text
        """
        # Collect all audio chunks
        audio_chunks = []
        async for chunk in audio_stream:
            audio_chunks.append(chunk)

        # Concatenate and transcribe
        audio_data = b"".join(audio_chunks)
        result = await self.transcribe(audio_data, language)
        yield result

    async def detect_language(self, audio_data: bytes) -> Optional[str]:
        """
        Detect language from audio using Whisper.

        Args:
            audio_data: Raw audio bytes

        Returns:
            Detected language code (e.g., "en")
        """
        try:
            audio_file = io.BytesIO(audio_data)
            audio_file.name = "audio.wav"

            # Use Whisper without language parameter to auto-detect
            transcript = await self.client.audio.transcriptions.create(
                model=self.model,
                file=audio_file,
                response_format="verbose_json"
            )

            detected_language = transcript.language if hasattr(transcript, 'language') else None

            logger.info("Language detected", language=detected_language)

            return detected_language

        except Exception as e:
            logger.error("Language detection failed", error=str(e))
            return None
