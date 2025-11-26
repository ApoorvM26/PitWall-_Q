"""
Fun facts and historical records data source for PitWall IQ.

Fetches F1 trivia and records from web sources via HTML parsing.
All functions use in-memory caching via Streamlit.
"""

import requests
from bs4 import BeautifulSoup
from typing import Any

from core.cache import cache_fun_facts, cache_records


# Curated list of F1 fun facts (fallback when web scraping fails)
# These are well-known facts that don't change frequently
FALLBACK_FUN_FACTS = [
    {
        "fact": "The first Formula 1 World Championship race was held at Silverstone, UK on May 13, 1950.",
        "source": "F1 Historical Records"
    },
    {
        "fact": "Michael Schumacher holds the record for most consecutive world championships with 5 (2000-2004).",
        "source": "F1 Historical Records"
    },
    {
        "fact": "An F1 car can go from 0 to 100 mph and back to 0 in under 5 seconds.",
        "source": "F1 Technical Facts"
    },
    {
        "fact": "F1 drivers can experience up to 6G of force during heavy braking.",
        "source": "F1 Technical Facts"
    },
    {
        "fact": "The Monaco Grand Prix has been held since 1929, making it one of the oldest motor races in the world.",
        "source": "F1 Historical Records"
    },
    {
        "fact": "Lewis Hamilton and Michael Schumacher share the record for most World Championship titles with 7 each.",
        "source": "F1 Historical Records"
    },
    {
        "fact": "An F1 car's brakes can reach temperatures of over 1,000°C (1,832°F) during heavy braking.",
        "source": "F1 Technical Facts"
    },
    {
        "fact": "The pit crew can change all four tires on an F1 car in under 2 seconds.",
        "source": "F1 Technical Facts"
    },
    {
        "fact": "F1 cars generate so much downforce they could theoretically drive upside down in a tunnel at high speed.",
        "source": "F1 Technical Facts"
    },
    {
        "fact": "Juan Manuel Fangio won 5 World Championships in the 1950s with 4 different constructors.",
        "source": "F1 Historical Records"
    },
    {
        "fact": "The steering wheel of an F1 car costs around $50,000 and contains over 20 buttons and switches.",
        "source": "F1 Technical Facts"
    },
    {
        "fact": "Ayrton Senna holds the record for most Monaco Grand Prix wins with 6 victories.",
        "source": "F1 Historical Records"
    },
    {
        "fact": "An F1 car loses about 2kg during a race just from the driver sweating.",
        "source": "F1 Technical Facts"
    },
    {
        "fact": "The Nürburgring Nordschleife is 20.8km long - the longest circuit ever used in F1.",
        "source": "F1 Historical Records"
    },
    {
        "fact": "F1 engines rev up to 15,000 RPM and produce around 1,000 horsepower.",
        "source": "F1 Technical Facts"
    },
]

# Curated historical records (fallback)
FALLBACK_RECORDS = [
    {
        "record": "Most World Championships (Driver)",
        "holder": "Lewis Hamilton & Michael Schumacher",
        "value": "7 titles",
        "source": "F1 Official Records"
    },
    {
        "record": "Most Race Wins",
        "holder": "Lewis Hamilton",
        "value": "104 wins",
        "source": "F1 Official Records"
    },
    {
        "record": "Most Pole Positions",
        "holder": "Lewis Hamilton",
        "value": "104 poles",
        "source": "F1 Official Records"
    },
    {
        "record": "Most Podium Finishes",
        "holder": "Lewis Hamilton",
        "value": "201 podiums",
        "source": "F1 Official Records"
    },
    {
        "record": "Most Grand Prix Entries",
        "holder": "Fernando Alonso",
        "value": "400+ entries",
        "source": "F1 Official Records"
    },
    {
        "record": "Most Constructor Championships",
        "holder": "Ferrari",
        "value": "16 titles",
        "source": "F1 Official Records"
    },
    {
        "record": "Most Constructor Race Wins",
        "holder": "Ferrari",
        "value": "240+ wins",
        "source": "F1 Official Records"
    },
    {
        "record": "Youngest World Champion",
        "holder": "Sebastian Vettel",
        "value": "23 years, 134 days (2010)",
        "source": "F1 Official Records"
    },
    {
        "record": "Oldest Race Winner",
        "holder": "Luigi Fagioli",
        "value": "53 years, 22 days (1951)",
        "source": "F1 Official Records"
    },
    {
        "record": "Most Wins in a Season",
        "holder": "Max Verstappen",
        "value": "19 wins (2023)",
        "source": "F1 Official Records"
    },
    {
        "record": "Highest Win Percentage (Career)",
        "holder": "Max Verstappen",
        "value": "~33% (ongoing)",
        "source": "F1 Official Records"
    },
    {
        "record": "Most Fastest Laps",
        "holder": "Lewis Hamilton & Michael Schumacher",
        "value": "77 fastest laps",
        "source": "F1 Official Records"
    },
]


