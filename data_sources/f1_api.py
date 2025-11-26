"""
F1 Data API client for PitWall IQ.

Uses the Jolpica F1 API (Ergast-compatible) for:
- Driver standings
- Constructor standings
- Race results
- Season schedule

All functions use in-memory caching via Streamlit.
"""

import requests
from typing import Any
from datetime import datetime, timezone

from core.config import F1_API_BASE_URL, F1_API_TIMEOUT, DEFAULT_SEASON, CURRENT_YEAR
from core.cache import cache_standings, cache_race_results


def _make_request(endpoint: str) -> dict | None:
    """
    Make a request to the F1 API.
    
    Args:
        endpoint: API endpoint path (without base URL)
        
    Returns:
        JSON response as dict, or None if request failed
    """
    url = f"{F1_API_BASE_URL}/{endpoint}"
    try:
        response = requests.get(url, timeout=F1_API_TIMEOUT)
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


@cache_standings
def get_driver_standings(season: int = DEFAULT_SEASON) -> dict:
    """
    Get driver championship standings for a season.
    
    Args:
        season: The F1 season year
        
    Returns:
        Dict with 'success', 'data' (list of drivers), and 'error' keys
    """
    endpoint = f"{season}/driverStandings.json"
    response = _make_request(endpoint)
    
    if response is None:
        return {
            "success": False,
            "data": [],
            "error": "Failed to fetch driver standings. Please try again later."
        }
    
    try:
        standings_table = response["MRData"]["StandingsTable"]["StandingsLists"]
        if not standings_table:
            return {
                "success": True,
                "data": [],
                "error": None,
                "message": f"No standings data available for {season} season yet."
            }
        
        driver_standings = standings_table[0]["DriverStandings"]
        
        drivers = []
        for standing in driver_standings:
            driver = standing["Driver"]
            constructor = standing["Constructors"][0] if standing.get("Constructors") else {}
            
            drivers.append({
                "position": int(standing["position"]),
                "driver_id": driver.get("driverId", ""),
                "driver_code": driver.get("code", ""),
                "first_name": driver.get("givenName", ""),
                "last_name": driver.get("familyName", ""),
                "full_name": f"{driver.get('givenName', '')} {driver.get('familyName', '')}",
                "nationality": driver.get("nationality", ""),
                "team": constructor.get("name", "Unknown"),
                "team_id": constructor.get("constructorId", ""),
                "points": float(standing.get("points", 0)),
                "wins": int(standing.get("wins", 0)),
            })
        
        return {
            "success": True,
            "data": drivers,
            "error": None,
            "season": season,
            "round": standings_table[0].get("round", "")
        }
        
    except (KeyError, IndexError, TypeError) as e:
        return {
            "success": False,
            "data": [],
            "error": f"Error parsing driver standings data: {str(e)}"
        }


@cache_standings
def get_constructor_standings(season: int = DEFAULT_SEASON) -> dict:
    """
    Get constructor championship standings for a season.
    
    Args:
        season: The F1 season year
        
    Returns:
        Dict with 'success', 'data' (list of constructors), and 'error' keys
    """
    endpoint = f"{season}/constructorStandings.json"
    response = _make_request(endpoint)
    
    if response is None:
        return {
            "success": False,
            "data": [],
            "error": "Failed to fetch constructor standings. Please try again later."
        }
    
    try:
        standings_table = response["MRData"]["StandingsTable"]["StandingsLists"]
        if not standings_table:
            return {
                "success": True,
                "data": [],
                "error": None,
                "message": f"No standings data available for {season} season yet."
            }
        
        constructor_standings = standings_table[0]["ConstructorStandings"]
        
        constructors = []
        for standing in constructor_standings:
            constructor = standing["Constructor"]
            
            constructors.append({
                "position": int(standing["position"]),
                "constructor_id": constructor.get("constructorId", ""),
                "name": constructor.get("name", "Unknown"),
                "nationality": constructor.get("nationality", ""),
                "points": float(standing.get("points", 0)),
                "wins": int(standing.get("wins", 0)),
            })
        
        return {
            "success": True,
            "data": constructors,
            "error": None,
            "season": season,
            "round": standings_table[0].get("round", "")
        }
        
    except (KeyError, IndexError, TypeError) as e:
        return {
            "success": False,
            "data": [],
            "error": f"Error parsing constructor standings data: {str(e)}"
        }


