"""
Text-to-Speech (TTS) service providers.
"""
from app.services.tts.base import TTSProvider
from app.services.tts.elevenlabs import ElevenLabsTTS
from app.services.tts.factory import TTSFactory, get_tts

__all__ = [
    "TTSProvider",
    "ElevenLabsTTS",
    "TTSFactory",
    "get_tts",
]
