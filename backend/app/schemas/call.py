"""
Pydantic schemas for Call API.
"""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
import uuid


class TranscriptEntry(BaseModel):
    """Schema for a transcript entry."""
    speaker: str  # "user" or "system"
    text: str
    timestamp: str


class NLUResultSchema(BaseModel):
    """Schema for NLU result."""
    intent: str
    confidence: float
    entities: Dict[str, Any]
    timestamp: str


class CallResponse(BaseModel):
    """Schema for call response."""
    id: uuid.UUID
    call_sid: str
    session_id: str
    caller_number: str
    called_number: str
    flow_id: Optional[uuid.UUID]
    start_time: datetime
    end_time: Optional[datetime]
    duration_seconds: Optional[int]
    status: str
    end_reason: Optional[str]
    transcript: List[Dict[str, Any]]
    nlu_results: List[Dict[str, Any]]
    context: Dict[str, Any]
    recording_url: Optional[str]
    recording_duration: Optional[int]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class CallListResponse(BaseModel):
    """Schema for list of calls."""
    calls: List[CallResponse]
    total: int
    page: int
    limit: int


class CallDetailResponse(BaseModel):
    """Schema for detailed call view."""
    call: CallResponse
    flow_name: Optional[str] = None
    transcript: List[TranscriptEntry]
    nlu_results: List[NLUResultSchema]


class CallFilterParams(BaseModel):
    """Schema for call filtering parameters."""
    search: Optional[str] = None
    status: Optional[str] = None
    flow_id: Optional[uuid.UUID] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    page: int = Field(default=1, ge=1)
    limit: int = Field(default=20, ge=1, le=100)
