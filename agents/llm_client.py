"""
Google Gemini LLM client helper for VidyaSetu AI.

Features:
- Dynamic API key and model lookup so `.env` edits apply cleanly
- Structured Pydantic output support (`with_structured_output`) for Supervisor routing
- Transparent `(result, error_reason)` return values so failures are surfaced cleanly
"""

from __future__ import annotations

from typing import Optional, Type, TypeVar

from pydantic import BaseModel

from config.settings import get_gemini_api_key, get_gemini_model
from rag.vector_store import has_configured_gemini_key

T = TypeVar("T", bound=BaseModel)


def get_gemini_llm(temperature: float = 0.1):
    """Return a configured ChatGoogleGenerativeAI instance, or None if unavailable."""
    if not has_configured_gemini_key():
        return None
    try:
        from langchain_google_genai import ChatGoogleGenerativeAI

        return ChatGoogleGenerativeAI(
            model=get_gemini_model(),
            google_api_key=get_gemini_api_key(),
            temperature=temperature,
            timeout=15,
            max_retries=1,
        )
    except Exception:
        return None


def invoke_gemini_text(
    system_prompt: str, user_prompt: str
) -> tuple[Optional[str], Optional[str]]:
    """
    Safely invoke Gemini with system + user prompts.
    Returns (text, error_reason). If successful, error_reason is None.
    """
    if not has_configured_gemini_key():
        return None, "GEMINI_API_KEY is not configured in .env."

    llm = get_gemini_llm()
    if llm is None:
        return None, "Could not initialize ChatGoogleGenerativeAI client."

    try:
        from langchain_core.messages import HumanMessage, SystemMessage

        response = llm.invoke(
            [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt),
            ]
        )
        content = getattr(response, "content", None)
        if isinstance(content, list):
            parts = [
                str(item.get("text", item)) if isinstance(item, dict) else str(item)
                for item in content
            ]
            text = "\n".join(parts).strip()
        else:
            text = str(content).strip() if content else ""
        return (text or None), (None if text else "Gemini returned an empty response.")
    except Exception as exc:
        return None, f"Gemini API fallback ({type(exc).__name__}): {str(exc)[:180]}"


def invoke_gemini_structured(
    schema_cls: Type[T],
    system_prompt: str,
    user_prompt: str,
) -> tuple[Optional[T], Optional[str]]:
    """
    Invoke Gemini with Pydantic structured output enforcement.
    Used by the Supervisor node for reliable intent & entity routing.
    """
    if not has_configured_gemini_key():
        return None, "GEMINI_API_KEY is not configured in .env."

    llm = get_gemini_llm(temperature=0.0)
    if llm is None:
        return None, "Could not initialize ChatGoogleGenerativeAI client."

    try:
        from langchain_core.messages import HumanMessage, SystemMessage

        structured_llm = llm.with_structured_output(schema_cls)
        result = structured_llm.invoke(
            [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt),
            ]
        )
        if isinstance(result, schema_cls):
            return result, None
        return schema_cls.model_validate(result), None
    except Exception as exc:
        return None, f"Structured routing fallback ({type(exc).__name__}): {str(exc)[:160]}"
