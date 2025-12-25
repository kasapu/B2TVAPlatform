"""
Flow Executor - Orchestrates call flows.

Executes call flows defined in the visual designer by processing nodes
and managing transitions based on user input and NLU results.

Supported node types (MVP):
- start: Initial greeting
- intent: Intent classification with branching
- response: Play a message
- condition: Conditional branching
- end: End call
"""
import re
import structlog
from typing import Dict, Any, Optional, List
from dataclasses import dataclass
from enum import Enum

from app.core.session_manager import CallSession, SessionManager, get_session_manager
from app.services.nlu import get_nlu, NLUResult
from app.services.tts import get_tts

logger = structlog.get_logger()


class NodeType(str, Enum):
    """Flow node types."""
    START = "start"
    INTENT = "intent"
    RESPONSE = "response"
    CONDITION = "condition"
    END = "end"
    # Future: API_CALL = "apiCall", DATABASE = "database", TRANSFER = "transfer"


@dataclass
class FlowResponse:
    """
    Response from flow execution.

    Attributes:
        audio: TTS audio bytes (if any)
        text: Response text
        action: Action to take (gather, hangup, transfer)
        node_id: Current node ID
        session_id: Session identifier
        gather_config: Configuration for Twilio Gather (timeout, hints, etc.)
        is_final: Whether this ends the call
    """
    audio: Optional[bytes] = None
    text: str = ""
    action: str = "gather"  # gather, hangup, transfer
    node_id: str = ""
    session_id: str = ""
    gather_config: Dict[str, Any] = None
    is_final: bool = False

    def __post_init__(self):
        """Initialize mutable fields."""
        if self.gather_config is None:
            self.gather_config = {
                "timeout": 10,
                "input": "speech",
                "hints": "",
                "language": "en-US"
            }


