"""
Watchlist management router
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from pydantic import BaseModel
from datetime import datetime

from backend.database import get_db
from backend.models import User, Watchlist, WatchlistPattern, PatternType
from backend.routers.auth import get_current_user
from backend.utils.logger import setup_logger

logger = setup_logger(__name__)

router = APIRouter()


# Schemas
class PatternCreate(BaseModel):
    pattern_type: PatternType
    pattern_value: str
    case_sensitive: bool = False
    notes: str = None


class PatternResponse(BaseModel):
    id: int
    pattern_type: PatternType
    pattern_value: str
    case_sensitive: bool
    is_active: bool
    notes: str = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class WatchlistCreate(BaseModel):
    name: str
    description: str = None
    is_shared: bool = False
    priority: int = 1
    patterns: List[PatternCreate] = []


class WatchlistResponse(BaseModel):
    id: int
    name: str
    description: str = None
    is_active: bool
    is_shared: bool
    priority: int
    created_at: datetime
    updated_at: datetime = None
    patterns: List[PatternResponse] = []
    
    class Config:
        from_attributes = True


# Routes
@router.post("/", response_model=WatchlistResponse)
async def create_watchlist(
    watchlist: WatchlistCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create new watchlist"""
    db_watchlist = Watchlist(
        name=watchlist.name,
        description=watchlist.description,
        user_id=current_user.id,
        is_shared=watchlist.is_shared,
        priority=watchlist.priority
    )
    
    db.add(db_watchlist)
    db.flush()  # Get the ID
    
    # Add patterns
    for pattern in watchlist.patterns:
        db_pattern = WatchlistPattern(
            watchlist_id=db_watchlist.id,
            pattern_type=pattern.pattern_type,
            pattern_value=pattern.pattern_value,
            case_sensitive=pattern.case_sensitive,
            notes=pattern.notes
        )
        db.add(db_pattern)
    
    db.commit()
    db.refresh(db_watchlist)
    
    logger.info(f"Watchlist created: {watchlist.name} by {current_user.username}")
    
    return db_watchlist


@router.get("/", response_model=List[WatchlistResponse])
async def list_watchlists(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List user's watchlists"""
    query = db.query(Watchlist).filter(
        (Watchlist.user_id == current_user.id) | (Watchlist.is_shared == True)
    )
    
    watchlists = query.offset(skip).limit(limit).all()
    
    return watchlists


@router.get("/{watchlist_id}", response_model=WatchlistResponse)
async def get_watchlist(
    watchlist_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get specific watchlist"""
    watchlist = db.query(Watchlist).filter(Watchlist.id == watchlist_id).first()
    
    if not watchlist:
        raise HTTPException(status_code=404, detail="Watchlist not found")
    
    # Check permission
    if watchlist.user_id != current_user.id and not watchlist.is_shared:
        raise HTTPException(status_code=403, detail="Access denied")
    
    return watchlist


@router.delete("/{watchlist_id}")
async def delete_watchlist(
    watchlist_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete watchlist"""
    watchlist = db.query(Watchlist).filter(Watchlist.id == watchlist_id).first()
    
    if not watchlist:
        raise HTTPException(status_code=404, detail="Watchlist not found")
    
    # Check permission (only owner can delete)
    if watchlist.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Only owner can delete")
    
    db.delete(watchlist)
    db.commit()
    
    logger.info(f"Watchlist deleted: {watchlist.name} by {current_user.username}")
    
    return {"message": "Watchlist deleted"}
