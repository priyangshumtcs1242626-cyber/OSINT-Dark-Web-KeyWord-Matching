"""
API endpoints for marketplace mirror management
Provides comprehensive control over marketplaces, mirrors, and health monitoring
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc, and_
from typing import List, Optional
from pydantic import BaseModel, Field
from datetime import datetime, timezone, timedelta

from backend.database import get_db
from backend.models_marketplace import (
    Marketplace, MarketplaceMirror, MirrorHealthCheck, URLChangeLog,
    MarketplaceStatus, MirrorStatus, VerificationSource
)
from backend.tasks_marketplace import check_url_health, perform_switchover, find_best_mirror
from backend.routers.auth import get_current_user

router = APIRouter(prefix="/api/v1/marketplaces", tags=["marketplaces"])


# ==================== Pydantic Models ====================

class MarketplaceCreate(BaseModel):
    name: str
    primary_url: str
    category: str = "marketplace"
    marketplace_type: Optional[str] = None
    language: str = "english"
    region: Optional[str] = None
    priority: int = Field(default=5, ge=1, le=10)
    crawl_frequency: int = 21600
    enable_mirror_discovery: bool = True
    auto_switchover: bool = True
    dread_thread_url: Optional[str] = None
    telegram_channel: Optional[str] = None
    tags: Optional[dict] = None
    notes: Optional[str] = None


class MarketplaceUpdate(BaseModel):
    name: Optional[str] = None
    primary_url: Optional[str] = None
    status: Optional[MarketplaceStatus] = None
    priority: Optional[int] = Field(None, ge=1, le=10)
    is_monitored: Optional[bool] = None
    enable_mirror_discovery: Optional[bool] = None
    auto_switchover: Optional[bool] = None
    tags: Optional[dict] = None
    notes: Optional[str] = None


class MarketplaceResponse(BaseModel):
    id: int
    name: str
    category: str
    status: MarketplaceStatus
    priority: int
    is_monitored: bool
    current_url: str
    mirror_count: int
    healthy_mirrors: int
    last_verified_at: Optional[datetime]
    last_url_change: Optional[datetime]
    created_at: datetime
    
    class Config:
        from_attributes = True


class MirrorCreate(BaseModel):
    url: str
    verification_source: VerificationSource
    verified_by: Optional[str] = None
    is_official: bool = False
    priority: int = Field(default=5, ge=1, le=10)
    notes: Optional[str] = None


class MirrorUpdate(BaseModel):
    status: Optional[MirrorStatus] = None
    priority: Optional[int] = Field(None, ge=1, le=10)
    is_official: Optional[bool] = None
    notes: Optional[str] = None


class MirrorResponse(BaseModel):
    id: int
    marketplace_id: int
    url: str
    status: MirrorStatus
    priority: int
    verification_source: VerificationSource
    is_official: bool
    avg_response_time: Optional[float]
    success_rate: Optional[float]
    last_check_at: Optional[datetime]
    last_successful_crawl: Optional[datetime]
    discovered_at: datetime
    
    class Config:
        from_attributes = True


class HealthCheckResponse(BaseModel):
    id: int
    marketplace_id: int
    mirror_id: Optional[int]
    check_timestamp: datetime
    is_accessible: bool
    http_status: Optional[int]
    response_time: Optional[float]
    error_message: Optional[str]
    content_signature_match: Optional[bool]
    
    class Config:
        from_attributes = True


class URLChangeResponse(BaseModel):
    id: int
    marketplace_id: int
    change_type: str
    change_timestamp: datetime
    reason: Optional[str]
    initiated_by: str
    
    class Config:
        from_attributes = True


# ==================== Marketplace Endpoints ====================

@router.get("/", response_model=List[MarketplaceResponse])
def list_marketplaces(
    status: Optional[MarketplaceStatus] = None,
    category: Optional[str] = None,
    is_monitored: Optional[bool] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    List all marketplaces with optional filtering
    """
    query = db.query(Marketplace)
    
    if status:
        query = query.filter(Marketplace.status == status)
    if category:
        query = query.filter(Marketplace.category == category)
    if is_monitored is not None:
        query = query.filter(Marketplace.is_monitored == is_monitored)
    
    marketplaces = query.offset(skip).limit(limit).all()
    
    # Enrich with computed fields
    result = []
    for mp in marketplaces:
        result.append({
            "id": mp.id,
            "name": mp.name,
            "category": mp.category,
            "status": mp.status,
            "priority": mp.priority,
            "is_monitored": mp.is_monitored,
            "current_url": mp.current_url,
            "mirror_count": len(mp.mirrors),
            "healthy_mirrors": len([m for m in mp.mirrors if m.status == MirrorStatus.HEALTHY]),
            "last_verified_at": mp.last_verified_at,
            "last_url_change": mp.last_url_change,
            "created_at": mp.created_at
        })
    
    return result