class FlowExecutor:
    """
    Executes call flows.

    Manages flow execution, node processing, and state transitions
    for conversational AI voice calls.
    """

    def __init__(
        self,
        session_manager: SessionManager = None,
        nlu_service = None,
        tts_service = None
    ):
        """
        Initialize flow executor.

        Args:
            session_manager: Session manager instance
            nlu_service: NLU provider instance
            tts_service: TTS provider instance
        """
        self.session_manager = session_manager or get_session_manager()
        self.nlu = nlu_service or get_nlu()
        self.tts = tts_service or get_tts()
        logger.info("FlowExecutor initialized")

    async def start_flow(
        self,
        flow_definition: Dict,
        session_id: str
    ) -> FlowResponse:
        """
        Start executing a flow from the beginning.

        Args:
            flow_definition: Flow definition with nodes and edges
            session_id: Session identifier

        Returns:
            FlowResponse with initial greeting
        """
        logger.info(
            "Starting flow",
            session_id=session_id,
            flow_name=flow_definition.get("name", "unknown")
        )

        # Get session
        session = await self.session_manager.get_session(session_id)
        if not session:
            raise ValueError(f"Session not found: {session_id}")

        # Find start node
        start_node = self._find_start_node(flow_definition)
        if not start_node:
            raise ValueError("Flow has no start node")

        # Set current node in session
        session.current_node_id = start_node["id"]
        session.context["flow_definition"] = flow_definition
        await self.session_manager.update_session(session)

        # Execute start node
        return await self.execute_node(session, start_node)

    async def process_input(
        self,
        session_id: str,
        user_input: str
    ) -> FlowResponse:
        """
        Process user input and advance the flow.

        Args:
            session_id: Session identifier
            user_input: User speech transcribed to text

        Returns:
            FlowResponse with next action
        """
        logger.info(
            "Processing user input",
            session_id=session_id,
            user_input=user_input
        )

        # Get session
        session = await self.session_manager.get_session(session_id)
        if not session:
            raise ValueError(f"Session not found: {session_id}")

        # Add user input to transcript
        await self.session_manager.add_transcript_entry(
            session_id,
            speaker="user",
            text=user_input
        )

        # Get current node
        flow_definition = session.context.get("flow_definition")
        if not flow_definition:
            raise ValueError("Flow definition not in session context")

        current_node = self._get_node_by_id(
            flow_definition,
            session.current_node_id
        )

        if not current_node:
            raise ValueError(f"Current node not found: {session.current_node_id}")

        # Run NLU to understand user input
        nlu_result = await self._run_nlu(session, current_node, user_input)

        # Save NLU result
        await self.session_manager.add_nlu_result(session_id, nlu_result)

        # Update session context
        session.context["last_input"] = user_input
        session.context["last_intent"] = nlu_result.intent
        session.context["last_confidence"] = nlu_result.confidence

        # Merge entities into session
        for key, value in nlu_result.entities.items():
            await self.session_manager.set_variable(session_id, key, value)

        # Determine next node based on NLU result
        next_node_id = self._resolve_next_node(current_node, nlu_result)
        if not next_node_id:
            logger.warning("No next node found", current_node=current_node["id"])
            return await self._handle_no_match(session)

        # Get next node
        next_node = self._get_node_by_id(flow_definition, next_node_id)
        if not next_node:
            raise ValueError(f"Next node not found: {next_node_id}")

        # Update current node
        session.current_node_id = next_node_id
        await self.session_manager.update_session(session)

        # Execute next node
        return await self.execute_node(session, next_node)

    async def execute_node(
        self,
        session: CallSession,
        node: Dict
    ) -> FlowResponse:
        """
        Execute a single flow node.

        Args:
            session: Call session
            node: Node definition

        Returns:
            FlowResponse
        """
        node_type = NodeType(node.get("type", "start"))

        logger.info(
            "Executing node",
            session_id=session.session_id,
            node_id=node["id"],
            node_type=node_type
        )

        handlers = {
            NodeType.START: self._handle_start,
            NodeType.INTENT: self._handle_intent,
            NodeType.RESPONSE: self._handle_response,
            NodeType.CONDITION: self._handle_condition,
            NodeType.END: self._handle_end,
        }

        handler = handlers.get(node_type)
        if not handler:
            raise ValueError(f"Unsupported node type: {node_type}")

        return await handler(session, node)

    # Node Handlers

    async def _handle_start(
        self,
        session: CallSession,
        node: Dict
    ) -> FlowResponse:
        """Handle start node - play greeting and wait for input."""
        greeting = node.get("data", {}).get("greeting", "Welcome")
        greeting = self._interpolate(greeting, session)

        # Generate TTS audio
        audio = await self.tts.synthesize(greeting)

        # Add to transcript
        await self.session_manager.add_transcript_entry(
            session.session_id,
            speaker="system",
            text=greeting
        )

        return FlowResponse(
            audio=audio,
            text=greeting,
            action="gather",
            node_id=node["id"],
            session_id=session.session_id
        )

    async def _handle_intent(
        self,
        session: CallSession,
        node: Dict
    ) -> FlowResponse:
        """Handle intent node - prompt and wait for intent classification."""
        prompt = node.get("data", {}).get("prompt", "How can I help you?")
        prompt = self._interpolate(prompt, session)

        # Generate TTS audio
        audio = await self.tts.synthesize(prompt)

        # Add to transcript
        await self.session_manager.add_transcript_entry(
            session.session_id,
            speaker="system",
            text=prompt
        )

        # Configure gather with expected intents as hints
        expected_intents = node.get("data", {}).get("expected_intents", [])
        timeout = node.get("data", {}).get("timeout_seconds", 10)

        gather_config = {
            "timeout": timeout,
            "input": "speech",
            "hints": ", ".join(expected_intents) if expected_intents else "",
            "language": "en-US"
        }

        return FlowResponse(
            audio=audio,
            text=prompt,
            action="gather",
            node_id=node["id"],
            session_id=session.session_id,
            gather_config=gather_config
        )

    async def _handle_response(
        self,
        session: CallSession,
        node: Dict
    ) -> FlowResponse:
        """Handle response node - play a message."""
        message = node.get("data", {}).get("message", "")
        message = self._interpolate(message, session)

        # Get voice settings
        voice_settings = node.get("data", {}).get("voice_settings", {})
        voice_id = voice_settings.get("voice_id")

        # Generate TTS audio
        audio = await self.tts.synthesize(
            message,
            voice_id=voice_id
        )

        # Add to transcript
        await self.session_manager.add_transcript_entry(
            session.session_id,
            speaker="system",
            text=message
        )

        # Check if there's a next node (continue conversation)
        # or if this is terminal (end call)
        next_nodes = node.get("next", [])
        if next_nodes:
            # Continue to next node automatically
            flow_definition = session.context.get("flow_definition")
            next_node = self._get_node_by_id(flow_definition, next_nodes[0])

            session.current_node_id = next_nodes[0]
            await self.session_manager.update_session(session)

            # If next node is also a response, chain them
            # Otherwise, wait for input
            if next_node and next_node.get("type") == "response":
                return await self.execute_node(session, next_node)
            else:
                return FlowResponse(
                    audio=audio,
                    text=message,
                    action="gather",
                    node_id=node["id"],
                    session_id=session.session_id
                )
        else:
            # No next node, end call
            return FlowResponse(
                audio=audio,
                text=message,
                action="hangup",
                node_id=node["id"],
                session_id=session.session_id,
                is_final=True
            )

    async def _handle_condition(
        self,
        session: CallSession,
        node: Dict
    ) -> FlowResponse:
        """Handle condition node - evaluate conditions and branch."""
        conditions = node.get("data", {}).get("conditions", [])

        # Evaluate conditions in order
        for condition in conditions:
            field = condition.get("field", "")
            operator = condition.get("operator", "equals")
            value = condition.get("value")
            next_node_id = condition.get("next")

            # Interpolate field to get actual value
            actual_value = self._interpolate(field, session)

            # Evaluate condition
            if self._evaluate_condition(actual_value, operator, value):
                # Condition met, go to next node
                flow_definition = session.context.get("flow_definition")
                next_node = self._get_node_by_id(flow_definition, next_node_id)

                if next_node:
                    session.current_node_id = next_node_id
                    await self.session_manager.update_session(session)
                    return await self.execute_node(session, next_node)

        # No condition met, use default next
        next_nodes = node.get("next", [])
        if next_nodes:
            flow_definition = session.context.get("flow_definition")
            next_node = self._get_node_by_id(flow_definition, next_nodes[0])

            session.current_node_id = next_nodes[0]
            await self.session_manager.update_session(session)
            return await self.execute_node(session, next_node)

        # No path forward
        return await self._handle_no_match(session)

    async def _handle_end(
        self,
        session: CallSession,
        node: Dict
    ) -> FlowResponse:
        """Handle end node - end the call."""
        message = node.get("data", {}).get("message", "Thank you for calling. Goodbye!")
        message = self._interpolate(message, session)

        # Generate TTS audio
        audio = await self.tts.synthesize(message)

        # Add to transcript
        await self.session_manager.add_transcript_entry(
            session.session_id,
            speaker="system",
            text=message
        )

        # End session
        await self.session_manager.end_session(session.session_id, reason="completed")

        return FlowResponse(
            audio=audio,
            text=message,
            action="hangup",
            node_id=node["id"],
            session_id=session.session_id,
            is_final=True
        )

    # Helper Methods

    async def _run_nlu(
        self,
        session: CallSession,
        current_node: Dict,
        user_input: str
    ) -> NLUResult:
        """Run NLU on user input with flow context."""
        flow_definition = session.context.get("flow_definition", {})
        expected_intents = current_node.get("data", {}).get("expected_intents", [])

        flow_context = {
            "flow_name": flow_definition.get("name", "unknown"),
            "current_node": current_node["id"],
            "expected_intents": expected_intents
        }

        # Build conversation history for Claude
        conversation_history = []
        for entry in session.transcript[-5:]:  # Last 5 turns
            role = "user" if entry["speaker"] == "user" else "assistant"
            conversation_history.append({
                "role": role,
                "content": entry["text"]
            })

        nlu_result = await self.nlu.understand(
            text=user_input,
            session_id=session.session_id,
            flow_context=flow_context,
            conversation_history=conversation_history
        )

        return nlu_result

    def _resolve_next_node(
        self,
        node: Dict,
        nlu_result: NLUResult
    ) -> Optional[str]:
        """Determine next node based on NLU result and node branches."""
        branches = node.get("branches", {})

        if branches:
            # Check for intent match
            if nlu_result.intent in branches:
                return branches[nlu_result.intent]

            # Check for no_match branch
            if nlu_result.confidence < 0.5 and "no_match" in branches:
                return branches["no_match"]

            # Check for timeout branch
            if "timeout" in branches:
                return branches["timeout"]

        # Use default next
        next_nodes = node.get("next", [])
        return next_nodes[0] if next_nodes else None

    def _interpolate(self, template: str, session: CallSession) -> str:
        """
        Replace {{variable}} placeholders with values from session.

        Supports:
        - {{variable_name}} - session variables
        - {{context.key}} - session context
        - {{entities.entity_name}} - extracted entities
        """
        pattern = r'\{\{([^}]+)\}\}'

        def replace(match):
            path = match.group(1).strip()

            # Try session variables first
            if "." not in path:
                value = session.variables.get(path)
                if value is not None:
                    return str(value)

            # Try context paths
            if path.startswith("context."):
                key = path[8:]  # Remove "context."
                value = session.context.get(key)
                if value is not None:
                    return str(value)

            # Try entities
            if path.startswith("entities."):
                key = path[9:]  # Remove "entities."
                value = session.variables.get(key)
                if value is not None:
                    return str(value)

            # Return placeholder if not found
            return match.group(0)

        return re.sub(pattern, replace, template)

    def _evaluate_condition(
        self,
        actual_value: Any,
        operator: str,
        expected_value: Any
    ) -> bool:
        """Evaluate a condition."""
        operators = {
            "equals": lambda a, b: str(a) == str(b),
            "not_equals": lambda a, b: str(a) != str(b),
            "contains": lambda a, b: str(b) in str(a),
            "greater_than": lambda a, b: float(a) > float(b),
            "less_than": lambda a, b: float(a) < float(b),
        }

        evaluator = operators.get(operator)
        if not evaluator:
            return False

        try:
            return evaluator(actual_value, expected_value)
        except Exception:
            return False

    def _find_start_node(self, flow_definition: Dict) -> Optional[Dict]:
        """Find the start node in flow definition."""
        nodes = flow_definition.get("nodes", [])
        for node in nodes:
            if node.get("type") == "start":
                return node
        return None

    def _get_node_by_id(
        self,
        flow_definition: Dict,
        node_id: str
    ) -> Optional[Dict]:
        """Get a node by ID from flow definition."""
        nodes = flow_definition.get("nodes", [])
        for node in nodes:
            if node.get("id") == node_id:
                return node
        return None

    async def _handle_no_match(self, session: CallSession) -> FlowResponse:
        """Handle case where no next node is found."""
        message = "I'm sorry, I didn't understand that. Let me transfer you to someone who can help."

        audio = await self.tts.synthesize(message)

        await self.session_manager.add_transcript_entry(
            session.session_id,
            speaker="system",
            text=message
        )

        await self.session_manager.end_session(session.session_id, reason="no_match")

        return FlowResponse(
            audio=audio,
            text=message,
            action="hangup",
            node_id="",
            session_id=session.session_id,
            is_final=True
        )


# Global flow executor instance
_flow_executor: Optional[FlowExecutor] = None


def get_flow_executor() -> FlowExecutor:
    """
    Get or create the global flow executor instance.

    Returns:
        FlowExecutor instance
    """
    global _flow_executor

    if _flow_executor is None:
        _flow_executor = FlowExecutor()

    return _flow_executor
