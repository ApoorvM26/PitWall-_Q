"""
LLM client for PitWall IQ.

Uses Google Gemini API for fast, high-quality inference.
Provides a clean abstraction for generating chat responses.
"""

from typing import Any
import google.generativeai as genai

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
@cache_resource_singleton
def _get_gemini_model():
    """
    Get or create a Gemini model instance.
    Cached as a singleton for the session.
    
    Returns:
        Gemini GenerativeModel or None if not configured
    """
    api_key = get_llm_api_key()
    if not api_key:
        return None
    
    try:
        # Configure the API
        genai.configure(api_key=api_key)
        
        # Create model with generation config
        generation_config = {
            "temperature": LLM_TEMPERATURE,
            "max_output_tokens": LLM_MAX_TOKENS,
        }
        
        model = genai.GenerativeModel(
            model_name=LLM_MODEL,
            generation_config=generation_config,
        )
        
        return model
    except Exception as e:
        # Don't fail on initialization - fail on actual use
        print(f"Warning: Failed to initialize Gemini model: {e}")
        return None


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
        system_prompt: Optional system prompt (prepended to conversation)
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
            "error": "LLM not configured. Please set the GEMINI_API_KEY environment variable."
        }
    
    gemini_model = _get_gemini_model()
    if not gemini_model:
        return {
            "success": False,
            "content": "",
            "error": "Failed to initialize LLM client."
        }
    
    try:
        # Build the conversation history for Gemini
        # Gemini uses a chat session with history
        chat_history = []
        
        # Add messages to history (skip system messages as they're handled separately)
        for msg in messages[:-1]:  # All except the last user message
            role = msg.get("role", "user")
            content = msg.get("content", "")
            
            if role == "system":
                continue  # Skip system messages in history
            
            # Gemini uses "user" and "model" roles
            gemini_role = "user" if role == "user" else "model"
            chat_history.append({
                "role": gemini_role,
                "parts": [content]
            })
        
        # Get the last user message
        last_message = messages[-1]["content"] if messages else ""
        
        # Prepend system prompt to the user's message
        if system_prompt:
            full_message = f"{system_prompt}\n\nUser question: {last_message}"
        else:
            full_message = last_message
        
        # Start a chat session with history
        chat = gemini_model.start_chat(history=chat_history)
        
        # Send the message
        response = chat.send_message(full_message)
        
        # Extract the response content
        content = response.text
        
        return {
            "success": True,
            "content": content,
            "error": None,
            "model": model,
            "usage": {
                "prompt_tokens": 0,  # Gemini doesn't provide token counts easily
                "completion_tokens": 0,
            }
        }
        
    except Exception as e:
        error_message = str(e)
        
        # Handle common error types
        if "quota" in error_message.lower() or "limit" in error_message.lower():
            error_message = "Rate limit or quota reached. Please wait a moment and try again."
        elif "timeout" in error_message.lower():
            error_message = "Request timed out. Please try again."
        elif "invalid" in error_message.lower() and "api" in error_message.lower():
            error_message = "Invalid API key. Please check your GEMINI_API_KEY."
        elif "safety" in error_message.lower():
            error_message = "Response blocked by safety filters. Please rephrase your question."
        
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
