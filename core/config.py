"""
Configuration settings for PitWall IQ.

All API URLs, default values, and environment variable names are centralized here.
No secrets are stored in code - use environment variables.
"""

import os
from datetime import datetime
from typing import Final

# Load environment variables from .env file if it exists
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # python-dotenv not installed, use system env vars only

# =============================================================================
# CURRENT SEASON
# =============================================================================
CURRENT_YEAR: Final[int] = datetime.now().year
DEFAULT_SEASON: Final[int] = 2024  # Fall back to 2024 if current year has no data

# =============================================================================
# F1 DATA API (Jolpica - Ergast compatible)
# =============================================================================
F1_API_BASE_URL: Final[str] = "https://api.jolpi.ca/ergast/f1"
F1_API_TIMEOUT: Final[int] = 15  # seconds

# =============================================================================
# OPENF1 TELEMETRY API
# =============================================================================
OPENF1_API_BASE_URL: Final[str] = "https://api.openf1.org/v1"
OPENF1_API_TIMEOUT: Final[int] = 15  # seconds

# =============================================================================
# NEWS RSS FEEDS
# =============================================================================
NEWS_RSS_FEEDS: Final[list[dict]] = [
    {
        "name": "RaceFans",
        "url": "https://www.racefans.net/feed/",
        "priority": 1
    },
    {
        "name": "PlanetF1",
        "url": "https://www.planetf1.com/feed/",
        "priority": 2
    },
    {
        "name": "Autosport F1",
        "url": "https://www.autosport.com/rss/f1/news/",
        "priority": 3
    },
]
NEWS_FETCH_TIMEOUT: Final[int] = 10  # seconds

# =============================================================================
# FUN FACTS & RECORDS SOURCES
# =============================================================================
FUN_FACTS_SOURCES: Final[list[dict]] = [
    {
        "name": "Wikipedia F1 Records",
        "url": "https://en.wikipedia.org/wiki/List_of_Formula_One_driver_records",
        "type": "records"
    },
    {
        "name": "F1 Official",
        "url": "https://www.formula1.com/en/results.html",
        "type": "stats"
    },
]

# =============================================================================
# LLM CONFIGURATION (Google Gemini)
# =============================================================================
LLM_PROVIDER: Final[str] = "gemini"
# Gemini 2.5 Flash - Latest model with improved performance
LLM_MODEL: Final[str] = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
LLM_API_KEY_ENV: Final[str] = "GEMINI_API_KEY"
LLM_MAX_TOKENS: Final[int] = 2048  # Conservative limit for free tier
LLM_TEMPERATURE: Final[float] = 0.7
LLM_TIMEOUT: Final[int] = 30  # seconds

def get_llm_api_key() -> str | None:
    """Get the LLM API key from environment variables."""
    return os.getenv(LLM_API_KEY_ENV)

def is_llm_configured() -> bool:
    """Check if LLM is properly configured with an API key."""
    key = get_llm_api_key()
    return key is not None and len(key) > 0

# =============================================================================
# CACHE TTL (Time To Live) - in seconds
# =============================================================================
CACHE_TTL_STANDINGS: Final[int] = 1800      # 30 minutes
CACHE_TTL_RACE_RESULTS: Final[int] = 1800   # 30 minutes
CACHE_TTL_TELEMETRY: Final[int] = 1800      # 30 minutes
CACHE_TTL_NEWS: Final[int] = 900            # 15 minutes
CACHE_TTL_FUN_FACTS: Final[int] = 7200      # 2 hours
CACHE_TTL_RECORDS: Final[int] = 14400       # 4 hours

# =============================================================================
# UI CONSTANTS
# =============================================================================
APP_TITLE: Final[str] = "🏎️ PitWall IQ"
APP_SUBTITLE: Final[str] = "Race Smarter. Know Everything."
APP_ICON: Final[str] = "🏎️"
APP_TAGLINE: Final[str] = "Your AI-Powered Pit Crew for F1 Intelligence"

# F1 Team Colors (2024 season)
TEAM_COLORS: Final[dict[str, str]] = {
    "Red Bull": "#3671C6",
    "Ferrari": "#E8002D",
    "Mercedes": "#27F4D2",
    "McLaren": "#FF8000",
    "Aston Martin": "#229971",
    "Alpine": "#FF87BC",
    "Williams": "#64C4FF",
    "AlphaTauri": "#6692FF",
    "RB": "#6692FF",  # Rebranded from AlphaTauri
    "Alfa Romeo": "#C92D4B",
    "Kick Sauber": "#52E252",
    "Sauber": "#52E252",
    "Haas": "#B6BABD",
}

# =============================================================================
# SYSTEM PROMPTS
# =============================================================================
F1_SYSTEM_PROMPT: Final[str] = """You are PitWall IQ, an expert Formula 1 assistant with deep knowledge of:
- Current and historical F1 seasons, races, and championships
- Driver statistics, career histories, and achievements
- Team/constructor performance and technical regulations
- Race strategy, tyre compounds, pit stops, and car setups
- F1 circuits, their characteristics, and records
- Technical aspects like DRS, ERS, aerodynamics, and power units

You provide accurate, engaging, and concise responses about Formula 1. When discussing current season data, 
be aware that you may not have the latest results - encourage users to check the dashboard 
for live standings. Use F1 terminology appropriately. Keep responses informative but not overly long.

If asked about very recent events you're unsure about, acknowledge the limitation and suggest 
checking official sources.

Format your responses clearly with bullet points or short paragraphs for readability."""

# =============================================================================
# DATA SOURCES INFO (for Sources & Credits page)
# =============================================================================
DATA_SOURCES_INFO: Final[dict] = {
    "f1_api": {
        "name": "Jolpica F1 API",
        "description": "Ergast-compatible API providing F1 race results, standings, and historical data",
        "url": "https://api.jolpi.ca/ergast/f1",
        "docs": "https://github.com/jolpica/jolpica-f1"
    },
    "telemetry": {
        "name": "OpenF1 API",
        "description": "Real-time and historical F1 telemetry data including car data, pit stops, and session info",
        "url": "https://api.openf1.org",
        "docs": "https://openf1.org"
    },
    "news": {
        "name": "Multiple RSS Feeds",
        "description": "F1 news aggregated from RaceFans, PlanetF1, and Autosport",
        "sources": ["RaceFans", "PlanetF1", "Autosport"]
    },
    "llm": {
        "name": "Google Gemini",
        "description": "Advanced AI using Gemini 2.5 Flash model",
        "url": "https://ai.google.dev",
        "model": LLM_MODEL
    }
}