@router.get("/{marketplace_id}", response_model=dict)
def get_marketplace(
    marketplace_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Get detailed information about a specific marketplace
    """
    marketplace = db.query(Marketplace).filter(Marketplace.id == marketplace_id).first()
    
    if not marketplace:
        raise HTTPException(status_code=404, detail="Marketplace not found")
    
    # Get recent health checks
    recent_checks = db.query(MirrorHealthCheck).filter(
        MirrorHealthCheck.marketplace_id == marketplace_id
    ).order_by(desc(MirrorHealthCheck.check_timestamp)).limit(10).all()
    
    # Get URL change history
    recent_changes = db.query(URLChangeLog).filter(
        URLChangeLog.marketplace_id == marketplace_id
    ).order_by(desc(URLChangeLog.change_timestamp)).limit(10).all()
    
    return {
        "id": marketplace.id,
        "name": marketplace.name,
        "primary_url": marketplace.primary_url,
        "current_url": marketplace.current_url,
        "category": marketplace.category,
        "marketplace_type": marketplace.marketplace_type,
        "status": marketplace.status,
        "priority": marketplace.priority,
        "is_monitored": marketplace.is_monitored,
        "enable_mirror_discovery": marketplace.enable_mirror_discovery,
        "auto_switchover": marketplace.auto_switchover,
        "crawl_frequency": marketplace.crawl_frequency,
        "tags": marketplace.tags,
        "notes": marketplace.notes,
        "mirror_count": len(marketplace.mirrors),
        "healthy_mirrors": len([m for m in marketplace.mirrors if m.status == MirrorStatus.HEALTHY]),
        "last_verified_at": marketplace.last_verified_at,
        "last_url_change": marketplace.last_url_change,
        "created_at": marketplace.created_at,
        "recent_health_checks": [
            {
                "timestamp": check.check_timestamp,
                "is_accessible": check.is_accessible,
                "response_time": check.response_time,
                "http_status": check.http_status
            } for check in recent_checks
        ],
        "recent_changes": [
            {
                "timestamp": change.change_timestamp,
                "type": change.change_type,
                "reason": change.reason,
                "initiated_by": change.initiated_by
            } for change in recent_changes
        ]
    }


@router.post("/", response_model=MarketplaceResponse)
def create_marketplace(
    marketplace: MarketplaceCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Create a new marketplace
    """
    # Check if marketplace already exists
    existing = db.query(Marketplace).filter(Marketplace.name == marketplace.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="Marketplace with this name already exists")
    
    new_marketplace = Marketplace(
        name=marketplace.name,
        primary_url=marketplace.primary_url,
        category=marketplace.category,
        marketplace_type=marketplace.marketplace_type,
        language=marketplace.language,
        region=marketplace.region,
        priority=marketplace.priority,
        crawl_frequency=marketplace.crawl_frequency,
        enable_mirror_discovery=marketplace.enable_mirror_discovery,
        auto_switchover=marketplace.auto_switchover,
        dread_thread_url=marketplace.dread_thread_url,
        telegram_channel=marketplace.telegram_channel,
        tags=marketplace.tags,
        notes=marketplace.notes,
        status=MarketplaceStatus.ACTIVE,
        is_monitored=True,
        created_at=datetime.now(timezone.utc)
    )
    
    db.add(new_marketplace)
    db.commit()
    db.refresh(new_marketplace)
    
    return {
        "id": new_marketplace.id,
        "name": new_marketplace.name,
        "category": new_marketplace.category,
        "status": new_marketplace.status,
        "priority": new_marketplace.priority,
        "is_monitored": new_marketplace.is_monitored,
        "current_url": new_marketplace.current_url,
        "mirror_count": 0,
        "healthy_mirrors": 0,
        "last_verified_at": None,
        "last_url_change": None,
        "created_at": new_marketplace.created_at
    }


@router.put("/{marketplace_id}", response_model=MarketplaceResponse)
def update_marketplace(
    marketplace_id: int,
    updates: MarketplaceUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Update marketplace details
    """
    marketplace = db.query(Marketplace).filter(Marketplace.id == marketplace_id).first()
    
    if not marketplace:
        raise HTTPException(status_code=404, detail="Marketplace not found")
    
    # Track URL changes
    old_url = marketplace.primary_url if updates.primary_url else None
    
    # Apply updates
    for field, value in updates.dict(exclude_unset=True).items():
        setattr(marketplace, field, value)
    
    # Log URL change
    if old_url and updates.primary_url:
        change_log = URLChangeLog(
            marketplace_id=marketplace_id,
            change_type="primary_update",
            old_url=old_url,
            new_url=updates.primary_url,
            reason="Manual update via API",
            initiated_by=current_user.username,
            change_timestamp=datetime.now(timezone.utc)
        )
        db.add(change_log)
        marketplace.last_url_change = datetime.now(timezone.utc)
    
    db.commit()
    db.refresh(marketplace)
    
    return {
        "id": marketplace.id,
        "name": marketplace.name,
        "category": marketplace.category,
        "status": marketplace.status,
        "priority": marketplace.priority,
        "is_monitored": marketplace.is_monitored,
        "current_url": marketplace.current_url,
        "mirror_count": len(marketplace.mirrors),
        "healthy_mirrors": len([m for m in marketplace.mirrors if m.status == MirrorStatus.HEALTHY]),
        "last_verified_at": marketplace.last_verified_at,
        "last_url_change": marketplace.last_url_change,
        "created_at": marketplace.created_at
    }


@router.delete("/{marketplace_id}")
def delete_marketplace(
    marketplace_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Delete a marketplace and all associated data
    """
    marketplace = db.query(Marketplace).filter(Marketplace.id == marketplace_id).first()
    
    if not marketplace:
        raise HTTPException(status_code=404, detail="Marketplace not found")
    
    db.delete(marketplace)
    db.commit()
    
    return {"message": f"Marketplace '{marketplace.name}' deleted successfully"}


# ==================== Mirror Endpoints ====================

@router.get("/{marketplace_id}/mirrors", response_model=List[MirrorResponse])
def list_mirrors(
    marketplace_id: int,
    status: Optional[MirrorStatus] = None,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    List all mirrors for a marketplace
    """
    query = db.query(MarketplaceMirror).filter(
        MarketplaceMirror.marketplace_id == marketplace_id
    )
    
    if status:
        query = query.filter(MarketplaceMirror.status == status)
    
    mirrors = query.all()
    
    return [
        {
            "id": m.id,
            "marketplace_id": m.marketplace_id,
            "url": m.url,
            "status": m.status,
            "priority": m.priority,
            "verification_source": m.verification_source,
            "is_official": m.is_official,
            "avg_response_time": m.avg_response_time,
            "success_rate": m.success_rate,
            "last_check_at": m.last_check_at,
            "last_successful_crawl": m.last_successful_crawl,
            "discovered_at": m.discovered_at
        } for m in mirrors
    ]


@router.post("/{marketplace_id}/mirrors", response_model=MirrorResponse)
def add_mirror(
    marketplace_id: int,
    mirror: MirrorCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Add a new mirror for a marketplace
    """
    marketplace = db.query(Marketplace).filter(Marketplace.id == marketplace_id).first()
    
    if not marketplace:
        raise HTTPException(status_code=404, detail="Marketplace not found")
    
    new_mirror = MarketplaceMirror(
        marketplace_id=marketplace_id,
        url=mirror.url,
        verification_source=mirror.verification_source,
        verified_by=mirror.verified_by or current_user.username,
        is_official=mirror.is_official,
        priority=mirror.priority,
        status=MirrorStatus.UNVERIFIED,
        notes=mirror.notes,
        discovered_at=datetime.now(timezone.utc)
    )
    
    db.add(new_mirror)
    
    # Log the addition
    change_log = URLChangeLog(
        marketplace_id=marketplace_id,
        change_type="mirror_added",
        new_url=mirror.url,
        reason=f"Manual addition via API by {current_user.username}",
        initiated_by=current_user.username,
        change_timestamp=datetime.now(timezone.utc)
    )
    db.add(change_log)
    
    db.commit()
    db.refresh(new_mirror)
    
    return {
        "id": new_mirror.id,
        "marketplace_id": new_mirror.marketplace_id,
        "url": new_mirror.url,
        "status": new_mirror.status,
        "priority": new_mirror.priority,
        "verification_source": new_mirror.verification_source,
        "is_official": new_mirror.is_official,
        "avg_response_time": None,
        "success_rate": None,
        "last_check_at": None,
        "last_successful_crawl": None,
        "discovered_at": new_mirror.discovered_at
    }


@router.put("/mirrors/{mirror_id}", response_model=MirrorResponse)
def update_mirror(
    mirror_id: int,
    updates: MirrorUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Update mirror status or priority
    """
    mirror = db.query(MarketplaceMirror).filter(MarketplaceMirror.id == mirror_id).first()
    
    if not mirror:
        raise HTTPException(status_code=404, detail="Mirror not found")
    
    for field, value in updates.dict(exclude_unset=True).items():
        setattr(mirror, field, value)
    
    if updates.status == MirrorStatus.HEALTHY:
        mirror.verified_at = datetime.now(timezone.utc)
    
    db.commit()
    db.refresh(mirror)
    
    return {
        "id": mirror.id,
        "marketplace_id": mirror.marketplace_id,
        "url": mirror.url,
        "status": mirror.status,
        "priority": mirror.priority,
        "verification_source": mirror.verification_source,
        "is_official": mirror.is_official,
        "avg_response_time": mirror.avg_response_time,
        "success_rate": mirror.success_rate,
        "last_check_at": mirror.last_check_at,
        "last_successful_crawl": mirror.last_successful_crawl,
        "discovered_at": mirror.discovered_at
    }


@router.delete("/mirrors/{mirror_id}")
def delete_mirror(
    mirror_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Delete a mirror
    """
    mirror = db.query(MarketplaceMirror).filter(MarketplaceMirror.id == mirror_id).first()
    
    if not mirror:
        raise HTTPException(status_code=404, detail="Mirror not found")
    
    # Log the removal
    change_log = URLChangeLog(
        marketplace_id=mirror.marketplace_id,
        change_type="mirror_removed",
        old_url=mirror.url,
        reason=f"Removed via API by {current_user.username}",
        initiated_by=current_user.username,
        change_timestamp=datetime.now(timezone.utc)
    )
    db.add(change_log)
    
    db.delete(mirror)
    db.commit()
    
    return {"message": "Mirror deleted successfully"}


# ==================== Health & Status Endpoints ====================

@router.post("/{marketplace_id}/check-health")
def trigger_health_check(
    marketplace_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Manually trigger a health check for a marketplace
    """
    marketplace = db.query(Marketplace).filter(Marketplace.id == marketplace_id).first()
    
    if not marketplace:
        raise HTTPException(status_code=404, detail="Marketplace not found")
    
    # Check primary URL
    primary_check = check_url_health(marketplace.primary_url, marketplace_id, None, db)
    
    # Check all mirrors
    mirror_checks = []
    for mirror in marketplace.mirrors:
        mirror_check = check_url_health(mirror.url, marketplace_id, mirror.id, db)
        mirror_checks.append({
            "mirror_id": mirror.id,
            "url": mirror.url,
            "is_accessible": mirror_check.is_accessible,
            "response_time": mirror_check.response_time
        })
    
    return {
        "marketplace_id": marketplace_id,
        "primary_check": {
            "is_accessible": primary_check.is_accessible,
            "response_time": primary_check.response_time,
            "http_status": primary_check.http_status
        },
        "mirror_checks": mirror_checks,
        "timestamp": datetime.now(timezone.utc)
    }


@router.post("/{marketplace_id}/switchover")
def manual_switchover(
    marketplace_id: int,
    mirror_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Manually switch marketplace to use a different mirror
    If mirror_id not provided, automatically selects best available mirror
    """
    marketplace = db.query(Marketplace).filter(Marketplace.id == marketplace_id).first()
    
    if not marketplace:
        raise HTTPException(status_code=404, detail="Marketplace not found")
    
    if mirror_id:
        mirror = db.query(MarketplaceMirror).filter(
            MarketplaceMirror.id == mirror_id,
            MarketplaceMirror.marketplace_id == marketplace_id
        ).first()
        
        if not mirror:
            raise HTTPException(status_code=404, detail="Mirror not found")
    else:
        mirror = find_best_mirror(marketplace)
        if not mirror:
            raise HTTPException(status_code=400, detail="No healthy mirrors available")
    
    perform_switchover(
        marketplace, 
        mirror, 
        f"Manual switchover by {current_user.username}", 
        db
    )
    
    return {
        "message": "Switchover complete",
        "new_url": mirror.url,
        "marketplace_id": marketplace_id,
        "timestamp": datetime.now(timezone.utc)
    }


@router.get("/{marketplace_id}/health-history", response_model=List[HealthCheckResponse])
def get_health_history(
    marketplace_id: int,
    hours: int = Query(default=24, ge=1, le=168),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Get health check history for a marketplace
    """
    cutoff_time = datetime.now(timezone.utc) - timedelta(hours=hours)
    
    checks = db.query(MirrorHealthCheck).filter(
        and_(
            MirrorHealthCheck.marketplace_id == marketplace_id,
            MirrorHealthCheck.check_timestamp >= cutoff_time
        )
    ).order_by(desc(MirrorHealthCheck.check_timestamp)).all()
    
    return [
        {
            "id": check.id,
            "marketplace_id": check.marketplace_id,
            "mirror_id": check.mirror_id,
            "check_timestamp": check.check_timestamp,
            "is_accessible": check.is_accessible,
            "http_status": check.http_status,
            "response_time": check.response_time,
            "error_message": check.error_message,
            "content_signature_match": check.content_signature_match
        } for check in checks
    ]


@router.get("/{marketplace_id}/changelog", response_model=List[URLChangeResponse])
def get_changelog(
    marketplace_id: int,
    limit: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Get URL change history for a marketplace
    """
    changes = db.query(URLChangeLog).filter(
        URLChangeLog.marketplace_id == marketplace_id
    ).order_by(desc(URLChangeLog.change_timestamp)).limit(limit).all()
    
    return [
        {
            "id": change.id,
            "marketplace_id": change.marketplace_id,
            "change_type": change.change_type,
            "change_timestamp": change.change_timestamp,
            "reason": change.reason,
            "initiated_by": change.initiated_by
        } for change in changes
    ]


# ==================== Analytics Endpoints ====================

@router.get("/stats/overview")
def get_overview_stats(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Get overview statistics for all marketplaces
    """
    total_marketplaces = db.query(Marketplace).count()
    active_marketplaces = db.query(Marketplace).filter(
        Marketplace.status == MarketplaceStatus.ACTIVE
    ).count()
    total_mirrors = db.query(MarketplaceMirror).count()
    healthy_mirrors = db.query(MarketplaceMirror).filter(
        MarketplaceMirror.status == MirrorStatus.HEALTHY
    ).count()
    
    # Health checks in last 24 hours
    cutoff = datetime.now(timezone.utc) - timedelta(hours=24)
    recent_checks = db.query(MirrorHealthCheck).filter(
        MirrorHealthCheck.check_timestamp >= cutoff
    ).count()
    
    successful_checks = db.query(MirrorHealthCheck).filter(
        and_(
            MirrorHealthCheck.check_timestamp >= cutoff,
            MirrorHealthCheck.is_accessible == True
        )
    ).count()
    
    return {
        "total_marketplaces": total_marketplaces,
        "active_marketplaces": active_marketplaces,
        "offline_marketplaces": total_marketplaces - active_marketplaces,
        "total_mirrors": total_mirrors,
        "healthy_mirrors": healthy_mirrors,
        "degraded_mirrors": total_mirrors - healthy_mirrors,
        "health_checks_24h": recent_checks,
        "successful_checks_24h": successful_checks,
        "success_rate_24h": (successful_checks / recent_checks * 100) if recent_checks > 0 else 0,
        "timestamp": datetime.now(timezone.utc)
    }
