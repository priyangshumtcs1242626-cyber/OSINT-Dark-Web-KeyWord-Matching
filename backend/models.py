"""
Database models for Dark Web Intelligence System
"""

from sqlalchemy import (
    Column, Integer, String, Text, Boolean, DateTime, JSON, 
    ForeignKey, Enum, Float, Index, UniqueConstraint
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime
import enum

from backend.database import Base


class UserRole(str, enum.Enum):
    """User role enumeration"""
    ADMIN = "admin"
    ANALYST = "analyst"
    VIEWER = "viewer"


class ThreatLevel(str, enum.Enum):
    """Threat level enumeration"""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


class TargetType(str, enum.Enum):
    """Monitoring target type"""
    MARKETPLACE = "marketplace"
    FORUM = "forum"
    PASTE_SITE = "paste_site"
    LEAK_SITE = "leak_site"
    OTHER = "other"


class PatternType(str, enum.Enum):
    """Watchlist pattern type"""
    KEYWORD = "keyword"
    REGEX = "regex"
    WILDCARD = "wildcard"


class AlertStatus(str, enum.Enum):
    """Alert status"""
    NEW = "new"
    REVIEWING = "reviewing"
    VALIDATED = "validated"
    FALSE_POSITIVE = "false_positive"
    RESOLVED = "resolved"


class User(Base):
    """User model"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(100))
    role = Column(Enum(UserRole), default=UserRole.ANALYST, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    last_login = Column(DateTime(timezone=True))
    
    # Relationships
    watchlists = relationship("Watchlist", back_populates="user", cascade="all, delete-orphan")
    alerts = relationship("Alert", back_populates="assigned_to")
    audit_logs = relationship("AuditLog", back_populates="user")


class MonitoringTarget(Base):
    """Dark web monitoring target"""
    __tablename__ = "monitoring_targets"
    
    id = Column(Integer, primary_key=True, index=True)
    url = Column(String(500), unique=True, nullable=False, index=True)
    name = Column(String(200), nullable=False)
    target_type = Column(Enum(TargetType), nullable=False)
    description = Column(Text)
    is_active = Column(Boolean, default=True, nullable=False)
    crawl_frequency = Column(Integer, default=3600)  # seconds
    last_crawled_at = Column(DateTime(timezone=True))
    last_successful_crawl = Column(DateTime(timezone=True))
    crawl_error_count = Column(Integer, default=0)
    requires_login = Column(Boolean, default=False)
    login_credentials = Column(JSON)  # Encrypted
    metadata_ = Column('metadata', JSON)  # Additional settings (attribute name metadata_ to avoid conflict)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    created_by = Column(Integer, ForeignKey("users.id"))
    
    # Relationships
    findings = relationship("Finding", back_populates="target", cascade="all, delete-orphan")
    crawl_logs = relationship("CrawlLog", back_populates="target", cascade="all, delete-orphan")
    
    __table_args__ = (
        Index('idx_target_active_type', 'is_active', 'target_type'),
    )


class Watchlist(Base):
    """User watchlist with patterns to monitor"""
    __tablename__ = "watchlists"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    description = Column(Text)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    is_shared = Column(Boolean, default=False)  # Team watchlist
    priority = Column(Integer, default=1)  # 1-5, higher = more important
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="watchlists")
    patterns = relationship("WatchlistPattern", back_populates="watchlist", cascade="all, delete-orphan")
    alerts = relationship("Alert", back_populates="watchlist")
    
    __table_args__ = (
        Index('idx_watchlist_user_active', 'user_id', 'is_active'),
    )


class WatchlistPattern(Base):
    """Individual pattern in a watchlist"""
    __tablename__ = "watchlist_patterns"
    
    id = Column(Integer, primary_key=True, index=True)
    watchlist_id = Column(Integer, ForeignKey("watchlists.id"), nullable=False)
    pattern_type = Column(Enum(PatternType), nullable=False)
    pattern_value = Column(Text, nullable=False)
    case_sensitive = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
    notes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    watchlist = relationship("Watchlist", back_populates="patterns")
    
    __table_args__ = (
        Index('idx_pattern_watchlist_active', 'watchlist_id', 'is_active'),
    )


class Finding(Base):
    """Discovered match from crawling"""
    __tablename__ = "findings"
    
    id = Column(Integer, primary_key=True, index=True)
    target_id = Column(Integer, ForeignKey("monitoring_targets.id"), nullable=False)
    url = Column(String(1000), nullable=False)
    title = Column(String(500))
    content = Column(Text, nullable=False)
    author = Column(String(200))
    post_date = Column(DateTime(timezone=True))
    section = Column(String(200))  # Forum section/category
    matched_patterns = Column(JSON)  # List of matched pattern IDs and values
    metadata_ = Column('metadata', JSON)  # Author info, crypto addresses, etc. (attribute metadata_)
    raw_html_path = Column(String(500))  # Path to stored HTML
    screenshot_path = Column(String(500))  # Path to screenshot
    discovered_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    target = relationship("MonitoringTarget", back_populates="findings")
    alerts = relationship("Alert", back_populates="finding", cascade="all, delete-orphan")
    classification = relationship("ThreatClassification", back_populates="finding", uselist=False)
    
    __table_args__ = (
        Index('idx_finding_target_date', 'target_id', 'discovered_at'),
        Index('idx_finding_url', 'url'),
    )


class ThreatClassification(Base):
    """NLP-based classification of findings"""
    __tablename__ = "threat_classifications"
    
    id = Column(Integer, primary_key=True, index=True)
    finding_id = Column(Integer, ForeignKey("findings.id"), unique=True, nullable=False)
    threat_type = Column(String(100))  # credential_leak, exploit_sale, etc.
    threat_level = Column(Enum(ThreatLevel), nullable=False)
    sentiment = Column(String(50))  # urgent, informational, sales_pitch
    confidence_score = Column(Float)  # 0.0 - 1.0
    key_phrases = Column(JSON)  # Extracted important phrases
    entities = Column(JSON)  # Named entities (emails, IPs, etc.)
    classification_details = Column(JSON)  # Full NLP results
    model_version = Column(String(50))
    classified_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    finding = relationship("Finding", back_populates="classification")
    
    __table_args__ = (
        Index('idx_classification_threat_level', 'threat_level'),
    )


class Alert(Base):
    """Generated alert from finding"""
    __tablename__ = "alerts"
    
    id = Column(Integer, primary_key=True, index=True)
    finding_id = Column(Integer, ForeignKey("findings.id"), nullable=False)
    watchlist_id = Column(Integer, ForeignKey("watchlists.id"), nullable=False)
    status = Column(Enum(AlertStatus), default=AlertStatus.NEW, nullable=False)
    severity = Column(Enum(ThreatLevel), nullable=False)
    title = Column(String(500), nullable=False)
    description = Column(Text)
    assigned_to_id = Column(Integer, ForeignKey("users.id"))
    notified_at = Column(DateTime(timezone=True))
    reviewed_at = Column(DateTime(timezone=True))
    resolved_at = Column(DateTime(timezone=True))
    resolution_notes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    finding = relationship("Finding", back_populates="alerts")
    watchlist = relationship("Watchlist", back_populates="alerts")
    assigned_to = relationship("User", back_populates="alerts")
    notifications = relationship("Notification", back_populates="alert", cascade="all, delete-orphan")
    
    __table_args__ = (
        Index('idx_alert_status_severity', 'status', 'severity'),
        Index('idx_alert_assigned', 'assigned_to_id', 'status'),
    )


class Notification(Base):
    """Notification delivery log"""
    __tablename__ = "notifications"
    
    id = Column(Integer, primary_key=True, index=True)
    alert_id = Column(Integer, ForeignKey("alerts.id"), nullable=False)
    channel = Column(String(50), nullable=False)  # email, sms, webhook, slack
    recipient = Column(String(255), nullable=False)
    status = Column(String(50), nullable=False)  # sent, failed, pending
    error_message = Column(Text)
    sent_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    alert = relationship("Alert", back_populates="notifications")
    
    __table_args__ = (
        Index('idx_notification_alert_status', 'alert_id', 'status'),
    )


class CrawlLog(Base):
    """Crawler execution log"""
    __tablename__ = "crawl_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    target_id = Column(Integer, ForeignKey("monitoring_targets.id"), nullable=False)
    status = Column(String(50), nullable=False)  # success, failed, partial
    pages_crawled = Column(Integer, default=0)
    findings_count = Column(Integer, default=0)
    error_message = Column(Text)
    tor_circuit_id = Column(String(100))
    started_at = Column(DateTime(timezone=True), nullable=False)
    completed_at = Column(DateTime(timezone=True))
    duration_seconds = Column(Integer)
    
    # Relationships
    target = relationship("MonitoringTarget", back_populates="crawl_logs")
    
    __table_args__ = (
        Index('idx_crawl_target_status', 'target_id', 'status'),
        Index('idx_crawl_started', 'started_at'),
    )


class AuditLog(Base):
    """Security and compliance audit log"""
    __tablename__ = "audit_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    action = Column(String(100), nullable=False, index=True)
    resource_type = Column(String(50))
    resource_id = Column(Integer)
    details = Column(JSON)
    ip_address = Column(String(45))
    user_agent = Column(String(500))
    timestamp = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    
    # Relationships
    user = relationship("User", back_populates="audit_logs")
    
    __table_args__ = (
        Index('idx_audit_user_action', 'user_id', 'action'),
        Index('idx_audit_timestamp', 'timestamp'),
    )
