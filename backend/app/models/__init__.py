"""
Database models for B2T Voice Platform.
"""
from app.models.base import BaseModel
from app.models.call import Call
from app.models.flow import Flow
from app.models.intent import Intent, TrainingData

__all__ = [
    "BaseModel",
    "Call",
    "Flow",
    "Intent",
    "TrainingData",
]