def _fetch_wikipedia_records() -> list[dict]:
    """
    Attempt to fetch F1 records from Wikipedia.
    
    Returns:
        List of record dicts, or empty list if fetch fails
    """
    url = "https://en.wikipedia.org/wiki/List_of_Formula_One_driver_records"
    
    try:
        response = requests.get(url, timeout=15, headers={
            'User-Agent': 'PitWall-IQ/1.0 (F1 Stats Dashboard)'
        })
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'lxml')
        records = []
        
        # Find tables with record data
        tables = soup.find_all('table', class_='wikitable')
        
        for table in tables[:3]:  # Limit to first few tables
            # Look for career records section
            caption = table.find('caption')
            rows = table.find_all('tr')
            
            for row in rows[1:5]:  # Get first few rows from each table
                cells = row.find_all(['td', 'th'])
                if len(cells) >= 2:
                    # Try to extract record info
                    record_name = cells[0].get_text(strip=True)
                    holder = cells[1].get_text(strip=True) if len(cells) > 1 else ""
                    value = cells[2].get_text(strip=True) if len(cells) > 2 else ""
                    
                    if record_name and holder:
                        records.append({
                            "record": record_name[:100],  # Truncate if too long
                            "holder": holder[:100],
                            "value": value[:50] if value else "",
                            "source": "Wikipedia"
                        })
        
        return records[:10]  # Return top 10 records
        
    except Exception:
        return []


def _fetch_f1_trivia() -> list[dict]:
    """
    Attempt to fetch F1 trivia/fun facts from web sources.
    
    Returns:
        List of fact dicts, or empty list if fetch fails
    """
    # This is a placeholder for potential web scraping
    # In practice, many trivia sites don't have stable structures
    # So we primarily rely on the curated fallback list
    return []


@cache_fun_facts
def get_fun_facts(limit: int = 5) -> dict:
    """
    Get F1 fun facts and trivia.
    
    Args:
        limit: Maximum number of facts to return
        
    Returns:
        Dict with 'success', 'data' (list of facts), and 'error' keys
    """
    # Try to fetch from web first
    web_facts = _fetch_f1_trivia()
    
    if web_facts and len(web_facts) >= limit:
        facts = web_facts[:limit]
        source_type = "web"
    else:
        # Use curated fallback facts
        import random
        # Shuffle to provide variety on each cache refresh
        shuffled = FALLBACK_FUN_FACTS.copy()
        random.shuffle(shuffled)
        facts = shuffled[:limit]
        source_type = "curated"
    
    return {
        "success": True,
        "data": facts,
        "error": None,
        "source_type": source_type
    }


@cache_records
def get_historical_records(limit: int = 10) -> dict:
    """
    Get F1 historical records.
    
    Args:
        limit: Maximum number of records to return
        
    Returns:
        Dict with 'success', 'data' (list of records), and 'error' keys
    """
    # Try to fetch from Wikipedia
    wiki_records = _fetch_wikipedia_records()
    
    if wiki_records and len(wiki_records) >= limit // 2:
        # Combine web records with some fallback records for completeness
        records = wiki_records[:limit]
        source_type = "web"
    else:
        # Use curated fallback records
        records = FALLBACK_RECORDS[:limit]
        source_type = "curated"
    
    return {
        "success": True,
        "data": records,
        "error": None,
        "source_type": source_type
    }


@cache_fun_facts
def get_driver_trivia(driver_name: str) -> dict:
    """
    Get trivia about a specific driver.
    
    Args:
        driver_name: Name of the driver
        
    Returns:
        Dict with 'success', 'data' (list of facts), and 'error' keys
    """
    # Driver-specific trivia (curated)
    driver_facts = {
        "lewis hamilton": [
            {"fact": "Lewis Hamilton is the only Black driver to race in Formula 1.", "source": "F1 Biography"},
            {"fact": "Hamilton was the youngest F1 World Champion at the time of his 2008 title.", "source": "F1 History"},
            {"fact": "Lewis Hamilton has won at least one race in 15 consecutive seasons.", "source": "F1 Records"},
        ],
        "max verstappen": [
            {"fact": "Max Verstappen became the youngest F1 driver ever at 17 years old in 2015.", "source": "F1 History"},
            {"fact": "Verstappen set the record for most wins in a single season with 19 in 2023.", "source": "F1 Records"},
            {"fact": "Max Verstappen's father Jos was also an F1 driver.", "source": "F1 Biography"},
        ],
        "fernando alonso": [
            {"fact": "Fernando Alonso is one of the most experienced F1 drivers with 400+ race starts.", "source": "F1 Records"},
            {"fact": "Alonso became the youngest World Champion in 2005 at age 24.", "source": "F1 History"},
            {"fact": "Fernando Alonso won both his World Championships with Renault.", "source": "F1 History"},
        ],
        "charles leclerc": [
            {"fact": "Charles Leclerc is from Monaco, home of the famous Monaco Grand Prix.", "source": "F1 Biography"},
            {"fact": "Leclerc won back-to-back titles in GP3 and F2 before joining F1.", "source": "F1 History"},
        ],
    }
    
    name_lower = driver_name.lower().strip()
    
    # Try to find matching driver
    for key, facts in driver_facts.items():
        if key in name_lower or name_lower in key:
            return {
                "success": True,
                "data": facts,
                "error": None,
                "driver": driver_name
            }
    
    return {
        "success": True,
        "data": [],
        "error": None,
        "driver": driver_name,
        "message": f"No specific trivia available for {driver_name}"
    }

