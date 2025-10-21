"""
Enhanced database models for marketplace mirror management system
Supports automatic URL rotation, mirror discovery, and health monitoring
"""

from sqlalchemy import (
    Column, Integer, String, Boolean, DateTime, Text, 
    ForeignKey, Float, Enum, JSON, Index
)
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from cryptography.fernet import Fernet
import os
import enum

from backend.database import Base


# Encryption key for sensitive URL storage
ENCRYPTION_KEY = os.getenv('URL_ENCRYPTION_KEY', Fernet.generate_key())
cipher = Fernet(ENCRYPTION_KEY)


class MarketplaceStatus(str, enum.Enum):
    """Marketplace operational status"""
    ACTIVE = "active"
    OFFLINE = "offline"
    SEIZED = "seized"
    EXIT_SCAM = "exit_scam"
    UNKNOWN = "unknown"


class MirrorStatus(str, enum.Enum):
    """Mirror health status"""
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    OFFLINE = "offline"
    UNVERIFIED = "unverified"


class VerificationSource(str, enum.Enum):
    """Source of mirror verification"""
    MANUAL = "manual"
    DREAD_FORUM = "dread_forum"
    TELEGRAM = "telegram"
    OFFICIAL_SITE = "official_site"
    CRAWLER_DISCOVERY = "crawler_discovery"


class Marketplace(Base):
    """
    Master table for dark web marketplaces and forums
    """
    __tablename__ = "marketplaces"
    
    id = Column(Integer, primary_key=True)
    name = Column(String(255), unique=True, nullable=False, index=True)
    
    # Encrypted primary URL
    primary_url_encrypted = Column(Text, nullable=False)
    
    # Marketplace metadata
    category = Column(String(100), nullable=False, index=True)  # marketplace, forum, service
    marketplace_type = Column(String(100))  # drugs, fraud, hacking, general, etc.
    language = Column(String(50), default="english")
    region = Column(String(100))  # international, russian, german, etc.
    
    # Status and priority
    status = Column(Enum(MarketplaceStatus), default=MarketplaceStatus.ACTIVE, index=True)
    priority = Column(Integer, default=5)  # 1-10, higher = more frequent crawls
    is_monitored = Column(Boolean, default=True, index=True)
    
    # Auto-discovery settings
    enable_mirror_discovery = Column(Boolean, default=True)
    auto_switchover = Column(Boolean, default=True)  # Auto switch to healthy mirrors
    
    # Discovery sources
    dread_thread_url = Column(Text)  # Encrypted Dread announcement thread URL
    telegram_channel = Column(String(255))
    official_clearnet = Column(String(500))
    
    # Crawl configuration
    crawl_frequency = Column(Integer, default=21600)  # seconds (6 hours default)
    crawl_depth = Column(Integer, default=3)
    max_pages = Column(Integer, default=100)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    last_verified_at = Column(DateTime(timezone=True))
    last_url_change = Column(DateTime(timezone=True))
    
    # Additional metadata
    tags = Column(JSON)  # e.g., {"verified": true, "escrow": true, "pgp": true}
    notes = Column(Text)
    
    # Relationships
    mirrors = relationship("MarketplaceMirror", back_populates="marketplace", cascade="all, delete-orphan")
    health_checks = relationship("MirrorHealthCheck", back_populates="marketplace", cascade="all, delete-orphan")
    url_changes = relationship("URLChangeLog", back_populates="marketplace", cascade="all, delete-orphan")
    
    # Indexes
    __table_args__ = (
        Index('idx_marketplace_status_priority', 'status', 'priority'),
        Index('idx_marketplace_category', 'category', 'is_monitored'),
    )
    
    @property
    def primary_url(self):
        """Decrypt primary URL"""
        if self.primary_url_encrypted:
            return cipher.decrypt(self.primary_url_encrypted.encode()).decode()
        return None
    
    @primary_url.setter
    def primary_url(self, value):
        """Encrypt and store URL"""
        if value:
            self.primary_url_encrypted = cipher.encrypt(value.encode()).decode()
    
    @property
    def current_url(self):
        """Get the currently active URL (primary or best mirror)"""
        # Check if primary is healthy
        if self.status == MarketplaceStatus.ACTIVE and self.primary_url:
            return self.primary_url
        
        # Find healthiest mirror
        healthy_mirrors = [m for m in self.mirrors if m.status == MirrorStatus.HEALTHY]
        if healthy_mirrors:
            # Sort by priority and response time
            healthy_mirrors.sort(key=lambda m: (m.priority, m.avg_response_time or 999))
            return healthy_mirrors[0].url
        
        return self.primary_url
    
    def __repr__(self):
        return f"<Marketplace(id={self.id}, name='{self.name}', status='{self.status}')>"


