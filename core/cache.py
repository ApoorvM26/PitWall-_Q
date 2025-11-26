"""
Caching utilities for PitWall IQ.

Provides thin wrappers around Streamlit's caching mechanisms.
All caching is in-memory/ephemeral - no file I/O.
"""

import streamlit as st
from typing import TypeVar, Callable, Any
from functools import wraps

from core.config import (
    CACHE_TTL_STANDINGS,
    CACHE_TTL_RACE_RESULTS,
    CACHE_TTL_TELEMETRY,
    CACHE_TTL_NEWS,
    CACHE_TTL_FUN_FACTS,
    CACHE_TTL_RECORDS,
)

T = TypeVar('T')


def cache_standings(func: Callable[..., T]) -> Callable[..., T]:
    """
    Cache decorator for standings data.
    TTL: 30 minutes
    """
    return st.cache_data(ttl=CACHE_TTL_STANDINGS, show_spinner=False)(func)


def cache_race_results(func: Callable[..., T]) -> Callable[..., T]:
    """
    Cache decorator for race results data.
    TTL: 30 minutes
    """
    return st.cache_data(ttl=CACHE_TTL_RACE_RESULTS, show_spinner=False)(func)


def cache_telemetry(func: Callable[..., T]) -> Callable[..., T]:
    """
    Cache decorator for telemetry data.
    TTL: 30 minutes
    """
    return st.cache_data(ttl=CACHE_TTL_TELEMETRY, show_spinner=False)(func)


def cache_news(func: Callable[..., T]) -> Callable[..., T]:
    """
    Cache decorator for news data.
    TTL: 15 minutes
    """
    return st.cache_data(ttl=CACHE_TTL_NEWS, show_spinner=False)(func)


def cache_fun_facts(func: Callable[..., T]) -> Callable[..., T]:
    """
    Cache decorator for fun facts data.
    TTL: 2 hours
    """
    return st.cache_data(ttl=CACHE_TTL_FUN_FACTS, show_spinner=False)(func)


def cache_records(func: Callable[..., T]) -> Callable[..., T]:
    """
    Cache decorator for historical records data.
    TTL: 4 hours
    """
    return st.cache_data(ttl=CACHE_TTL_RECORDS, show_spinner=False)(func)


def cache_resource_singleton(func: Callable[..., T]) -> Callable[..., T]:
    """
    Cache decorator for singleton resources (e.g., API clients).
    No TTL - persists for the session.
    """
    return st.cache_resource(show_spinner=False)(func)


def get_session_state(key: str, default: Any = None) -> Any:
    """
    Get a value from session state with a default.
    
    Args:
        key: The session state key
        default: Default value if key doesn't exist
        
    Returns:
        The stored value or default
    """
    if key not in st.session_state:
        st.session_state[key] = default
    return st.session_state[key]


def set_session_state(key: str, value: Any) -> None:
    """
    Set a value in session state.
    
    Args:
        key: The session state key
        value: The value to store
    """
    st.session_state[key] = value


def append_to_session_list(key: str, value: Any) -> None:
    """
    Append a value to a list in session state.
    Creates the list if it doesn't exist.
    
    Args:
        key: The session state key for the list
        value: The value to append
    """
    if key not in st.session_state:
        st.session_state[key] = []
    st.session_state[key].append(value)


def clear_session_key(key: str) -> None:
    """
    Clear a specific key from session state.
    
    Args:
        key: The session state key to clear
    """
    if key in st.session_state:
        del st.session_state[key]

