"""
Twilio Webhook Routes.

Handles incoming webhook requests from Twilio for:
- Incoming calls
- Speech gathering
- Call status updates
- Recording callbacks
"""
import uuid
import structlog
from fastapi import APIRouter, Form, Request, Response, Depends
from fastapi.responses import PlainTextResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import Call, Flow
from app.core.session_manager import get_session_manager
from app.core.flow_executor import get_flow_executor
from app.services.telephony.twilio_handler import get_twilio_handler
from app.services.stt import get_stt
from app.config import settings

logger = structlog.get_logger()

router = APIRouter()


@router.post("/twilio/incoming")
async def handle_incoming_call(
    request: Request,
    CallSid: str = Form(...),
    From: str = Form(...),
    To: str = Form(...),
    CallStatus: str = Form(None),
    db: AsyncSession = Depends(get_db)
):
    """
    Handle incoming call webhook from Twilio.

    This is called when a new call arrives at the Twilio number.
    It initializes the call session and starts the flow.
    """
    logger.info(
        "Incoming call received",
        call_sid=CallSid,
        from_number=From,
        to_number=To,
        status=CallStatus
    )

    try:
        # Find the flow associated with this phone number
        result = await db.execute(
            Flow.__table__.select().where(
                Flow.phone_numbers.contains([To])
            ).where(
                Flow.is_active == True
            )
        )
        flow = result.first()

        if not flow:
            logger.warning("No active flow found for number", to_number=To)
            # Use default flow or return error
            twilio = get_twilio_handler()
            twiml = twilio.create_error_response(
                "This number is not configured. Please contact support."
            )
            return PlainTextResponse(content=twiml, media_type="application/xml")

        # Create session
        session_id = str(uuid.uuid4())
        session_manager = get_session_manager()

        await session_manager.create_session(
            session_id=session_id,
            call_sid=CallSid,
            flow_id=str(flow.id),
            caller_number=From,
            called_number=To
        )

        # Create call record in database
        call = Call(
            call_sid=CallSid,
            session_id=session_id,
            caller_number=From,
            called_number=To,
            flow_id=flow.id,
            status="in_progress"
        )
        db.add(call)
        await db.commit()

        logger.info(
            "Call session created",
            session_id=session_id,
            call_sid=CallSid,
            flow_id=str(flow.id)
        )

        # Start flow execution
        flow_executor = get_flow_executor()
        flow_response = await flow_executor.start_flow(
            flow_definition=flow.definition,
            session_id=session_id
        )

        # Generate TwiML response
        twilio = get_twilio_handler()
        gather_url = f"{settings.webhook_base_url}/webhooks/twilio/gather"

        # Use Say fallback for simplicity (ElevenLabs audio works better via URL)
        twiml = twilio.create_say_response(
            text=flow_response.text,
            gather_url=gather_url,
            timeout=flow_response.gather_config.get("timeout", 10),
            is_final=flow_response.is_final
        )

        logger.info(
            "TwiML response generated",
            session_id=session_id,
            action=flow_response.action
        )

        return PlainTextResponse(content=twiml, media_type="application/xml")

    except Exception as e:
        logger.error(
            "Error handling incoming call",
            call_sid=CallSid,
            error=str(e),
            exc_info=True
        )

        twilio = get_twilio_handler()
        twiml = twilio.create_error_response()
        return PlainTextResponse(content=twiml, media_type="application/xml")


