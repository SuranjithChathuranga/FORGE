
"""OpenAI LLM provider for FORGE."""

import os

from crewai import LLM
from dotenv import load_dotenv

DEFAULT_MODEL = "openai/gpt-4o-mini"


def create_llm() -> LLM:
    """Create the configured OpenAI language model."""

    # Load local environment variables without overwriting existing ones.
    load_dotenv(override=False)

    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        raise RuntimeError(
            "OPENAI_API_KEY is missing. Configure it in the project .env file."
        )

    model = os.getenv("FORGE_LLM_MODEL", DEFAULT_MODEL)

    return LLM(
        model=model,
        api_key=api_key,
        temperature=0.2,
        max_tokens=4000,
        timeout=120,
    )
