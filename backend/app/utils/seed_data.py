"""
Seed data for sample flows.

Creates example flows for testing and demonstration.
"""
import asyncio
import structlog
from sqlalchemy import select
from app.database import AsyncSessionLocal
from app.models import Flow, Intent

logger = structlog.get_logger()


SAMPLE_FLOWS = [
    {
        "name": "Simple Greeting Flow",
        "description": "Basic greeting flow for testing",
        "version": "1.0",
        "definition": {
            "nodes": [
                {
                    "id": "start_1",
                    "type": "start",
                    "position": {"x": 100, "y": 100},
                    "data": {
                        "greeting": "Thank you for calling B2T Platform. How can I help you today?"
                    },
                    "next": ["intent_1"]
                },
                {
                    "id": "intent_1",
                    "type": "intent",
                    "position": {"x": 100, "y": 200},
                    "data": {
                        "expected_intents": ["greeting", "help", "goodbye"],
                        "timeout_seconds": 10
                    },
                    "branches": {
                        "greeting": "response_greeting",
                        "help": "response_help",
                        "goodbye": "end_1",
                        "no_match": "response_clarify"
                    }
                },
                {
                    "id": "response_greeting",
                    "type": "response",
                    "position": {"x": 100, "y": 300},
                    "data": {
                        "message": "Hello! I'm here to assist you. What would you like help with?"
                    },
                    "next": ["intent_1"]
                },
                {
                    "id": "response_help",
                    "type": "response",
                    "position": {"x": 250, "y": 300},
                    "data": {
                        "message": "I can help you with various tasks. Just let me know what you need!"
                    },
                    "next": ["intent_1"]
                },
                {
                    "id": "response_clarify",
                    "type": "response",
                    "position": {"x": 400, "y": 300},
                    "data": {
                        "message": "I'm sorry, I didn't quite understand that. Could you please rephrase?"
                    },
                    "next": ["intent_1"]
                },
                {
                    "id": "end_1",
                    "type": "end",
                    "position": {"x": 550, "y": 300},
                    "data": {
                        "message": "Thank you for calling. Have a great day!"
                    }
                }
            ],
            "edges": [
                {"source": "start_1", "target": "intent_1"},
                {"source": "intent_1", "target": "response_greeting", "label": "greeting"},
                {"source": "intent_1", "target": "response_help", "label": "help"},
                {"source": "intent_1", "target": "end_1", "label": "goodbye"},
                {"source": "response_greeting", "target": "intent_1"},
                {"source": "response_help", "target": "intent_1"}
            ]
        },
        "phone_numbers": [],
        "is_active": True,
        "is_published": False
    },
    {
        "name": "Customer Support Flow",
        "description": "Basic customer support with account lookup",
        "version": "1.0",
        "definition": {
            "nodes": [
                {
                    "id": "start_1",
                    "type": "start",
                    "position": {"x": 100, "y": 100},
                    "data": {
                        "greeting": "Welcome to Customer Support. Please tell me what you need help with today."
                    },
                    "next": ["intent_1"]
                },
                {
                    "id": "intent_1",
                    "type": "intent",
                    "position": {"x": 100, "y": 200},
                    "data": {
                        "expected_intents": ["account_info", "billing", "technical_support", "cancel"],
                        "timeout_seconds": 10
                    },
                    "branches": {
                        "account_info": "response_account",
                        "billing": "response_billing",
                        "technical_support": "response_tech",
                        "cancel": "end_cancel",
                        "no_match": "response_clarify"
                    }
                },
                {
                    "id": "response_account",
                    "type": "response",
                    "position": {"x": 100, "y": 300},
                    "data": {
                        "message": "I can help you with your account information. What specifically would you like to know?"
                    },
                    "next": ["end_transferred"]
                },
                {
                    "id": "response_billing",
                    "type": "response",
                    "position": {"x": 250, "y": 300},
                    "data": {
                        "message": "I'll help you with your billing inquiry. Let me connect you to our billing department."
                    },
                    "next": ["end_transferred"]
                },
                {
                    "id": "response_tech",
                    "type": "response",
                    "position": {"x": 400, "y": 300},
                    "data": {
                        "message": "I understand you need technical support. Let me transfer you to our technical team."
                    },
                    "next": ["end_transferred"]
                },
                {
                    "id": "response_clarify",
                    "type": "response",
                    "position": {"x": 550, "y": 200},
                    "data": {
                        "message": "I didn't quite catch that. Are you calling about your account, billing, or technical support?"
                    },
                    "next": ["intent_1"]
                },
                {
                    "id": "end_cancel",
                    "type": "end",
                    "position": {"x": 700, "y": 200},
                    "data": {
                        "message": "No problem. If you need help in the future, feel free to call back. Goodbye!"
                    }
                },
                {
                    "id": "end_transferred",
                    "type": "end",
                    "position": {"x": 550, "y": 400},
                    "data": {
                        "message": "Thank you for calling. Have a great day!"
                    }
                }
            ],
            "edges": [
                {"source": "start_1", "target": "intent_1"},
                {"source": "intent_1", "target": "response_account", "label": "account_info"},
                {"source": "intent_1", "target": "response_billing", "label": "billing"},
                {"source": "intent_1", "target": "response_tech", "label": "technical_support"},
                {"source": "intent_1", "target": "end_cancel", "label": "cancel"},
                {"source": "response_account", "target": "end_transferred"},
                {"source": "response_billing", "target": "end_transferred"},
                {"source": "response_tech", "target": "end_transferred"}
            ]
        },
        "phone_numbers": [],
        "is_active": True,
        "is_published": False
    },
    {
        "name": "Appointment Scheduling Flow",
        "description": "Flow for scheduling appointments",
        "version": "1.0",
        "definition": {
            "nodes": [
                {
                    "id": "start_1",
                    "type": "start",
                    "position": {"x": 100, "y": 100},
                    "data": {
                        "greeting": "Welcome to Appointment Scheduling. Would you like to schedule a new appointment or modify an existing one?"
                    },
                    "next": ["intent_1"]
                },
                {
                    "id": "intent_1",
                    "type": "intent",
                    "position": {"x": 100, "y": 200},
                    "data": {
                        "expected_intents": ["schedule_new", "modify_existing", "cancel_appointment"],
                        "timeout_seconds": 10
                    },
                    "branches": {
                        "schedule_new": "response_schedule",
                        "modify_existing": "response_modify",
                        "cancel_appointment": "response_cancel",
                        "no_match": "response_clarify"
                    }
                },
                {
                    "id": "response_schedule",
                    "type": "response",
                    "position": {"x": 100, "y": 300},
                    "data": {
                        "message": "Great! I'll help you schedule a new appointment. What type of appointment do you need?"
                    },
                    "next": ["end_1"]
                },
                {
                    "id": "response_modify",
                    "type": "response",
                    "position": {"x": 250, "y": 300},
                    "data": {
                        "message": "I can help you modify your appointment. Please provide your confirmation number."
                    },
                    "next": ["end_1"]
                },
                {
                    "id": "response_cancel",
                    "type": "response",
                    "position": {"x": 400, "y": 300},
                    "data": {
                        "message": "I can help you cancel your appointment. Please provide your confirmation number."
                    },
                    "next": ["end_1"]
                },
                {
                    "id": "response_clarify",
                    "type": "response",
                    "position": {"x": 550, "y": 200},
                    "data": {
                        "message": "I didn't understand. Would you like to schedule a new appointment or modify an existing one?"
                    },
                    "next": ["intent_1"]
                },
                {
                    "id": "end_1",
                    "type": "end",
                    "position": {"x": 400, "y": 400},
                    "data": {
                        "message": "Thank you for using our appointment system. We'll send you a confirmation. Goodbye!"
                    }
                }
            ],
            "edges": [
                {"source": "start_1", "target": "intent_1"},
                {"source": "intent_1", "target": "response_schedule", "label": "schedule_new"},
                {"source": "intent_1", "target": "response_modify", "label": "modify_existing"},
                {"source": "intent_1", "target": "response_cancel", "label": "cancel_appointment"},
                {"source": "response_schedule", "target": "end_1"},
                {"source": "response_modify", "target": "end_1"},
                {"source": "response_cancel", "target": "end_1"}
            ]
        },
        "phone_numbers": [],
        "is_active": True,
        "is_published": False
    }
]


