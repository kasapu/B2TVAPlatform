"""
Pydantic schemas for Flow API.
"""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
import uuid


class FlowCreate(BaseModel):
    """Schema for creating a new flow."""
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None
    version: str = Field(default="1.0", max_length=20)
    definition: Dict[str, Any] = Field(default_factory=dict)
    phone_numbers: List[str] = Field(default_factory=list)


class FlowUpdate(BaseModel):
    """Schema for updating a flow."""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = None
    version: Optional[str] = Field(None, max_length=20)
    definition: Optional[Dict[str, Any]] = None
    phone_numbers: Optional[List[str]] = None
    is_active: Optional[bool] = None


class FlowResponse(BaseModel):
    """Schema for flow response."""
    id: uuid.UUID
    name: str
    description: Optional[str]
    version: str
    definition: Dict[str, Any]
    phone_numbers: List[str]
    is_active: bool
    is_published: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class FlowListResponse(BaseModel):
    """Schema for list of flows."""
    flows: List[FlowResponse]
    total: int
    page: int
    limit: int