class MarketplaceMirror(Base):
    """
    Mirror/alternative URLs for marketplaces
    Supports automatic failover and load balancing
    """
    __tablename__ = "marketplace_mirrors"
    
    id = Column(Integer, primary_key=True)
    marketplace_id = Column(Integer, ForeignKey("marketplaces.id", ondelete="CASCADE"), nullable=False)
    
    # Encrypted mirror URL
    url_encrypted = Column(Text, nullable=False)
    
    # Mirror metadata
    status = Column(Enum(MirrorStatus), default=MirrorStatus.UNVERIFIED, index=True)
    priority = Column(Integer, default=5)  # 1-10, higher = preferred for crawling
    
    # Verification
    verification_source = Column(Enum(VerificationSource), nullable=False)
    verified_by = Column(String(100))  # username or system
    is_official = Column(Boolean, default=False)  # Confirmed by marketplace admins
    
    # Performance metrics
    avg_response_time = Column(Float)  # milliseconds
    success_rate = Column(Float)  # 0.0 to 1.0
    uptime_percentage = Column(Float)
    
    # Health tracking
    last_check_at = Column(DateTime(timezone=True))
    last_successful_crawl = Column(DateTime(timezone=True))
    consecutive_failures = Column(Integer, default=0)
    
    # Timestamps
    discovered_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    verified_at = Column(DateTime(timezone=True))
    last_active_at = Column(DateTime(timezone=True))
    
    # Additional data
    notes = Column(Text)
    extra_data = Column(JSON)  # Custom key-value pairs (renamed from metadata to avoid SQLAlchemy conflict)
    
    # Relationships
    marketplace = relationship("Marketplace", back_populates="mirrors")
    
    # Indexes
    __table_args__ = (
        Index('idx_mirror_marketplace_status', 'marketplace_id', 'status'),
        Index('idx_mirror_priority', 'priority', 'status'),
    )
    
    @property
    def url(self):
        """Decrypt mirror URL"""
        if self.url_encrypted:
            return cipher.decrypt(self.url_encrypted.encode()).decode()
        return None
    
    @url.setter
    def url(self, value):
        """Encrypt and store URL"""
        if value:
            self.url_encrypted = cipher.encrypt(value.encode()).decode()
    
    def __repr__(self):
        return f"<MarketplaceMirror(id={self.id}, marketplace_id={self.marketplace_id}, status='{self.status}')>"


