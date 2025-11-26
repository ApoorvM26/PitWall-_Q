"""
News data source for PitWall IQ.

Fetches F1 news from RSS feeds and normalizes them into a consistent format.
All functions use in-memory caching via Streamlit.
"""

import feedparser
import requests
from datetime import datetime
from typing import Any
from email.utils import parsedate_to_datetime

from core.config import NEWS_RSS_FEEDS, NEWS_FETCH_TIMEOUT
from core.cache import cache_news


def _parse_date(date_str: str | None) -> datetime | None:
    """
    Parse various date formats from RSS feeds.
    
    Args:
        date_str: Date string from RSS feed
        
    Returns:
        datetime object or None if parsing fails
    """
    if not date_str:
        return None
    
    try:
        # Try RFC 2822 format (common in RSS)
        return parsedate_to_datetime(date_str)
    except (ValueError, TypeError):
        pass
    
    # Try ISO format
    try:
        return datetime.fromisoformat(date_str.replace('Z', '+00:00'))
    except (ValueError, TypeError):
        pass
    
    return None


def _format_time_ago(dt: datetime | None) -> str:
    """
    Format a datetime as "X minutes/hours/days ago".
    
    Args:
        dt: datetime to format
        
    Returns:
        Human-readable time ago string
    """
    if not dt:
        return "Unknown"
    
    now = datetime.now(dt.tzinfo) if dt.tzinfo else datetime.now()
    diff = now - dt
    
    seconds = diff.total_seconds()
    
    if seconds < 60:
        return "Just now"
    elif seconds < 3600:
        minutes = int(seconds / 60)
        return f"{minutes} minute{'s' if minutes != 1 else ''} ago"
    elif seconds < 86400:
        hours = int(seconds / 3600)
        return f"{hours} hour{'s' if hours != 1 else ''} ago"
    elif seconds < 604800:
        days = int(seconds / 86400)
        return f"{days} day{'s' if days != 1 else ''} ago"
    else:
        weeks = int(seconds / 604800)
        return f"{weeks} week{'s' if weeks != 1 else ''} ago"


def _fetch_rss_feed(feed_url: str, source_name: str, timeout: int = NEWS_FETCH_TIMEOUT) -> list[dict]:
    """
    Fetch and parse a single RSS feed.
    
    Args:
        feed_url: URL of the RSS feed
        source_name: Name of the news source
        timeout: Request timeout in seconds
        
    Returns:
        List of normalized news items
    """
    try:
        # feedparser can handle the URL directly, but we'll use requests for timeout control
        response = requests.get(feed_url, timeout=timeout, headers={
            'User-Agent': 'PitWall-IQ/1.0 (F1 News Aggregator)'
        })
        response.raise_for_status()
        
        feed = feedparser.parse(response.content)
        
        news_items = []
        for entry in feed.entries:
            # Extract summary/description
            summary = ""
            if hasattr(entry, 'summary'):
                summary = entry.summary
            elif hasattr(entry, 'description'):
                summary = entry.description
            
            # Clean HTML from summary (basic cleaning)
            if summary:
                # Remove HTML tags (simple approach)
                import re
                summary = re.sub(r'<[^>]+>', '', summary)
                summary = summary.strip()
                # Truncate if too long
                if len(summary) > 300:
                    summary = summary[:297] + "..."
            
            # Parse published date
            published = None
            if hasattr(entry, 'published'):
                published = _parse_date(entry.published)
            elif hasattr(entry, 'updated'):
                published = _parse_date(entry.updated)
            
            news_items.append({
                "title": entry.get('title', 'No title'),
                "summary": summary or "No summary available",
                "link": entry.get('link', ''),
                "published_at": published,
                "published_str": published.isoformat() if published else None,
                "time_ago": _format_time_ago(published),
                "source": source_name,
            })
        
        return news_items
        
    except requests.exceptions.Timeout:
        return []
    except requests.exceptions.RequestException:
        return []
    except Exception:
        return []


@cache_news
def get_latest_news(limit: int = 10) -> dict:
    """
    Fetch latest F1 news from multiple RSS feeds.
    
    Args:
        limit: Maximum number of news items to return
        
    Returns:
        Dict with 'success', 'data' (list of news items), and 'error' keys
    """
    all_news = []
    sources_attempted = 0
    sources_succeeded = 0
    
    # Fetch from all configured feeds
    for feed_config in NEWS_RSS_FEEDS:
        sources_attempted += 1
        news_items = _fetch_rss_feed(
            feed_config["url"],
            feed_config["name"]
        )
        if news_items:
            sources_succeeded += 1
            all_news.extend(news_items)
    
    if not all_news:
        return {
            "success": False,
            "data": [],
            "error": "Could not fetch news from any source. Please try again later.",
            "sources_attempted": sources_attempted,
            "sources_succeeded": 0
        }
    
    # Sort by published date (most recent first)
    all_news.sort(
        key=lambda x: x["published_at"] if x["published_at"] else datetime.min,
        reverse=True
    )
    
    # Remove duplicates based on title similarity
    seen_titles = set()
    unique_news = []
    for item in all_news:
        # Simple dedup: lowercase title without punctuation
        title_key = ''.join(c.lower() for c in item["title"] if c.isalnum())
        if title_key not in seen_titles:
            seen_titles.add(title_key)
            unique_news.append(item)
    
    return {
        "success": True,
        "data": unique_news[:limit],
        "error": None,
        "total_fetched": len(all_news),
        "sources_attempted": sources_attempted,
        "sources_succeeded": sources_succeeded
    }


@cache_news
def get_news_from_source(source_name: str, limit: int = 10) -> dict:
    """
    Fetch news from a specific source.
    
    Args:
        source_name: Name of the news source (must match config)
        limit: Maximum number of news items to return
        
    Returns:
        Dict with 'success', 'data' (list of news items), and 'error' keys
    """
    # Find the feed config for this source
    feed_config = None
    for config in NEWS_RSS_FEEDS:
        if config["name"].lower() == source_name.lower():
            feed_config = config
            break
    
    if not feed_config:
        return {
            "success": False,
            "data": [],
            "error": f"Unknown news source: {source_name}"
        }
    
    news_items = _fetch_rss_feed(feed_config["url"], feed_config["name"])
    
    if not news_items:
        return {
            "success": False,
            "data": [],
            "error": f"Could not fetch news from {source_name}. Please try again later."
        }
    
    # Sort by published date
    news_items.sort(
        key=lambda x: x["published_at"] if x["published_at"] else datetime.min,
        reverse=True
    )
    
    return {
        "success": True,
        "data": news_items[:limit],
        "error": None
    }


def get_available_news_sources() -> list[str]:
    """
    Get list of available news source names.
    
    Returns:
        List of source names
    """
    return [feed["name"] for feed in NEWS_RSS_FEEDS]