SAMPLE_INTENTS = [
    {
        "name": "greeting",
        "description": "User is greeting",
        "category": "general",
        "utterances": [
            "hello",
            "hi",
            "hey",
            "good morning",
            "good afternoon",
            "good evening",
            "greetings"
        ],
        "entities": []
    },
    {
        "name": "goodbye",
        "description": "User wants to end conversation",
        "category": "general",
        "utterances": [
            "goodbye",
            "bye",
            "see you",
            "have a good day",
            "thanks bye",
            "that's all"
        ],
        "entities": []
    },
    {
        "name": "help",
        "description": "User needs assistance",
        "category": "general",
        "utterances": [
            "I need help",
            "can you help me",
            "help please",
            "I have a question",
            "assistance needed"
        ],
        "entities": []
    },
    {
        "name": "confirm",
        "description": "User confirms or agrees",
        "category": "general",
        "utterances": [
            "yes",
            "yeah",
            "sure",
            "okay",
            "correct",
            "that's right",
            "absolutely"
        ],
        "entities": []
    },
    {
        "name": "deny",
        "description": "User denies or disagrees",
        "category": "general",
        "utterances": [
            "no",
            "nope",
            "not really",
            "I don't think so",
            "incorrect",
            "that's wrong"
        ],
        "entities": []
    }
]


async def seed_database():
    """Seed the database with sample flows and intents."""
    logger.info("Starting database seeding")

    async with AsyncSessionLocal() as session:
        try:
            # Check if flows already exist
            result = await session.execute(select(Flow))
            existing_flows = result.scalars().all()

            if existing_flows:
                logger.info("Flows already exist, skipping seed", count=len(existing_flows))
            else:
                # Create sample flows
                for flow_data in SAMPLE_FLOWS:
                    flow = Flow(**flow_data)
                    session.add(flow)
                    logger.info("Created flow", name=flow.name)

            # Check if intents already exist
            result = await session.execute(select(Intent))
            existing_intents = result.scalars().all()

            if existing_intents:
                logger.info("Intents already exist, skipping seed", count=len(existing_intents))
            else:
                # Create sample intents
                for intent_data in SAMPLE_INTENTS:
                    intent = Intent(**intent_data)
                    session.add(intent)
                    logger.info("Created intent", name=intent.name)

            await session.commit()
            logger.info("Database seeding completed successfully")

        except Exception as e:
            logger.error("Error seeding database", error=str(e))
            await session.rollback()
            raise


if __name__ == "__main__":
    # Run seeding
    asyncio.run(seed_database())
