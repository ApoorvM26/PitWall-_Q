"""
Chat router for PitWall IQ.

Routes user queries to appropriate handlers:
- Stats queries → F1 API data
- General F1 questions → LLM
"""

import re
from typing import Any

from data_sources.f1_api import (
    get_driver_standings,
    get_constructor_standings,
    get_race_results,
    get_season_schedule,
    get_next_race,
    get_completed_races_count,
)
from data_sources.telemetry import (
    get_fastest_pit_stops_season,
    get_top_speeds_session,
)
from chat.llm_client import generate_f1_response, is_llm_configured
from core.config import CURRENT_YEAR, DEFAULT_SEASON


# Keywords that indicate stats-related queries
STATS_KEYWORDS = [
    # Standings
    "standing", "standings", "championship", "points",
    "leader", "leading", "position", "rank", "ranking",
    # Results
    "result", "results", "winner", "won", "win", "wins",
    "podium", "finish", "finished",
    # Schedule
    "next race", "upcoming", "schedule", "calendar",
    "when is", "where is",
    # Specific data
    "fastest", "top speed", "pit stop", "lap time",
    # Season queries
    "this season", "this year", "2024", "2025", str(CURRENT_YEAR),
]

# Patterns for extracting season year
YEAR_PATTERN = re.compile(r'\b(19[5-9]\d|20[0-2]\d)\b')


def _extract_year(query: str) -> int:
    """
    Extract a year from the query if present.
    
    Args:
        query: User query string
        
    Returns:
        Extracted year or current year as default
    """
    match = YEAR_PATTERN.search(query)
    if match:
        year = int(match.group(1))
        if 1950 <= year <= CURRENT_YEAR:
            return year
    return CURRENT_YEAR


def _is_stats_query(query: str) -> bool:
    """
    Determine if a query is asking for stats/data.
    
    Args:
        query: User query string
        
    Returns:
        True if this appears to be a stats query
    """
    query_lower = query.lower()
    
    # Check for stats keywords
    for keyword in STATS_KEYWORDS:
        if keyword in query_lower:
            return True
    
    # Check for patterns like "who is leading" or "current champion"
    if re.search(r'\b(who|what|how many).*(lead|champi|point|win|stand)', query_lower):
        return True
    
    return False


def _get_query_type(query: str) -> str:
    """
    Classify the query type for routing.
    
    Args:
        query: User query string
        
    Returns:
        Query type: 'driver_standings', 'constructor_standings', 'results', 
                    'schedule', 'pit_stops', 'speeds', or 'general'
    """
    query_lower = query.lower()
    
    # Driver standings
    if any(kw in query_lower for kw in ['driver stand', 'driver champion', 'drivers champion', 'wdc']):
        return 'driver_standings'
    
    # Constructor standings
    if any(kw in query_lower for kw in ['constructor', 'team stand', 'team champion', 'wcc']):
        return 'constructor_standings'
    
    # Next race / schedule
    if any(kw in query_lower for kw in ['next race', 'upcoming race', 'schedule', 'calendar', 'when is the']):
        return 'schedule'
    
    # Race results
    if any(kw in query_lower for kw in ['result', 'who won', 'winner', 'podium']):
        return 'results'
    
    # Pit stops
    if 'pit stop' in query_lower or 'pit time' in query_lower:
        return 'pit_stops'
    
    # Top speeds
    if any(kw in query_lower for kw in ['top speed', 'fastest speed', 'speed trap']):
        return 'speeds'
    
    # General standings query
    if any(kw in query_lower for kw in ['standing', 'championship', 'points', 'leader', 'leading']):
        return 'driver_standings'  # Default to driver standings
    
    return 'general'


def _format_driver_standings(data: dict, limit: int = 10) -> str:
    """Format driver standings as a readable string."""
    if not data["success"]:
        return f"Sorry, I couldn't fetch the standings: {data.get('error', 'Unknown error')}"
    
    if not data["data"]:
        return data.get("message", "No standings data available.")
    
    lines = [f"**{data.get('season', CURRENT_YEAR)} Driver Standings:**\n"]
    
    for driver in data["data"][:limit]:
        lines.append(
            f"{driver['position']}. **{driver['full_name']}** ({driver['team']}) - "
            f"{driver['points']:.0f} pts, {driver['wins']} win{'s' if driver['wins'] != 1 else ''}"
        )
    
    return "\n".join(lines)


def _format_constructor_standings(data: dict, limit: int = 10) -> str:
    """Format constructor standings as a readable string."""
    if not data["success"]:
        return f"Sorry, I couldn't fetch the standings: {data.get('error', 'Unknown error')}"
    
    if not data["data"]:
        return data.get("message", "No standings data available.")
    
    lines = [f"**{data.get('season', CURRENT_YEAR)} Constructor Standings:**\n"]
    
    for constructor in data["data"][:limit]:
        lines.append(
            f"{constructor['position']}. **{constructor['name']}** - "
            f"{constructor['points']:.0f} pts, {constructor['wins']} win{'s' if constructor['wins'] != 1 else ''}"
        )
    
    return "\n".join(lines)


