"""
Intent model for NLU training data.
"""
import uuid
from sqlalchemy import Column, String, Text, Boolean, Float, DateTime
from sqlalchemy.dialects.postgresql import UUID, JSONB
from datetime import datetime

from app.models.base import BaseModel


class Intent(BaseModel):
    """
    Intent definition with training utterances.

    Stores intent definitions and example utterances for training
    the custom NLU model. Each intent can have multiple example
    utterances and associated entity types.
    """

    __tablename__ = "intents"

    # Primary key
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    # Intent metadata
    name = Column(String(100), nullable=False, unique=True, index=True)
    description = Column(Text, nullable=True)
    category = Column(String(50), nullable=True, index=True)  # e.g., "utility", "banking", "support"

    # Training data
    # utterances: ["my power is out", "I have no electricity", ...]
    utterances = Column(JSONB, default=list, nullable=False)

    # entities: ["address", "account_number", "date"]
    entities = Column(JSONB, default=list, nullable=False)

    # Model metrics (populated after training)
    accuracy = Column(Float, nullable=True)
    last_trained = Column(DateTime, nullable=True)

    # Status
    is_active = Column(Boolean, default=True, nullable=False, index=True)

    def __repr__(self):
        return f"<Intent(id={self.id}, name={self.name}, utterances={len(self.utterances or [])})>"

    def add_utterance(self, utterance: str):
        """Add a training utterance."""
        if self.utterances is None:
            self.utterances = []

        # Avoid duplicates
        if utterance.lower() not in [u.lower() for u in self.utterances]:
            self.utterances.append(utterance)

    def remove_utterance(self, utterance: str):
        """Remove a training utterance."""
        if self.utterances and utterance in self.utterances:
            self.utterances.remove(utterance)

    def add_entity(self, entity_type: str):
        """Add an entity type."""
        if self.entities is None:
            self.entities = []

        if entity_type not in self.entities:
            self.entities.append(entity_type)

    def remove_entity(self, entity_type: str):
        """Remove an entity type."""
        if self.entities and entity_type in self.entities:
            self.entities.remove(entity_type)

    def update_training_metrics(self, accuracy: float):
        """Update training metrics."""
        self.accuracy = accuracy
        self.last_trained = datetime.utcnow()


class TrainingData(BaseModel):
    """
    Individual training data entry.

    Stores individual utterances with their intent and entity annotations.
    Used for custom NLU training.
    """

    __tablename__ = "training_data"

    # Primary key
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    # Intent reference
    intent_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    intent_name = Column(String(100), nullable=False, index=True)

    # Training utterance
    utterance = Column(Text, nullable=False)

    # Annotated entities
    # entities: {"address": "123 Main St", "date": "tomorrow"}
    entities = Column(JSONB, default=dict, nullable=False)

    # Source of training data
    source = Column(String(50), default="manual", nullable=False)  # "manual", "uploaded", "call_log"

    # Validation status
    is_validated = Column(Boolean, default=False, nullable=False, index=True)

    def __repr__(self):
        return f"<TrainingData(id={self.id}, intent={self.intent_name}, utterance={self.utterance[:50]})>"
