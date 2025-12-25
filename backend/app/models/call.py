"""
Call model for storing call metadata, transcripts, and analytics.
"""
import uuid
from sqlalchemy import Column, String, Integer, Text, ForeignKey, DateTime
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from datetime import datetime

from app.models.base import BaseModel


class Call(BaseModel):
    """
    Call record with complete conversation history.

    Stores all information about a phone call including:
    - Call metadata (SID, numbers, duration)
    - Full transcript of conversation
    - NLU results for each turn
    - Session context and variables
    - Recording information
    """

    __tablename__ = "calls"

    # Primary key
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    # Twilio identifiers
    call_sid = Column(String(64), unique=True, index=True, nullable=False)
    session_id = Column(String(64), unique=True, index=True, nullable=False)

    # Call metadata
    caller_number = Column(String(20), nullable=False, index=True)
    called_number = Column(String(20), nullable=False)
    flow_id = Column(UUID(as_uuid=True), ForeignKey("flows.id"), nullable=True)

    # Timing information
    start_time = Column(DateTime, default=datetime.utcnow, nullable=False)
    end_time = Column(DateTime, nullable=True)
    duration_seconds = Column(Integer, nullable=True)

    # Status tracking
    # Status: in_progress, completed, transferred, failed, timeout
    status = Column(String(20), default="in_progress", nullable=False, index=True)
    end_reason = Column(String(50), nullable=True)

    # Conversation data
    # transcript: [{speaker: "user"|"system", text: str, timestamp: str}]
    transcript = Column(JSONB, default=list, nullable=False)

    # nlu_results: [{intent: str, confidence: float, entities: dict, timestamp: str}]
    nlu_results = Column(JSONB, default=list, nullable=False)

    # context: session variables and state
    context = Column(JSONB, default=dict, nullable=False)

    # Recording information
    recording_url = Column(Text, nullable=True)
    recording_duration = Column(Integer, nullable=True)

    # Relationships
    flow = relationship("Flow", back_populates="calls")

    def __repr__(self):
        return f"<Call(id={self.id}, call_sid={self.call_sid}, status={self.status})>"

    def add_transcript_entry(self, speaker: str, text: str, timestamp: datetime = None):
        """Add an entry to the transcript."""
        if self.transcript is None:
            self.transcript = []

        entry = {
            "speaker": speaker,  # "user" or "system"
            "text": text,
            "timestamp": (timestamp or datetime.utcnow()).isoformat()
        }
        self.transcript.append(entry)

    def add_nlu_result(self, intent: str, confidence: float, entities: dict = None, timestamp: datetime = None):
        """Add an NLU result."""
        if self.nlu_results is None:
            self.nlu_results = []

        result = {
            "intent": intent,
            "confidence": confidence,
            "entities": entities or {},
            "timestamp": (timestamp or datetime.utcnow()).isoformat()
        }
        self.nlu_results.append(result)

    def update_context(self, key: str, value):
        """Update a context variable."""
        if self.context is None:
            self.context = {}

        self.context[key] = value

    def end_call(self, reason: str = "completed"):
        """End the call and update metadata."""
        self.end_time = datetime.utcnow()
        self.status = reason
        self.end_reason = reason

        if self.start_time:
            self.duration_seconds = int(
                (self.end_time - self.start_time).total_seconds()
            )
