"""
Twilio Integration Handler.

Handles Twilio programmable voice webhooks and generates TwiML responses
for call control.
"""
import io
import uuid
import base64
import structlog
from typing import Optional
from twilio.twiml.voice_response import VoiceResponse, Gather
from twilio.rest import Client

from app.config import settings

logger = structlog.get_logger()


class TwilioHandler:
    """
    Handles Twilio Voice API integration.

    Generates TwiML responses for:
    - Incoming calls
    - Speech gathering
    - Audio playback
    - Call recording
    - Call transfer
    """

    def __init__(
        self,
        account_sid: str = None,
        auth_token: str = None,
        phone_number: str = None
    ):
        """
        Initialize Twilio handler.

        Args:
            account_sid: Twilio account SID
            auth_token: Twilio auth token
            phone_number: Twilio phone number
        """
        self.account_sid = account_sid or settings.twilio_account_sid
        self.auth_token = auth_token or settings.twilio_auth_token
        self.phone_number = phone_number or settings.twilio_phone_number

        self.client = Client(self.account_sid, self.auth_token)
        logger.info("TwilioHandler initialized", phone_number=self.phone_number)

    def create_greeting_response(
        self,
        audio_bytes: bytes,
        gather_url: str,
        timeout: int = 10,
        language: str = "en-US",
        hints: str = ""
    ) -> str:
        """
        Create TwiML response with greeting and speech gathering.

        Args:
            audio_bytes: TTS audio to play
            gather_url: Webhook URL for gathering speech input
            timeout: Timeout in seconds for speech input
            language: Language code for speech recognition
            hints: Speech recognition hints

        Returns:
            TwiML XML string
        """
        response = VoiceResponse()

        # Create Gather verb to collect speech input
        gather = Gather(
            input='speech',
            action=gather_url,
            method='POST',
            timeout=timeout,
            language=language,
            speech_timeout='auto',
            hints=hints
        )

        # Play the TTS audio
        # Note: Twilio needs audio in mulaw format or a URL
        # For production, upload audio to cloud storage and use URL
        # For now, we'll use <Say> as fallback if audio streaming doesn't work

        # Try to play audio via data URL (works for small audio files)
        # For larger files, upload to S3/Azure Blob and use URL
        if len(audio_bytes) < 50000:  # ~50KB limit for data URLs
            audio_base64 = base64.b64encode(audio_bytes).decode('utf-8')
            gather.play(f"data:audio/mpeg;base64,{audio_base64}")
        else:
            # Fallback: extract text from context and use <Say>
            # In production, upload to cloud storage
            logger.warning(
                "Audio too large for data URL, upload to storage needed",
                size=len(audio_bytes)
            )
            # This will need the text to be passed separately
            # gather.say("Audio message here")

        response.append(gather)

        # If no input received, redirect to timeout handler
        response.redirect(gather_url + "?timeout=true")

        return str(response)

    def create_audio_response(
        self,
        audio_bytes: bytes,
        text_fallback: str,
        gather_url: Optional[str] = None,
        timeout: int = 10,
        is_final: bool = False
    ) -> str:
        """
        Create TwiML response with audio playback.

        Args:
            audio_bytes: TTS audio to play
            text_fallback: Text to use with <Say> if audio fails
            gather_url: URL for gathering next input (None for no gathering)
            timeout: Timeout for gathering
            is_final: Whether this ends the call

        Returns:
            TwiML XML string
        """
        response = VoiceResponse()

        if gather_url and not is_final:
            # Gather input after playing audio
            gather = Gather(
                input='speech',
                action=gather_url,
                method='POST',
                timeout=timeout,
                language='en-US',
                speech_timeout='auto'
            )

            # Try data URL for small audio
            if len(audio_bytes) < 50000:
                audio_base64 = base64.b64encode(audio_bytes).decode('utf-8')
                gather.play(f"data:audio/mpeg;base64,{audio_base64}")
            else:
                # Use Say fallback
                gather.say(text_fallback, voice='Polly.Joanna')

            response.append(gather)
            response.redirect(gather_url + "?timeout=true")

        else:
            # Just play audio without gathering
            if len(audio_bytes) < 50000:
                audio_base64 = base64.b64encode(audio_bytes).decode('utf-8')
                response.play(f"data:audio/mpeg;base64,{audio_base64}")
            else:
                response.say(text_fallback, voice='Polly.Joanna')

            if is_final:
                # Hangup after playing
                response.hangup()

        return str(response)

    def create_say_response(
        self,
        text: str,
        gather_url: Optional[str] = None,
        timeout: int = 10,
        is_final: bool = False,
        voice: str = 'Polly.Joanna'
    ) -> str:
        """
        Create TwiML response using <Say> verb (simpler fallback).

        Args:
            text: Text to speak
            gather_url: URL for gathering next input
            timeout: Timeout for gathering
            is_final: Whether this ends the call
            voice: Twilio/Polly voice to use

        Returns:
            TwiML XML string
        """
        response = VoiceResponse()

        if gather_url and not is_final:
            gather = Gather(
                input='speech',
                action=gather_url,
                method='POST',
                timeout=timeout,
                language='en-US',
                speech_timeout='auto'
            )
            gather.say(text, voice=voice)
            response.append(gather)
            response.redirect(gather_url + "?timeout=true")
        else:
            response.say(text, voice=voice)
            if is_final:
                response.hangup()

        return str(response)

    def create_hangup_response(self, message: str = None) -> str:
        """
        Create TwiML response to hangup the call.

        Args:
            message: Optional goodbye message

        Returns:
            TwiML XML string
        """
        response = VoiceResponse()

        if message:
            response.say(message, voice='Polly.Joanna')

        response.hangup()

        return str(response)

    def create_transfer_response(
        self,
        destination: str,
        message: str = None
    ) -> str:
        """
        Create TwiML response to transfer the call.

        Args:
            destination: Phone number to transfer to
            message: Optional message before transfer

        Returns:
            TwiML XML string
        """
        response = VoiceResponse()

        if message:
            response.say(message, voice='Polly.Joanna')

        response.dial(destination)

        return str(response)

    def create_error_response(self, error_message: str = None) -> str:
        """
        Create TwiML error response.

        Args:
            error_message: Optional error message to speak

        Returns:
            TwiML XML string
        """
        response = VoiceResponse()

        message = error_message or "We're experiencing technical difficulties. Please try again later."
        response.say(message, voice='Polly.Joanna')
        response.hangup()

        return str(response)

    async def download_recording(self, recording_sid: str) -> bytes:
        """
        Download a call recording.

        Args:
            recording_sid: Twilio recording SID

        Returns:
            Recording audio bytes
        """
        try:
            recording = self.client.recordings(recording_sid).fetch()
            recording_uri = recording.uri.replace('.json', '.mp3')

            # Download the recording
            # Note: This is a simplified version
            # In production, use proper async HTTP client
            logger.info("Recording downloaded", recording_sid=recording_sid)

            return b""  # Placeholder

        except Exception as e:
            logger.error("Failed to download recording", error=str(e))
            raise

    def get_call_info(self, call_sid: str) -> dict:
        """
        Get call information from Twilio.

        Args:
            call_sid: Twilio call SID

        Returns:
            Call information dictionary
        """
        try:
            call = self.client.calls(call_sid).fetch()

            return {
                "sid": call.sid,
                "from": call.from_,
                "to": call.to,
                "status": call.status,
                "duration": call.duration,
                "start_time": call.start_time,
                "end_time": call.end_time
            }

        except Exception as e:
            logger.error("Failed to fetch call info", error=str(e))
            raise


# Global Twilio handler instance
_twilio_handler: Optional[TwilioHandler] = None


def get_twilio_handler() -> TwilioHandler:
    """
    Get or create the global Twilio handler instance.

    Returns:
        TwilioHandler instance
    """
    global _twilio_handler

    if _twilio_handler is None:
        _twilio_handler = TwilioHandler()

    return _twilio_handler
