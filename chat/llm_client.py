"""
LLM client for PitWall IQ.

Uses Groq's hosted LLM API for fast inference.
Provides a clean abstraction for generating chat responses.
"""

from typing import Any
from groq import Groq
import os

from core.config import (
    get_llm_api_key,
    is_llm_configured,
    LLM_MODEL,
    LLM_MAX_TOKENS,
    LLM_TEMPERATURE,
    LLM_TIMEOUT,
    F1_SYSTEM_PROMPT,
)
from core.cache import cache_resource_singleton


class LLMClientError(Exception):
    """Custom exception for LLM client errors."""
    pass


@cache_resource_singleton
def _get_groq_client() -> Groq | None:
    """
    Get or create a Groq client instance.
    Cached as a singleton for the session.
    
    Returns:
        Groq client or None if not configured
    """
    api_key = get_llm_api_key()
    if not api_key:
        return None
    
    return Groq(api_key=api_key)


def generate_response(
    messages: list[dict[str, str]],
    system_prompt: str | None = None,
    model: str = LLM_MODEL,
    max_tokens: int = LLM_MAX_TOKENS,
    temperature: float = LLM_TEMPERATURE,
) -> dict:
    """
    Generate a response from the LLM.
    
    Args:
        messages: List of message dicts with 'role' and 'content' keys
                  Roles can be 'system', 'user', or 'assistant'
        system_prompt: Optional system prompt (prepended to messages)
        model: Model name to use
        max_tokens: Maximum tokens in response
        temperature: Sampling temperature (0.0-2.0)
        
    Returns:
        Dict with 'success', 'content', and 'error' keys
    """
    if not is_llm_configured():
        return {
            "success": False,
            "content": "",
            "error": "LLM not configured. Please set the GROQ_API_KEY environment variable."
        }
    
    client = _get_groq_client()
    if not client:
        return {
            "success": False,
            "content": "",
            "error": "Failed to initialize LLM client."
        }
    
    try:
        # Build messages list with optional system prompt
        full_messages = []
        
        if system_prompt:
            full_messages.append({"role": "system", "content": system_prompt})
        
        # Add user messages
        for msg in messages:
            full_messages.append({
                "role": msg.get("role", "user"),
                "content": msg.get("content", "")
            })
        
        # Make the API call
        response = client.chat.completions.create(
            model=model,
            messages=full_messages,
            max_tokens=max_tokens,
            temperature=temperature,
            timeout=LLM_TIMEOUT,
        )
        
        # Extract the response content
        content = response.choices[0].message.content
        
        return {
            "success": True,
            "content": content,
            "error": None,
            "model": model,
            "usage": {
                "prompt_tokens": response.usage.prompt_tokens if response.usage else 0,
                "completion_tokens": response.usage.completion_tokens if response.usage else 0,
            }
        }
        
    except Exception as e:
        error_message = str(e)
        
        # Handle common error types
        if "rate_limit" in error_message.lower():
            error_message = "Rate limit reached. Please wait a moment and try again."
        elif "timeout" in error_message.lower():
            error_message = "Request timed out. Please try again."
        elif "invalid_api_key" in error_message.lower() or "authentication" in error_message.lower():
            error_message = "Invalid API key. Please check your GROQ_API_KEY."
        
        return {
            "success": False,
            "content": "",
            "error": f"LLM Error: {error_message}"
        }


def generate_f1_response(
    user_message: str,
    conversation_history: list[dict[str, str]] | None = None,
) -> dict:
    """
    Generate an F1-focused response using the F1 system prompt.
    
    Args:
        user_message: The user's question or message
        conversation_history: Optional previous messages in the conversation
        
    Returns:
        Dict with 'success', 'content', and 'error' keys
    """
    messages = []
    
    # Add conversation history if provided
    if conversation_history:
        messages.extend(conversation_history)
    
    # Add the new user message
    messages.append({"role": "user", "content": user_message})
    
    return generate_response(
        messages=messages,
        system_prompt=F1_SYSTEM_PROMPT,
    )


def check_llm_health() -> dict:
    """
    Check if the LLM service is available and working.
    
    Returns:
        Dict with 'available', 'model', and 'error' keys
    """
    if not is_llm_configured():
        return {
            "available": False,
            "model": None,
            "error": "API key not configured"
        }
    
    # Try a simple ping
    result = generate_response(
        messages=[{"role": "user", "content": "Hello"}],
        max_tokens=10,
    )
    
    if result["success"]:
        return {
            "available": True,
            "model": LLM_MODEL,
            "error": None
        }
    else:
        return {
            "available": False,
            "model": LLM_MODEL,
            "error": result.get("error", "Unknown error")
        }

