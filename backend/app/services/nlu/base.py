"""
Abstract base class for Natural Language Understanding (NLU) providers.
"""
from abc import ABC, abstractmethod
from typing import Dict, List, Optional
from dataclasses import dataclass


@dataclass
class NLUResult:
    """
    Result of NLU processing.

    Attributes:
        intent: Detected intent name
        confidence: Confidence score (0.0 to 1.0)
        entities: Extracted entities as key-value pairs
        raw_text: Original user input text
        clarification_needed: Whether the input needs clarification
        suggested_response: Optional suggested response
    """
    intent: str
    confidence: float
    entities: Dict[str, any]
    raw_text: str
    clarification_needed: bool = False
    suggested_response: Optional[str] = None

    def is_confident(self, threshold: float = 0.7) -> bool:
        """Check if confidence is above threshold."""
        return self.confidence >= threshold


class NLUProvider(ABC):
    """Abstract NLU provider interface."""

    @abstractmethod
    async def understand(
        self,
        text: str,
        session_id: str,
        flow_context: Optional[Dict] = None,
        conversation_history: Optional[List[Dict]] = None
    ) -> NLUResult:
        """
        Understand user input and extract intent and entities.

        Args:
            text: User input text
            session_id: Unique session identifier
            flow_context: Context from the current flow (expected intents, current node, etc.)
            conversation_history: Previous conversation turns

        Returns:
            NLUResult with intent, confidence, and entities
        """
        pass

    async def train(self, training_data: Dict) -> bool:
        """
        Train or retrain the NLU model (optional).

        Args:
            training_data: Training data in provider-specific format

        Returns:
            True if training succeeded
        """
        return False
