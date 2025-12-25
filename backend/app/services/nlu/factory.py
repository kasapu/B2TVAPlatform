"""
NLU Provider Factory.

Allows creating NLU providers based on configuration.
"""
import structlog
from typing import Optional

from app.services.nlu.base import NLUProvider
from app.services.nlu.claude_nlu import ClaudeNLU
from app.config import settings

logger = structlog.get_logger()


class NLUFactory:
    """Factory for creating NLU provider instances."""

    @staticmethod
    def create(provider: Optional[str] = None) -> NLUProvider:
        """
        Create an NLU provider based on configuration.

        Args:
            provider: Provider name (claude, dialogflow, rasa)
                     If None, uses settings.nlu_provider

        Returns:
            NLUProvider instance

        Raises:
            ValueError: If provider is not supported
        """
        provider = provider or settings.nlu_provider

        providers = {
            "claude": lambda: ClaudeNLU(
                api_key=settings.anthropic_api_key,
                model="claude-sonnet-4-20250514"
            ),
            # Add other providers here as needed
            # "dialogflow": lambda: DialogflowNLU(api_key=settings.dialogflow_api_key),
            # "rasa": lambda: RasaNLU(url=settings.rasa_url),
        }

        if provider not in providers:
            raise ValueError(
                f"Unsupported NLU provider: {provider}. "
                f"Supported providers: {list(providers.keys())}"
            )

        logger.info("Creating NLU provider", provider=provider)
        return providers[provider]()


# Global NLU instance (lazy initialized)
_nlu_instance: Optional[NLUProvider] = None


def get_nlu() -> NLUProvider:
    """
    Get or create the global NLU provider instance.

    Returns:
        NLUProvider instance
    """
    global _nlu_instance

    if _nlu_instance is None:
        _nlu_instance = NLUFactory.create()

    return _nlu_instance
