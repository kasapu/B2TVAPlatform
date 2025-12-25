"""
Claude-based Natural Language Understanding implementation.

For MVP, this uses Claude directly without custom training.
Future versions will add hybrid approach with custom models.
"""
import json
import structlog
from typing import Dict, List, Optional
from anthropic import AsyncAnthropic

from app.services.nlu.base import NLUProvider, NLUResult

logger = structlog.get_logger()


class ClaudeNLU(NLUProvider):
    """
    Claude API implementation for natural language understanding.

    Uses Claude to:
    1. Classify user intent from expected intents
    2. Extract entities from user input
    3. Determine if clarification is needed
    4. Provide high-quality understanding with conversation context
    """

    def __init__(
        self,
        api_key: str,
        model: str = "claude-sonnet-4-20250514"
    ):
        """
        Initialize Claude NLU provider.

        Args:
            api_key: Anthropic API key
            model: Claude model to use
        """
        self.client = AsyncAnthropic(api_key=api_key)
        self.model = model
        self.max_tokens = 500
        logger.info("ClaudeNLU initialized", model=model)

    async def understand(
        self,
        text: str,
        session_id: str,
        flow_context: Optional[Dict] = None,
        conversation_history: Optional[List[Dict]] = None
    ) -> NLUResult:
        """
        Understand user input using Claude.

        Args:
            text: User input text
            session_id: Unique session identifier
            flow_context: Context from the current flow
            conversation_history: Previous conversation turns

        Returns:
            NLUResult with intent, confidence, and entities
        """
        try:
            # Build context from flow
            flow_name = flow_context.get("flow_name", "unknown") if flow_context else "unknown"
            current_node = flow_context.get("current_node", "start") if flow_context else "start"
            expected_intents = flow_context.get("expected_intents", []) if flow_context else []

            # Build system prompt with flow context
            system_prompt = self._build_system_prompt(
                flow_name,
                current_node,
                expected_intents
            )

            # Build conversation history for Claude
            messages = []
            if conversation_history:
                messages.extend(conversation_history[-5:])  # Last 5 turns for context

            # Add current user input
            messages.append({
                "role": "user",
                "content": text
            })

            logger.info(
                "Processing NLU request",
                session_id=session_id,
                text=text,
                expected_intents=expected_intents,
                context_turns=len(messages)
            )

            # Call Claude API
            response = await self.client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                system=system_prompt,
                messages=messages
            )

            # Parse Claude's response
            result_text = response.content[0].text
            result_data = json.loads(result_text)

            # Create NLUResult
            nlu_result = NLUResult(
                intent=result_data.get("intent", "unknown"),
                confidence=result_data.get("confidence", 0.0),
                entities=result_data.get("entities", {}),
                raw_text=text,
                clarification_needed=result_data.get("clarification_needed", False),
                suggested_response=result_data.get("suggested_response")
            )

            logger.info(
                "NLU processing completed",
                session_id=session_id,
                intent=nlu_result.intent,
                confidence=nlu_result.confidence,
                entities_count=len(nlu_result.entities)
            )

            return nlu_result

        except json.JSONDecodeError as e:
            logger.error(
                "Failed to parse Claude NLU response",
                session_id=session_id,
                error=str(e),
                response=result_text if 'result_text' in locals() else None
            )
            # Return unknown intent with low confidence
            return NLUResult(
                intent="unknown",
                confidence=0.0,
                entities={},
                raw_text=text,
                clarification_needed=True
            )

        except Exception as e:
            logger.error(
                "NLU processing failed",
                session_id=session_id,
                error=str(e),
                text=text
            )
            raise

    def _build_system_prompt(
        self,
        flow_name: str,
        current_node: str,
        expected_intents: List[str]
    ) -> str:
        """
        Build system prompt for Claude based on flow context.

        Args:
            flow_name: Name of the current flow
            current_node: Current node ID in the flow
            expected_intents: List of expected intent names

        Returns:
            System prompt string
        """
        intent_list = ", ".join(expected_intents) if expected_intents else "any intent"

        prompt = f"""You are an NLU (Natural Language Understanding) engine for a conversational AI voice platform.

Current Context:
- Flow: {flow_name}
- Current Node: {current_node}
- Expected Intents: {intent_list}

Your task is to analyze the user's utterance and return a JSON object with the following structure:

{{
    "intent": "intent_name",
    "confidence": 0.0-1.0,
    "entities": {{
        "entity_name": "entity_value"
    }},
    "clarification_needed": true/false,
    "suggested_response": "optional response if clarification needed"
}}

Rules:
1. If expected_intents is provided, choose the most likely intent from that list, or "unknown" if none match
2. If no expected_intents, infer the most likely intent from common categories:
   - greeting: User is greeting or saying hello
   - help: User needs assistance or information
   - confirm: User is confirming (yes, sure, okay)
   - deny: User is denying (no, nope, not really)
   - goodbye: User wants to end the conversation
   - unknown: Cannot determine intent

3. Confidence should be:
   - 0.9-1.0: Very clear intent
   - 0.7-0.9: Likely intent
   - 0.5-0.7: Possible intent (may need clarification)
   - < 0.5: Unclear (set clarification_needed=true)

4. Extract entities like:
   - phone_number: Phone numbers
   - account_number: Account/ID numbers
   - date: Dates and times
   - address: Physical addresses
   - name: Person names
   - amount: Currency amounts

5. Set clarification_needed=true if:
   - Confidence is below 0.5
   - User input is ambiguous
   - Multiple intents are equally likely

6. Return ONLY valid JSON, no additional text or explanation.

Examples:

User: "my power is out"
{{
    "intent": "report_outage",
    "confidence": 0.95,
    "entities": {{}},
    "clarification_needed": false
}}

User: "hello"
{{
    "intent": "greeting",
    "confidence": 1.0,
    "entities": {{}},
    "clarification_needed": false
}}

User: "yes"
{{
    "intent": "confirm",
    "confidence": 0.9,
    "entities": {{}},
    "clarification_needed": false
}}

User: "hmm maybe"
{{
    "intent": "unknown",
    "confidence": 0.3,
    "entities": {{}},
    "clarification_needed": true,
    "suggested_response": "I didn't quite catch that. Could you please clarify?"
}}
"""
        return prompt