@router.post("/twilio/gather")
async def handle_gather(
    request: Request,
    CallSid: str = Form(...),
    SpeechResult: str = Form(None),
    Confidence: float = Form(None),
    db: AsyncSession = Depends(get_db)
):
    """
    Handle speech gathering webhook from Twilio.

    This is called when the user speaks and Twilio transcribes it.
    It processes the input through NLU and advances the flow.
    """
    logger.info(
        "Gather callback received",
        call_sid=CallSid,
        speech_result=SpeechResult,
        confidence=Confidence
    )

    try:
        # Find session by call SID
        result = await db.execute(
            Call.__table__.select().where(
                Call.call_sid == CallSid
            )
        )
        call = result.first()

        if not call:
            logger.error("Call not found for SID", call_sid=CallSid)
            twilio = get_twilio_handler()
            twiml = twilio.create_error_response("Session not found")
            return PlainTextResponse(content=twiml, media_type="application/xml")

        session_id = call.session_id

        # Check if we have speech result
        if not SpeechResult:
            logger.warning("No speech result (timeout or silence)", call_sid=CallSid)
            # Handle timeout - could retry or use default
            twilio = get_twilio_handler()
            twiml = twilio.create_say_response(
                text="I didn't hear anything. Could you please repeat that?",
                gather_url=f"{settings.webhook_base_url}/webhooks/twilio/gather",
                timeout=10
            )
            return PlainTextResponse(content=twiml, media_type="application/xml")

        # Process user input through flow executor
        flow_executor = get_flow_executor()
        flow_response = await flow_executor.process_input(
            session_id=session_id,
            user_input=SpeechResult
        )

        # Generate TwiML response
        twilio = get_twilio_handler()
        gather_url = f"{settings.webhook_base_url}/webhooks/twilio/gather"

        twiml = twilio.create_say_response(
            text=flow_response.text,
            gather_url=gather_url if not flow_response.is_final else None,
            timeout=flow_response.gather_config.get("timeout", 10),
            is_final=flow_response.is_final
        )

        logger.info(
            "Gather processed",
            session_id=session_id,
            intent=SpeechResult[:100],
            action=flow_response.action
        )

        return PlainTextResponse(content=twiml, media_type="application/xml")

    except Exception as e:
        logger.error(
            "Error handling gather",
            call_sid=CallSid,
            error=str(e),
            exc_info=True
        )

        twilio = get_twilio_handler()
        twiml = twilio.create_error_response()
        return PlainTextResponse(content=twiml, media_type="application/xml")


@router.post("/twilio/status")
async def handle_status_callback(
    request: Request,
    CallSid: str = Form(...),
    CallStatus: str = Form(...),
    CallDuration: int = Form(None),
    db: AsyncSession = Depends(get_db)
):
    """
    Handle call status callback from Twilio.

    This tracks call lifecycle events:
    - queued, ringing, in-progress, completed, busy, failed, no-answer
    """
    logger.info(
        "Call status update",
        call_sid=CallSid,
        status=CallStatus,
        duration=CallDuration
    )

    try:
        # Find call in database
        result = await db.execute(
            Call.__table__.select().where(
                Call.call_sid == CallSid
            )
        )
        call = result.first()

        if call:
            # Update call status
            if CallStatus == "completed":
                call.status = "completed"
                call.duration_seconds = CallDuration
                call.end_call(reason="completed")

                # End session
                session_manager = get_session_manager()
                await session_manager.end_session(
                    call.session_id,
                    reason="completed"
                )

            elif CallStatus in ["failed", "busy", "no-answer"]:
                call.status = "failed"
                call.end_call(reason=CallStatus)

                session_manager = get_session_manager()
                await session_manager.end_session(
                    call.session_id,
                    reason=CallStatus
                )

            await db.commit()

            logger.info(
                "Call status updated in database",
                call_sid=CallSid,
                status=CallStatus
            )

        return {"status": "ok"}

    except Exception as e:
        logger.error(
            "Error handling status callback",
            call_sid=CallSid,
            error=str(e)
        )
        return {"status": "error", "message": str(e)}


@router.post("/twilio/recording")
async def handle_recording_callback(
    request: Request,
    CallSid: str = Form(...),
    RecordingSid: str = Form(...),
    RecordingUrl: str = Form(...),
    RecordingDuration: int = Form(None),
    db: AsyncSession = Depends(get_db)
):
    """
    Handle recording completion callback from Twilio.

    This is called when a call recording is ready.
    """
    logger.info(
        "Recording completed",
        call_sid=CallSid,
        recording_sid=RecordingSid,
        duration=RecordingDuration
    )

    try:
        # Find call in database
        result = await db.execute(
            Call.__table__.select().where(
                Call.call_sid == CallSid
            )
        )
        call = result.first()

        if call:
            # Update call with recording info
            call.recording_url = RecordingUrl
            call.recording_duration = RecordingDuration

            await db.commit()

            logger.info(
                "Recording info saved",
                call_sid=CallSid,
                recording_url=RecordingUrl
            )

        return {"status": "ok"}

    except Exception as e:
        logger.error(
            "Error handling recording callback",
            call_sid=CallSid,
            error=str(e)
        )
        return {"status": "error", "message": str(e)}


@router.get("/twilio/test")
async def test_endpoint():
    """Test endpoint to verify webhooks are accessible."""
    return {
        "status": "ok",
        "message": "Twilio webhooks are configured",
        "webhook_base_url": settings.webhook_base_url
    }
