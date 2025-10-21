"""
Watchlist and Pattern Management for Crawler
"""

from sqlalchemy.orm import Session
from backend.models import Watchlist, WatchlistPattern
from typing import List, Dict


def get_active_patterns(db: Session) -> List[Dict]:
    """
    Get all active watchlist patterns for crawling
    
    Returns:
        List of pattern dictionaries with pattern_value, pattern_type, and case_sensitive
    """
    patterns = []
    
    # Get all active watchlists
    active_watchlists = db.query(Watchlist).filter(
        Watchlist.is_active == True
    ).all()
    
    watchlist_ids = [wl.id for wl in active_watchlists]
    
    if not watchlist_ids:
        return []
    
    # Get all active patterns from these watchlists
    active_patterns = db.query(WatchlistPattern).filter(
        WatchlistPattern.watchlist_id.in_(watchlist_ids),
        WatchlistPattern.is_active == True
    ).all()
    
    for pattern in active_patterns:
        patterns.append({
            'value': pattern.pattern_value,  # Changed from pattern_value to value
            'type': pattern.pattern_type,    # Changed from pattern_type to type
            'case_sensitive': pattern.case_sensitive,
            'watchlist_id': pattern.watchlist_id,
            'pattern_id': pattern.id
        })
    
    return patterns


def get_patterns_for_target(db: Session, target_id: int) -> List[Dict]:
    """
    Get watchlist patterns relevant for a specific target
    
    For now, returns all active patterns.
    Can be enhanced to filter by target metadata or categories.
    
    Args:
        db: Database session
        target_id: The monitoring target ID
        
    Returns:
        List of pattern dictionaries
    """
    # For now, return all active patterns
    # TODO: Add target-specific pattern filtering based on metadata
    return get_active_patterns(db)


def count_active_patterns(db: Session) -> int:
    """
    Count total number of active patterns across all watchlists
    
    Returns:
        Integer count of active patterns
    """
    count = db.query(WatchlistPattern).join(
        Watchlist, WatchlistPattern.watchlist_id == Watchlist.id
    ).filter(
        Watchlist.is_active == True,
        WatchlistPattern.is_active == True
    ).count()
    
    return count


def get_watchlist_summary(db: Session) -> Dict:
    """
    Get summary of all watchlists and patterns
    
    Returns:
        Dictionary with watchlist statistics
    """
    total_watchlists = db.query(Watchlist).count()
    active_watchlists = db.query(Watchlist).filter(Watchlist.is_active == True).count()
    total_patterns = db.query(WatchlistPattern).count()
    active_patterns = count_active_patterns(db)
    
    return {
        'total_watchlists': total_watchlists,
        'active_watchlists': active_watchlists,
        'total_patterns': total_patterns,
        'active_patterns': active_patterns
    }
