"""
Telemetry data source for PitWall IQ.

Uses the OpenF1 API for:
- Pit stop data
- Car telemetry / speed data
- Session information

All functions use in-memory caching via Streamlit.
"""

import requests
from typing import Any
from datetime import datetime

from core.config import OPENF1_API_BASE_URL, OPENF1_API_TIMEOUT, CURRENT_YEAR
from core.cache import cache_telemetry


def _make_request(endpoint: str, params: dict | None = None) -> list | dict | None:
    """
    Make a request to the OpenF1 API.
    
    Args:
        endpoint: API endpoint path (without base URL)
        params: Optional query parameters
        
    Returns:
        JSON response (list or dict), or None if request failed
    """
    url = f"{OPENF1_API_BASE_URL}/{endpoint}"
    try:
        response = requests.get(url, params=params, timeout=OPENF1_API_TIMEOUT)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.Timeout:
        return None
    except requests.exceptions.HTTPError:
        return None
    except requests.exceptions.RequestException:
        return None
    except ValueError:  # JSON decode error
        return None


@cache_telemetry
def get_sessions(year: int = CURRENT_YEAR, session_type: str | None = None) -> dict:
    """
    Get F1 sessions for a year.
    
    Args:
        year: The F1 season year
        session_type: Optional filter - 'Race', 'Qualifying', 'Practice 1', etc.
        
    Returns:
        Dict with 'success', 'data' (list of sessions), and 'error' keys
    """
    params = {"year": year}
    if session_type:
        params["session_type"] = session_type
    
    response = _make_request("sessions", params)
    
    if response is None:
        return {
            "success": False,
            "data": [],
            "error": "Failed to fetch sessions data. Please try again later."
        }
    
    try:
        sessions = []
        for session in response:
            sessions.append({
                "session_key": session.get("session_key"),
                "session_name": session.get("session_name", ""),
                "session_type": session.get("session_type", ""),
                "meeting_key": session.get("meeting_key"),
                "meeting_name": session.get("meeting_name", ""),
                "circuit_short_name": session.get("circuit_short_name", ""),
                "country_name": session.get("country_name", ""),
                "date_start": session.get("date_start", ""),
                "date_end": session.get("date_end", ""),
                "year": session.get("year"),
            })
        
        return {
            "success": True,
            "data": sessions,
            "error": None
        }
        
    except (KeyError, TypeError) as e:
        return {
            "success": False,
            "data": [],
            "error": f"Error parsing sessions data: {str(e)}"
        }


@cache_telemetry
def get_pit_stops(session_key: int | str = "latest") -> dict:
    """
    Get pit stop data for a session.
    
    Args:
        session_key: Session identifier or 'latest' for most recent session
        
    Returns:
        Dict with 'success', 'data' (list of pit stops), and 'error' keys
    """
    params = {"session_key": session_key}
    response = _make_request("pit", params)
    
    if response is None:
        return {
            "success": False,
            "data": [],
            "error": "Failed to fetch pit stop data. Please try again later."
        }
    
    try:
        pit_stops = []
        for pit in response:
            pit_stops.append({
                "driver_number": pit.get("driver_number"),
                "pit_duration": pit.get("pit_duration"),  # Duration in seconds
                "lap_number": pit.get("lap_number"),
                "date": pit.get("date", ""),
                "meeting_key": pit.get("meeting_key"),
                "session_key": pit.get("session_key"),
            })
        
        # Sort by pit duration (fastest first)
        pit_stops.sort(key=lambda x: x["pit_duration"] if x["pit_duration"] else float('inf'))
        
        return {
            "success": True,
            "data": pit_stops,
            "error": None
        }
        
    except (KeyError, TypeError) as e:
        return {
            "success": False,
            "data": [],
            "error": f"Error parsing pit stop data: {str(e)}"
        }


@cache_telemetry
def get_drivers_info(session_key: int | str = "latest") -> dict:
    """
    Get driver information for a session.
    
    Args:
        session_key: Session identifier or 'latest' for most recent session
        
    Returns:
        Dict with 'success', 'data' (dict mapping driver_number to info), and 'error' keys
    """
    params = {"session_key": session_key}
    response = _make_request("drivers", params)
    
    if response is None:
        return {
            "success": False,
            "data": {},
            "error": "Failed to fetch drivers data. Please try again later."
        }
    
    try:
        drivers = {}
        for driver in response:
            driver_num = driver.get("driver_number")
            if driver_num:
                drivers[driver_num] = {
                    "driver_number": driver_num,
                    "broadcast_name": driver.get("broadcast_name", ""),
                    "full_name": driver.get("full_name", ""),
                    "name_acronym": driver.get("name_acronym", ""),
                    "team_name": driver.get("team_name", ""),
                    "team_colour": driver.get("team_colour", ""),
                    "country_code": driver.get("country_code", ""),
                    "headshot_url": driver.get("headshot_url", ""),
                }
        
        return {
            "success": True,
            "data": drivers,
            "error": None
        }
        
    except (KeyError, TypeError) as e:
        return {
            "success": False,
            "data": {},
            "error": f"Error parsing drivers data: {str(e)}"
        }


