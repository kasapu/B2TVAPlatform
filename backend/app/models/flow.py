"""
Flow model for storing call flow definitions.
"""
import uuid
from sqlalchemy import Column, String, Text, Boolean
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship

from app.models.base import BaseModel


class Flow(BaseModel):
    """
    Call flow definition.

    A flow defines the conversation structure with nodes and edges.
    Nodes represent actions (start, intent, response, condition, end, etc.)
    and edges represent transitions between nodes.

    Flow definition schema:
    {
        "nodes": [
            {
                "id": "start_1",
                "type": "start",
                "position": {"x": 100, "y": 100},
                "data": {...},
                "next": ["intent_1"]
            }
        ],
        "edges": [
            {"source": "start_1", "target": "intent_1"}
        ]
    }
    """

    __tablename__ = "flows"

    # Primary key
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    # Flow metadata
    name = Column(String(100), nullable=False, index=True)
    description = Column(Text, nullable=True)
    version = Column(String(20), default="1.0", nullable=False)

    # Flow definition (nodes and edges)
    # This is a JSONB column containing the complete flow structure
    definition = Column(JSONB, nullable=False, default=dict)

    # Phone numbers associated with this flow
    # phone_numbers: ["<+15551234567>", "+15559876543"]
    phone_numbers = Column(JSONB, default=list, nullable=False)

    # Status
    is_active = Column(Boolean, default=True, nullable=False, index=True)
    is_published = Column(Boolean, default=False, nullable=False, index=True)

    # Relationships
    calls = relationship("Call", back_populates="flow")

    def __repr__(self):
        return f"<Flow(id={self.id}, name={self.name}, version={self.version})>"

    def get_start_node(self):
        """Get the start node from the flow definition."""
        if not self.definition or "nodes" not in self.definition:
            return None

        for node in self.definition.get("nodes", []):
            if node.get("type") == "start":
                return node

        return None

    def get_node_by_id(self, node_id: str):
        """Get a specific node by ID."""
        if not self.definition or "nodes" not in self.definition:
            return None

        for node in self.definition.get("nodes", []):
            if node.get("id") == node_id:
                return node

        return None

    def add_phone_number(self, phone_number: str):
        """Add a phone number to this flow."""
        if self.phone_numbers is None:
            self.phone_numbers = []

        if phone_number not in self.phone_numbers:
            self.phone_numbers.append(phone_number)

    def remove_phone_number(self, phone_number: str):
        """Remove a phone number from this flow."""
        if self.phone_numbers and phone_number in self.phone_numbers:
            self.phone_numbers.remove(phone_number)

    def publish(self):
        """Publish the flow."""
        self.is_published = True
        self.is_active = True

    def unpublish(self):
        """Unpublish the flow."""
        self.is_published = False

    def activate(self):
        """Activate the flow."""
        self.is_active = True

    def deactivate(self):
        """Deactivate the flow."""
        self.is_active = False