@cache_race_results
def get_race_results(season: int = DEFAULT_SEASON, race_round: int | None = None) -> dict:
    """
    Get race results for a season or specific race.
    
    Args:
        season: The F1 season year
        race_round: Optional specific round number (if None, gets all races)
        
    Returns:
        Dict with 'success', 'data' (list of races), and 'error' keys
    """
    if race_round:
        endpoint = f"{season}/{race_round}/results.json"
    else:
        endpoint = f"{season}/results.json?limit=500"
    
    response = _make_request(endpoint)
    
    if response is None:
        return {
            "success": False,
            "data": [],
            "error": "Failed to fetch race results. Please try again later."
        }
    
    try:
        races_data = response["MRData"]["RaceTable"]["Races"]
        
        races = []
        for race in races_data:
            race_info = {
                "round": int(race.get("round", 0)),
                "race_name": race.get("raceName", ""),
                "circuit": race.get("Circuit", {}).get("circuitName", ""),
                "circuit_id": race.get("Circuit", {}).get("circuitId", ""),
                "country": race.get("Circuit", {}).get("Location", {}).get("country", ""),
                "date": race.get("date", ""),
                "time": race.get("time", ""),
                "results": []
            }
            
            for result in race.get("Results", []):
                driver = result.get("Driver", {})
                constructor = result.get("Constructor", {})
                
                race_info["results"].append({
                    "position": result.get("position", ""),
                    "position_text": result.get("positionText", ""),
                    "driver_code": driver.get("code", ""),
                    "driver_name": f"{driver.get('givenName', '')} {driver.get('familyName', '')}",
                    "team": constructor.get("name", ""),
                    "grid": result.get("grid", ""),
                    "laps": result.get("laps", ""),
                    "status": result.get("status", ""),
                    "points": float(result.get("points", 0)),
                    "fastest_lap_rank": result.get("FastestLap", {}).get("rank", ""),
                    "fastest_lap_time": result.get("FastestLap", {}).get("Time", {}).get("time", ""),
                })
            
            races.append(race_info)
        
        return {
            "success": True,
            "data": races,
            "error": None,
            "season": season
        }
        
    except (KeyError, IndexError, TypeError) as e:
        return {
            "success": False,
            "data": [],
            "error": f"Error parsing race results data: {str(e)}"
        }


@cache_race_results
def get_season_schedule(season: int = DEFAULT_SEASON) -> dict:
    """
    Get the race schedule for a season.
    
    Args:
        season: The F1 season year
        
    Returns:
        Dict with 'success', 'data' (list of races), and 'error' keys
    """
    endpoint = f"{season}.json"
    response = _make_request(endpoint)
    
    if response is None:
        return {
            "success": False,
            "data": [],
            "error": "Failed to fetch season schedule. Please try again later."
        }
    
    try:
        races_data = response["MRData"]["RaceTable"]["Races"]
        
        races = []
        for race in races_data:
            race_date_str = race.get("date", "")
            race_time_str = race.get("time", "")
            
            # Parse date
            race_datetime = None
            if race_date_str:
                try:
                    if race_time_str:
                        race_datetime = datetime.fromisoformat(
                            f"{race_date_str}T{race_time_str.replace('Z', '+00:00')}"
                        )
                    else:
                        race_datetime = datetime.fromisoformat(race_date_str)
                except ValueError:
                    pass
            
            races.append({
                "round": int(race.get("round", 0)),
                "race_name": race.get("raceName", ""),
                "circuit": race.get("Circuit", {}).get("circuitName", ""),
                "circuit_id": race.get("Circuit", {}).get("circuitId", ""),
                "country": race.get("Circuit", {}).get("Location", {}).get("country", ""),
                "city": race.get("Circuit", {}).get("Location", {}).get("locality", ""),
                "date": race_date_str,
                "time": race_time_str,
                "datetime": race_datetime,
            })
        
        return {
            "success": True,
            "data": races,
            "error": None,
            "season": season,
            "total_races": len(races)
        }
        
    except (KeyError, IndexError, TypeError) as e:
        return {
            "success": False,
            "data": [],
            "error": f"Error parsing schedule data: {str(e)}"
        }