class MirrorHealthCheck(Base):
    """
    Historical health check data for marketplace URLs and mirrors
    """
    __tablename__ = "mirror_health_checks"
    
    id = Column(Integer, primary_key=True)
    marketplace_id = Column(Integer, ForeignKey("marketplaces.id", ondelete="CASCADE"), nullable=False)
    mirror_id = Column(Integer, ForeignKey("marketplace_mirrors.id", ondelete="SET NULL"))
    
    # Check details
    url_checked = Column(Text)  # Encrypted URL that was checked
    check_timestamp = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), index=True)
    
    # Results
    is_accessible = Column(Boolean, nullable=False)
    http_status = Column(Integer)
    response_time = Column(Float)  # milliseconds
    
    # Error details
    error_message = Column(Text)
    error_type = Column(String(100))  # timeout, connection, ssl, content, etc.
    
    # Content validation
    content_signature_match = Column(Boolean)  # Does page match known marketplace signature?
    title_match = Column(Boolean)
    expected_elements_found = Column(Integer)  # Count of expected DOM elements
    
    # Tor circuit info
    exit_node_ip = Column(String(50))
    circuit_id = Column(String(100))
    
    # Additional data
    extra_data = Column(JSON)  # Renamed from metadata
    
    # Relationships
    marketplace = relationship("Marketplace", back_populates="health_checks")
    
    # Indexes
    __table_args__ = (
        Index('idx_health_check_timestamp', 'check_timestamp'),
        Index('idx_health_check_marketplace', 'marketplace_id', 'check_timestamp'),
    )
    
    def __repr__(self):
        return f"<MirrorHealthCheck(id={self.id}, marketplace_id={self.marketplace_id}, accessible={self.is_accessible})>"


class URLChangeLog(Base):
    """
    Audit log for all marketplace URL changes and mirror switchovers
    """
    __tablename__ = "url_change_logs"
    
    id = Column(Integer, primary_key=True)
    marketplace_id = Column(Integer, ForeignKey("marketplaces.id", ondelete="CASCADE"), nullable=False)
    
    # Change details
    change_type = Column(String(50), nullable=False)  # primary_update, mirror_added, mirror_removed, switchover
    change_timestamp = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), index=True)
    
    # Old and new values
    old_url = Column(Text)  # Encrypted
    new_url = Column(Text)  # Encrypted
    
    # Context
    reason = Column(String(255))  # "Primary URL offline", "New mirror discovered", etc.
    initiated_by = Column(String(100))  # system, admin username, or automation source
    
    # Impact
    affected_crawl_tasks = Column(Integer)
    notifications_sent = Column(Integer)
    
    # Additional data
    extra_data = Column(JSON)  # Renamed from metadata
    notes = Column(Text)
    
    # Relationships
    marketplace = relationship("Marketplace", back_populates="url_changes")
    
    # Indexes
    __table_args__ = (
        Index('idx_url_change_marketplace', 'marketplace_id', 'change_timestamp'),
        Index('idx_url_change_type', 'change_type', 'change_timestamp'),
    )
    
    def __repr__(self):
        return f"<URLChangeLog(id={self.id}, marketplace_id={self.marketplace_id}, type='{self.change_type}')>"


class MirrorDiscoverySource(Base):
    """
    Trusted sources for discovering new marketplace mirrors
    """
    __tablename__ = "mirror_discovery_sources"
    
    id = Column(Integer, primary_key=True)
    
    # Source details
    name = Column(String(255), unique=True, nullable=False)
    source_type = Column(Enum(VerificationSource), nullable=False)
    url = Column(Text)  # Encrypted URL of the source (Dread thread, Telegram, etc.)
    
    # Configuration
    is_active = Column(Boolean, default=True, index=True)
    check_frequency = Column(Integer, default=3600)  # seconds (1 hour default)
    priority = Column(Integer, default=5)
    
    # Scraping config
    scrape_pattern = Column(Text)  # Regex or CSS selector to find mirrors
    verification_required = Column(Boolean, default=True)
    
    # Trust metrics
    accuracy_rate = Column(Float)  # Historical accuracy of discovered mirrors
    total_discoveries = Column(Integer, default=0)
    verified_discoveries = Column(Integer, default=0)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    last_checked_at = Column(DateTime(timezone=True))
    last_discovery_at = Column(DateTime(timezone=True))
    
    # Additional data
    extra_data = Column(JSON)  # Renamed from metadata
    notes = Column(Text)
    
    def __repr__(self):
        return f"<MirrorDiscoverySource(id={self.id}, name='{self.name}', type='{self.source_type}')>"