@cache_telemetry
def get_fastest_pit_stops_season(year: int = CURRENT_YEAR, limit: int = 20) -> dict:
    """
    Get the fastest pit stops across a season.
    
    Args:
        year: The F1 season year
        limit: Maximum number of pit stops to return
        
    Returns:
        Dict with 'success', 'data' (list of fastest pit stops), and 'error' keys
    """
    # First get all race sessions for the year
    sessions_result = get_sessions(year, session_type="Race")
    
    if not sessions_result["success"]:
        return sessions_result
    
    all_pit_stops = []
    drivers_cache = {}
    
    for session in sessions_result["data"]:
        session_key = session["session_key"]
        if not session_key:
            continue
            
        # Get pit stops for this session
        pit_result = get_pit_stops(session_key)
        if pit_result["success"] and pit_result["data"]:
            # Get driver info for this session
            if session_key not in drivers_cache:
                drivers_result = get_drivers_info(session_key)
                if drivers_result["success"]:
                    drivers_cache[session_key] = drivers_result["data"]
                else:
                    drivers_cache[session_key] = {}
            
            drivers = drivers_cache.get(session_key, {})
            
            for pit in pit_result["data"]:
                if pit["pit_duration"] and pit["pit_duration"] > 0:
                    driver_num = pit["driver_number"]
                    driver_info = drivers.get(driver_num, {})
                    
                    all_pit_stops.append({
                        "pit_duration": pit["pit_duration"],
                        "driver_number": driver_num,
                        "driver_name": driver_info.get("broadcast_name", f"#{driver_num}"),
                        "driver_code": driver_info.get("name_acronym", ""),
                        "team": driver_info.get("team_name", ""),
                        "team_colour": driver_info.get("team_colour", ""),
                        "lap_number": pit["lap_number"],
                        "race_name": session["meeting_name"],
                        "circuit": session["circuit_short_name"],
                    })
    
    # Sort by duration and take top N
    all_pit_stops.sort(key=lambda x: x["pit_duration"])
    top_pit_stops = all_pit_stops[:limit]
    
    return {
        "success": True,
        "data": top_pit_stops,
        "error": None,
        "year": year,
        "total_analyzed": len(all_pit_stops)
    }


@cache_telemetry
def get_top_speeds_session(session_key: int | str = "latest", limit: int = 10) -> dict:
    """
    Get top speed trap data for a session.
    
    Note: OpenF1 car_data endpoint provides speed data, but it's quite heavy.
    This function samples the data to find top speeds.
    
    Args:
        session_key: Session identifier or 'latest' for most recent session
        limit: Maximum number of entries to return
        
    Returns:
        Dict with 'success', 'data' (list of top speeds), and 'error' keys
    """
    # Get driver info first
    drivers_result = get_drivers_info(session_key)
    drivers = drivers_result["data"] if drivers_result["success"] else {}
    
    # Get car data - this can be large, so we'll limit it
    # The API returns telemetry at high frequency, we need to sample
    params = {"session_key": session_key}
    response = _make_request("car_data", params)
    
    if response is None:
        return {
            "success": False,
            "data": [],
            "error": "Failed to fetch car data. Please try again later."
        }
    
    try:
        # Track max speed per driver
        max_speeds: dict[int, dict] = {}
        
        for entry in response:
            driver_num = entry.get("driver_number")
            speed = entry.get("speed")
            
            if driver_num and speed and speed > 0:
                if driver_num not in max_speeds or speed > max_speeds[driver_num]["speed"]:
                    max_speeds[driver_num] = {
                        "speed": speed,
                        "date": entry.get("date", ""),
                    }
        
        # Build result list
        top_speeds = []
        for driver_num, speed_data in max_speeds.items():
            driver_info = drivers.get(driver_num, {})
            top_speeds.append({
                "driver_number": driver_num,
                "driver_name": driver_info.get("broadcast_name", f"#{driver_num}"),
                "driver_code": driver_info.get("name_acronym", ""),
                "team": driver_info.get("team_name", ""),
                "team_colour": driver_info.get("team_colour", ""),
                "speed_kph": speed_data["speed"],
                "timestamp": speed_data["date"],
            })
        
        # Sort by speed descending
        top_speeds.sort(key=lambda x: x["speed_kph"], reverse=True)
        
        return {
            "success": True,
            "data": top_speeds[:limit],
            "error": None
        }
        
    except (KeyError, TypeError) as e:
        return {
            "success": False,
            "data": [],
            "error": f"Error parsing car data: {str(e)}"
        }


@cache_telemetry  
def get_latest_session_info() -> dict | None:
    """
    Get information about the latest/most recent session.
    
    Returns:
        Dict with session info or None if unavailable
    """
    response = _make_request("sessions", {"session_key": "latest"})
    
    if response is None or not response:
        return None
    
    try:
        session = response[0] if isinstance(response, list) else response
        return {
            "session_key": session.get("session_key"),
            "session_name": session.get("session_name", ""),
            "session_type": session.get("session_type", ""),
            "meeting_name": session.get("meeting_name", ""),
            "circuit_short_name": session.get("circuit_short_name", ""),
            "country_name": session.get("country_name", ""),
            "date_start": session.get("date_start", ""),
            "year": session.get("year"),
        }
    except (KeyError, TypeError, IndexError):
        return None