def _format_schedule(season: int) -> str:
    """Format schedule/next race info."""
    next_race = get_next_race(season)
    completed, total = get_completed_races_count(season)
    
    lines = [f"**{season} Season Progress:** {completed}/{total} races completed\n"]
    
    if next_race:
        lines.append(f"**Next Race:** {next_race['race_name']}")
        lines.append(f"📍 {next_race['circuit']}, {next_race['country']}")
        lines.append(f"📅 {next_race['date']}")
    else:
        lines.append("No upcoming races scheduled.")
    
    return "\n".join(lines)


def _format_results(data: dict, limit: int = 5) -> str:
    """Format race results as a readable string."""
    if not data["success"]:
        return f"Sorry, I couldn't fetch the results: {data.get('error', 'Unknown error')}"
    
    if not data["data"]:
        return "No race results available yet."
    
    # Get the most recent race
    latest_race = data["data"][-1] if data["data"] else None
    
    if not latest_race:
        return "No race results available."
    
    lines = [f"**{latest_race['race_name']}** - Round {latest_race['round']}\n"]
    
    for result in latest_race["results"][:limit]:
        status = f" ({result['status']})" if result['status'] != "Finished" else ""
        lines.append(
            f"{result['position']}. **{result['driver_name']}** ({result['team']}) - "
            f"{result['points']:.0f} pts{status}"
        )
    
    return "\n".join(lines)


def _format_pit_stops(data: dict, limit: int = 5) -> str:
    """Format pit stop data as a readable string."""
    if not data["success"]:
        return f"Sorry, I couldn't fetch pit stop data: {data.get('error', 'Unknown error')}"
    
    if not data["data"]:
        return "No pit stop data available."
    
    lines = [f"**Fastest Pit Stops ({data.get('year', CURRENT_YEAR)} Season):**\n"]
    
    for i, pit in enumerate(data["data"][:limit], 1):
        lines.append(
            f"{i}. **{pit['driver_name']}** ({pit['team']}) - "
            f"{pit['pit_duration']:.3f}s @ {pit['race_name']}"
        )
    
    return "\n".join(lines)


def route_query(
    query: str,
    conversation_history: list[dict[str, str]] | None = None
) -> dict:
    """
    Route a user query to the appropriate handler.
    
    Args:
        query: User's question or message
        conversation_history: Optional previous messages in the conversation
        
    Returns:
        Dict with 'success', 'content', 'source' ('data' or 'llm'), and 'error' keys
    """
    # Determine if this is a stats query
    if _is_stats_query(query):
        query_type = _get_query_type(query)
        year = _extract_year(query)
        
        try:
            if query_type == 'driver_standings':
                data = get_driver_standings(year)
                content = _format_driver_standings(data)
                return {"success": True, "content": content, "source": "data", "error": None}
            
            elif query_type == 'constructor_standings':
                data = get_constructor_standings(year)
                content = _format_constructor_standings(data)
                return {"success": True, "content": content, "source": "data", "error": None}
            
            elif query_type == 'schedule':
                content = _format_schedule(year)
                return {"success": True, "content": content, "source": "data", "error": None}
            
            elif query_type == 'results':
                data = get_race_results(year)
                content = _format_results(data)
                return {"success": True, "content": content, "source": "data", "error": None}
            
            elif query_type == 'pit_stops':
                data = get_fastest_pit_stops_season(year)
                content = _format_pit_stops(data)
                return {"success": True, "content": content, "source": "data", "error": None}
            
        except Exception as e:
            # Fall through to LLM if data fetch fails
            pass
    
    # For general queries or if stats query failed, use LLM
    if not is_llm_configured():
        return {
            "success": False,
            "content": "",
            "source": "llm",
            "error": "I can answer stats questions from live data, but for general F1 questions, "
                     "please configure the GEMINI_API_KEY environment variable to enable the AI assistant."
        }
    
    result = generate_f1_response(query, conversation_history)
    
    return {
        "success": result["success"],
        "content": result.get("content", ""),
        "source": "llm",
        "error": result.get("error")
    }


def get_quick_stats() -> dict:
    """
    Get a quick summary of current season stats.
    Useful for chatbot context.
    
    Returns:
        Dict with current season highlights
    """
    try:
        driver_standings = get_driver_standings(CURRENT_YEAR)
        constructor_standings = get_constructor_standings(CURRENT_YEAR)
        completed, total = get_completed_races_count(CURRENT_YEAR)
        
        leader_driver = None
        leader_constructor = None
        
        if driver_standings["success"] and driver_standings["data"]:
            leader = driver_standings["data"][0]
            leader_driver = f"{leader['full_name']} ({leader['points']:.0f} pts)"
        
        if constructor_standings["success"] and constructor_standings["data"]:
            leader = constructor_standings["data"][0]
            leader_constructor = f"{leader['name']} ({leader['points']:.0f} pts)"
        
        return {
            "season": CURRENT_YEAR,
            "races_completed": completed,
            "races_total": total,
            "driver_leader": leader_driver,
            "constructor_leader": leader_constructor,
        }
        
    except Exception:
        return {
            "season": CURRENT_YEAR,
            "races_completed": None,
            "races_total": None,
            "driver_leader": None,
            "constructor_leader": None,
        }

