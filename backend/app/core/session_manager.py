"""
Call Session Manager.

Manages call session state using Redis for persistence between
Twilio webhook calls. Each call session tracks:
- Current flow and node position
- Conversation context and variables
- Transcript history
- NLU results
"""
import json
import structlog
from datetime import datetime
from typing import Dict, Any, Optional
from dataclasses import dataclass, asdict
import redis.asyncio as redis

from app.config import settings
from app.services.nlu.base import NLUResult

logger = structlog.get_logger()


@dataclass
class CallSession:
    """
    Call session state.

    Stores all information needed to maintain conversation state
    across multiple Twilio webhook calls.
    """
    session_id: str
    call_sid: str
    flow_id: str
    caller_number: str
    called_number: str
    current_node_id: Optional[str] = None
    context: Dict[str, Any] = None
    variables: Dict[str, Any] = None
    transcript: list = None
    nlu_results: list = None
    status: str = "active"
    start_time: str = None

    def __post_init__(self):
        """Initialize mutable fields."""
        if self.context is None:
            self.context = {}
        if self.variables is None:
            self.variables = {}
        if self.transcript is None:
            self.transcript = []
        if self.nlu_results is None:
            self.nlu_results = []
        if self.start_time is None:
            self.start_time = datetime.utcnow().isoformat()

    def to_dict(self) -> Dict:
        """Convert session to dictionary."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict) -> 'CallSession':
        """Create session from dictionary."""
        return cls(**data)


class SessionManager:
    """
    Manages call sessions using Redis.

    Handles session creation, retrieval, updates, and cleanup.
    Sessions are automatically expired after a configurable TTL.
    """

    def __init__(self, redis_url: str = None, ttl: int = None):
        """
        Initialize session manager.

        Args:
            redis_url: Redis connection URL
            ttl: Session time-to-live in seconds (default: 3600)
        """
        self.redis_url = redis_url or settings.redis_url
        self.ttl = ttl or settings.session_ttl
        self.redis_client: Optional[redis.Redis] = None
        logger.info(
            "SessionManager initialized",
            redis_url=self.redis_url,
            ttl=self.ttl
        )

    async def connect(self):
        """Connect to Redis."""
        if self.redis_client is None:
            self.redis_client = await redis.from_url(
                self.redis_url,
                encoding="utf-8",
                decode_responses=True
            )
            logger.info("Connected to Redis")

    async def disconnect(self):
        """Disconnect from Redis."""
        if self.redis_client:
            await self.redis_client.close()
            self.redis_client = None
            logger.info("Disconnected from Redis")

    def _get_key(self, session_id: str) -> str:
        """Get Redis key for session."""
        return f"session:{session_id}"

    async def create_session(
        self,
        session_id: str,
        call_sid: str,
        flow_id: str,
        caller_number: str,
        called_number: str
    ) -> CallSession:
        """
        Create a new call session.

        Args:
            session_id: Unique session identifier
            call_sid: Twilio call SID
            flow_id: Flow ID to execute
            caller_number: Caller phone number
            called_number: Called phone number

        Returns:
            Created CallSession
        """
        await self.connect()

        session = CallSession(
            session_id=session_id,
            call_sid=call_sid,
            flow_id=flow_id,
            caller_number=caller_number,
            called_number=called_number
        )

        await self._persist_session(session)

        logger.info(
            "Session created",
            session_id=session_id,
            call_sid=call_sid,
            flow_id=flow_id
        )

        return session

    async def get_session(self, session_id: str) -> Optional[CallSession]:
        """
        Get session by ID.

        Args:
            session_id: Session identifier

        Returns:
            CallSession if found, None otherwise
        """
        await self.connect()

        key = self._get_key(session_id)
        data = await self.redis_client.get(key)

        if not data:
            logger.warning("Session not found", session_id=session_id)
            return None

        session_dict = json.loads(data)
        session = CallSession.from_dict(session_dict)

        logger.debug("Session retrieved", session_id=session_id)

        return session

    async def update_session(self, session: CallSession):
        """
        Update session state.

        Args:
            session: CallSession to update
        """
        await self._persist_session(session)

        logger.debug(
            "Session updated",
            session_id=session.session_id,
            current_node=session.current_node_id
        )

    async def _persist_session(self, session: CallSession):
        """Persist session to Redis with TTL."""
        await self.connect()

        key = self._get_key(session.session_id)
        data = json.dumps(session.to_dict())

        await self.redis_client.setex(
            key,
            self.ttl,
            data
        )

    async def add_transcript_entry(
        self,
        session_id: str,
        speaker: str,
        text: str,
        timestamp: datetime = None
    ):
        """
        Add entry to call transcript.

        Args:
            session_id: Session identifier
            speaker: "user" or "system"
            text: Transcript text
            timestamp: Entry timestamp (defaults to now)
        """
        session = await self.get_session(session_id)
        if not session:
            logger.error(
                "Cannot add transcript: session not found",
                session_id=session_id
            )
            return

        entry = {
            "speaker": speaker,
            "text": text,
            "timestamp": (timestamp or datetime.utcnow()).isoformat()
        }

        session.transcript.append(entry)
        await self.update_session(session)

        logger.debug(
            "Transcript entry added",
            session_id=session_id,
            speaker=speaker,
            text_preview=text[:100]
        )

    async def add_nlu_result(
        self,
        session_id: str,
        nlu_result: NLUResult
    ):
        """
        Add NLU result to session.

        Args:
            session_id: Session identifier
            nlu_result: NLU processing result
        """
        session = await self.get_session(session_id)
        if not session:
            logger.error(
                "Cannot add NLU result: session not found",
                session_id=session_id
            )
            return

        result_dict = {
            "intent": nlu_result.intent,
            "confidence": nlu_result.confidence,
            "entities": nlu_result.entities,
            "timestamp": datetime.utcnow().isoformat()
        }

        session.nlu_results.append(result_dict)
        await self.update_session(session)

        logger.debug(
            "NLU result added",
            session_id=session_id,
            intent=nlu_result.intent,
            confidence=nlu_result.confidence
        )

    async def set_variable(
        self,
        session_id: str,
        key: str,
        value: Any
    ):
        """
        Set a session variable.

        Args:
            session_id: Session identifier
            key: Variable name
            value: Variable value
        """
        session = await self.get_session(session_id)
        if not session:
            logger.error(
                "Cannot set variable: session not found",
                session_id=session_id
            )
            return

        session.variables[key] = value
        await self.update_session(session)

        logger.debug(
            "Variable set",
            session_id=session_id,
            key=key
        )

    async def get_variable(
        self,
        session_id: str,
        key: str,
        default: Any = None
    ) -> Any:
        """
        Get a session variable.

        Args:
            session_id: Session identifier
            key: Variable name
            default: Default value if not found

        Returns:
            Variable value or default
        """
        session = await self.get_session(session_id)
        if not session:
            return default

        return session.variables.get(key, default)

    async def end_session(
        self,
        session_id: str,
        reason: str = "completed"
    ):
        """
        End a session and mark it for cleanup.

        Args:
            session_id: Session identifier
            reason: End reason (completed, failed, timeout, etc.)
        """
        session = await self.get_session(session_id)
        if not session:
            logger.warning(
                "Cannot end session: not found",
                session_id=session_id
            )
            return

        session.status = "ended"
        session.context["end_reason"] = reason
        session.context["end_time"] = datetime.utcnow().isoformat()

        await self.update_session(session)

        logger.info(
            "Session ended",
            session_id=session_id,
            reason=reason,
            duration_seconds=self._calculate_duration(session)
        )

    def _calculate_duration(self, session: CallSession) -> int:
        """Calculate session duration in seconds."""
        try:
            start = datetime.fromisoformat(session.start_time)
            end_time_str = session.context.get("end_time")
            if end_time_str:
                end = datetime.fromisoformat(end_time_str)
                return int((end - start).total_seconds())
        except Exception:
            pass
        return 0

    async def delete_session(self, session_id: str):
        """
        Delete a session from Redis.

        Args:
            session_id: Session identifier
        """
        await self.connect()

        key = self._get_key(session_id)
        await self.redis_client.delete(key)

        logger.info("Session deleted", session_id=session_id)


# Global session manager instance
_session_manager: Optional[SessionManager] = None


def get_session_manager() -> SessionManager:
    """
    Get or create the global session manager instance.

    Returns:
        SessionManager instance
    """
    global _session_manager

    if _session_manager is None:
        _session_manager = SessionManager()

    return _session_manager