def get_next_race(season: int = CURRENT_YEAR) -> dict | None:
    """
    Get the next upcoming race in the season.
    
    Args:
        season: The F1 season year
        
    Returns:
        Dict with next race info, or None if no upcoming races
    """
    schedule = get_season_schedule(season)
    
    if not schedule["success"] or not schedule["data"]:
        return None
    
    # Use timezone-aware datetime for comparison
    now = datetime.now(timezone.utc)
    
    for race in schedule["data"]:
        if race["datetime"]:
            # Make comparison timezone-aware
            race_dt = race["datetime"]
            if race_dt.tzinfo is None:
                race_dt = race_dt.replace(tzinfo=timezone.utc)
            if race_dt > now:
                return race
    
    # No future races found - season might be over
    return None


def get_completed_races_count(season: int = CURRENT_YEAR) -> tuple[int, int]:
    """
    Get the count of completed races vs total races in a season.
    
    Args:
        season: The F1 season year
        
    Returns:
        Tuple of (completed_count, total_count)
    """
    schedule = get_season_schedule(season)
    
    if not schedule["success"] or not schedule["data"]:
        return (0, 0)
    
    total = len(schedule["data"])
    # Use timezone-aware datetime for comparison
    now = datetime.now(timezone.utc)
    
    def is_completed(race: dict) -> bool:
        if not race["datetime"]:
            return False
        race_dt = race["datetime"]
        # Ensure timezone-aware comparison
        if race_dt.tzinfo is None:
            race_dt = race_dt.replace(tzinfo=timezone.utc)
        return race_dt < now
    
    completed = sum(1 for race in schedule["data"] if is_completed(race))
    
    return (completed, total)


@cache_race_results
def get_driver_results_by_round(season: int = DEFAULT_SEASON) -> dict:
    """
    Get driver points progression through the season (points after each round).
    
    Args:
        season: The F1 season year
        
    Returns:
        Dict with driver codes as keys and lists of cumulative points as values
    """
    results = get_race_results(season)
    
    if not results["success"] or not results["data"]:
        return {"success": False, "data": {}, "error": results.get("error")}
    
    # Track cumulative points per driver
    driver_points: dict[str, list[dict]] = {}
    
    for race in sorted(results["data"], key=lambda x: x["round"]):
        # Update points for drivers who participated
        race_drivers = set()
        for result in race["results"]:
            driver_code = result["driver_code"]
            if driver_code:
                race_drivers.add(driver_code)
                
                if driver_code not in driver_points:
                    driver_points[driver_code] = []
                
                # Get previous cumulative points
                prev_points = driver_points[driver_code][-1]["cumulative"] if driver_points[driver_code] else 0
                
                driver_points[driver_code].append({
                    "round": race["round"],
                    "race_name": race["race_name"],
                    "points": result["points"],
                    "cumulative": prev_points + result["points"]
                })
        
        # For drivers who didn't participate in this race, carry forward their points
        for driver_code in driver_points:
            if driver_code not in race_drivers and driver_points[driver_code]:
                prev = driver_points[driver_code][-1]
                driver_points[driver_code].append({
                    "round": race["round"],
                    "race_name": race["race_name"],
                    "points": 0,
                    "cumulative": prev["cumulative"]
                })
    
    return {
        "success": True,
        "data": driver_points,
        "error": None
    }


def get_available_seasons() -> list[int]:
    """
    Get list of available F1 seasons (1950 to current year).
    
    Returns:
        List of season years in descending order
    """
    return list(range(CURRENT_YEAR, 1949, -1))

