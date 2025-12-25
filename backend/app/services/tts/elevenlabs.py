"""
ElevenLabs Text-to-Speech implementation.
"""
import structlog
from typing import AsyncIterator, Optional, Dict, List
import httpx

from app.services.tts.base import TTSProvider

logger = structlog.get_logger()


class ElevenLabsTTS(TTSProvider):
    """ElevenLabs API implementation for text-to-speech."""

    BASE_URL = "https://api.elevenlabs.io/v1"

    def __init__(
        self,
        api_key: str,
        default_voice_id: str = "21m00Tcm4TlvDq8ikWAM"  # Rachel
    ):
        """
        Initialize ElevenLabs TTS provider.

        Args:
            api_key: ElevenLabs API key
            default_voice_id: Default voice ID to use
        """
        self.api_key = api_key
        self.default_voice_id = default_voice_id
        self.client = httpx.AsyncClient(
            headers={
                "xi-api-key": api_key,
                "Content-Type": "application/json"
            },
            timeout=30.0
        )
        logger.info(
            "ElevenLabsTTS initialized",
            default_voice_id=default_voice_id
        )

    async def synthesize(
        self,
        text: str,
        voice_id: Optional[str] = None,
        model_id: Optional[str] = None,
        voice_settings: Optional[Dict] = None
    ) -> bytes:
        """
        Convert text to speech using ElevenLabs API.

        Args:
            text: Text to convert to speech
            voice_id: Voice identifier (defaults to Rachel)
            model_id: Model identifier (defaults to eleven_turbo_v2)
            voice_settings: Voice settings (stability, similarity_boost, etc.)

        Returns:
            MP3 audio bytes
        """
        try:
            voice_id = voice_id or self.default_voice_id
            model_id = model_id or "eleven_turbo_v2"

            # Default voice settings optimized for conversational AI
            default_settings = {
                "stability": 0.5,
                "similarity_boost": 0.75,
                "style": 0.0,
                "use_speaker_boost": True
            }

            settings = {**default_settings, **(voice_settings or {})}

            payload = {
                "text": text,
                "model_id": model_id,
                "voice_settings": settings
            }

            logger.info(
                "Synthesizing speech",
                voice_id=voice_id,
                model_id=model_id,
                text_length=len(text),
                text_preview=text[:100]
            )

            response = await self.client.post(
                f"{self.BASE_URL}/text-to-speech/{voice_id}",
                json=payload
            )
            response.raise_for_status()

            audio_bytes = response.content

            logger.info(
                "Speech synthesis completed",
                audio_size=len(audio_bytes),
                voice_id=voice_id
            )

            return audio_bytes

        except httpx.HTTPStatusError as e:
            logger.error(
                "ElevenLabs API error",
                status_code=e.response.status_code,
                error=str(e),
                response_text=e.response.text
            )
            raise
        except Exception as e:
            logger.error(
                "Speech synthesis failed",
                error=str(e),
                text_length=len(text)
            )
            raise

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
        try:
            voice_id = voice_id or self.default_voice_id

            payload = {
                "text": text,
                "model_id": "eleven_turbo_v2",
                "voice_settings": {
                    "stability": 0.5,
                    "similarity_boost": 0.75,
                    "style": 0.0,
                    "use_speaker_boost": True
                }
            }

            logger.info(
                "Streaming speech synthesis",
                voice_id=voice_id,
                text_length=len(text)
            )

            async with self.client.stream(
                "POST",
                f"{self.BASE_URL}/text-to-speech/{voice_id}/stream",
                json=payload
            ) as response:
                response.raise_for_status()

                async for chunk in response.aiter_bytes():
                    if chunk:
                        yield chunk

            logger.info(
                "Streaming synthesis completed",
                voice_id=voice_id
            )

        except Exception as e:
            logger.error(
                "Streaming synthesis failed",
                error=str(e),
                voice_id=voice_id
            )
            raise

    async def get_voices(self) -> List[Dict]:
        """
        Get available voices from ElevenLabs.

        Returns:
            List of voice dictionaries with id, name, category, etc.
        """
        try:
            logger.info("Fetching available voices")

            response = await self.client.get(f"{self.BASE_URL}/voices")
            response.raise_for_status()

            data = response.json()
            voices = data.get("voices", [])

            # Format voice information
            formatted_voices = [
                {
                    "id": voice.get("voice_id"),
                    "name": voice.get("name"),
                    "category": voice.get("category"),
                    "description": voice.get("description"),
                    "labels": voice.get("labels", {}),
                    "preview_url": voice.get("preview_url")
                }
                for voice in voices
            ]

            logger.info(
                "Voices fetched successfully",
                count=len(formatted_voices)
            )

            return formatted_voices

        except Exception as e:
            logger.error("Failed to fetch voices", error=str(e))
            raise

    async def close(self):
        """Close the HTTP client."""
        await self.client.aclose()
