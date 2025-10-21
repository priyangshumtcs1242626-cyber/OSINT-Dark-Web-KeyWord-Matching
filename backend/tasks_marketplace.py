"""
Celery tasks for marketplace mirror management
- Automatic health checks
- Mirror discovery from trusted sources
- URL change detection and notifications
"""

from datetime import datetime, timezone, timedelta
from sqlalchemy import and_, or_
import requests
import re
import time
from bs4 import BeautifulSoup

from backend.database import SessionLocal
from backend.models_marketplace import (
    Marketplace, MarketplaceMirror, MirrorHealthCheck, URLChangeLog,
    MirrorDiscoverySource, MarketplaceStatus, MirrorStatus, VerificationSource
)
from backend.tor.controller import TorController
from backend.utils.logger import setup_logger
from backend.notifications.service import send_notification

logger = setup_logger(__name__)

# Import celery_app from main tasks module to ensure same instance
# This prevents the tasks from being registered on a separate app
def get_celery_app():
    """Lazy import to avoid circular dependency"""
    from backend.crawler.tasks import celery_app
    return celery_app


@get_celery_app().task(bind=True, name="check_all_mirrors_health")
def check_all_mirrors_health(self):
    """
    Periodic task to check health of all marketplace URLs and mirrors
    Runs every 15 minutes
    """
    db = SessionLocal()
    try:
        logger.info("Starting comprehensive mirror health check")
        
        # Get all active marketplaces
        marketplaces = db.query(Marketplace).filter(
            Marketplace.is_monitored == True,
            Marketplace.status != MarketplaceStatus.SEIZED
        ).all()
        
        checked_count = 0
        failed_count = 0
        switchover_count = 0
        
        for marketplace in marketplaces:
            try:
                # Check primary URL
                primary_health = check_url_health(marketplace.primary_url, marketplace.id, None, db)
                
                # Check all mirrors
                for mirror in marketplace.mirrors:
                    if mirror.status != MirrorStatus.OFFLINE:
                        mirror_health = check_url_health(mirror.url, marketplace.id, mirror.id, db)
                        
                        # Update mirror status based on health check
                        if mirror_health.is_accessible:
                            mirror.last_successful_crawl = datetime.now(timezone.utc)
                            mirror.consecutive_failures = 0
                            if mirror.status == MirrorStatus.UNVERIFIED:
                                mirror.status = MirrorStatus.HEALTHY
                                mirror.verified_at = datetime.now(timezone.utc)
                        else:
                            mirror.consecutive_failures += 1
                            if mirror.consecutive_failures >= 5:
                                mirror.status = MirrorStatus.OFFLINE
                                logger.warning(f"Mirror {mirror.id} marked offline after 5 failures")
                        
                        checked_count += 1
                
                # Auto-switchover logic
                if marketplace.auto_switchover and not primary_health.is_accessible:
                    best_mirror = find_best_mirror(marketplace)
                    if best_mirror:
                        perform_switchover(marketplace, best_mirror, "Primary URL offline", db)
                        switchover_count += 1
                
                # Update marketplace status
                all_urls_down = not primary_health.is_accessible and all(
                    m.status == MirrorStatus.OFFLINE for m in marketplace.mirrors
                )
                
                if all_urls_down:
                    marketplace.status = MarketplaceStatus.OFFLINE
                    send_notification(
                        "marketplace_all_mirrors_down",
                        {
                            "marketplace_name": marketplace.name,
                            "marketplace_id": marketplace.id,
                            "check_time": datetime.now(timezone.utc).isoformat()
                        }
                    )
                    failed_count += 1
                
                marketplace.last_verified_at = datetime.now(timezone.utc)
                db.commit()
                
            except Exception as e:
                logger.error(f"Error checking marketplace {marketplace.id}: {e}")
                db.rollback()
                continue
        
        logger.info(
            f"Health check complete: {checked_count} URLs checked, "
            f"{failed_count} marketplaces down, {switchover_count} switchovers"
        )
        
        return {
            "checked": checked_count,
            "failed": failed_count,
            "switchovers": switchover_count
        }
        
    except Exception as e:
        logger.error(f"Mirror health check failed: {e}")
        raise
    finally:
        db.close()


def check_url_health(url, marketplace_id, mirror_id, db):
    """
    Check health of a specific URL via Tor
    Returns MirrorHealthCheck object
    """
    health_check = MirrorHealthCheck(
        marketplace_id=marketplace_id,
        mirror_id=mirror_id,
        url_checked=url,
        check_timestamp=datetime.now(timezone.utc)
    )
    
    tor_controller = TorController()
    
    try:
        start_time = time.time()
        
        # Make request via Tor
        session = tor_controller.get_session()
        response = session.get(
            url,
            timeout=30,
            allow_redirects=True,
            verify=False
        )
        
        response_time = (time.time() - start_time) * 1000  # milliseconds
        
        health_check.is_accessible = True
        health_check.http_status = response.status_code
        health_check.response_time = response_time
        
        # Content validation
        if response.status_code == 200:
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Check for common marketplace elements
            health_check.title_match = bool(soup.find('title'))
            
            # Count expected elements (login form, search, categories, etc.)
            expected_elements = 0
            if soup.find('form'):
                expected_elements += 1
            if soup.find('input', {'type': 'password'}):
                expected_elements += 1
            if soup.find('a', href=re.compile(r'(login|register|products|categories)')):
                expected_elements += 1
            
            health_check.expected_elements_found = expected_elements
            health_check.content_signature_match = expected_elements >= 2
        
        logger.info(f"URL check success: {url[:50]}... ({response_time:.0f}ms)")
        
    except requests.exceptions.Timeout:
        health_check.is_accessible = False
        health_check.error_type = "timeout"
        health_check.error_message = "Request timed out after 30 seconds"
        logger.warning(f"URL check timeout: {url[:50]}...")
        
    except requests.exceptions.ConnectionError as e:
        health_check.is_accessible = False
        health_check.error_type = "connection"
        health_check.error_message = str(e)[:500]
        logger.warning(f"URL check connection error: {url[:50]}...")
        
    except Exception as e:
        health_check.is_accessible = False
        health_check.error_type = "unknown"
        health_check.error_message = str(e)[:500]
        logger.error(f"URL check failed: {url[:50]}... - {e}")
    
    # Save health check result
    db.add(health_check)
    db.commit()
    
    return health_check


def find_best_mirror(marketplace):
    """
    Find the best available mirror for a marketplace
    Based on health status, priority, and performance
    """
    healthy_mirrors = [
        m for m in marketplace.mirrors 
        if m.status in [MirrorStatus.HEALTHY, MirrorStatus.DEGRADED]
    ]
    
    if not healthy_mirrors:
        return None
    
    # Sort by priority (desc), then response time (asc)
    healthy_mirrors.sort(
        key=lambda m: (-m.priority, m.avg_response_time or 9999)
    )
    
    return healthy_mirrors[0]


def perform_switchover(marketplace, new_mirror, reason, db):
    """
    Switch marketplace to use a different mirror
    Log the change and send notifications
    """
    old_url = marketplace.primary_url
    new_url = new_mirror.url
    
    # Log the change
    change_log = URLChangeLog(
        marketplace_id=marketplace.id,
        change_type="switchover",
        old_url=old_url,
        new_url=new_url,
        reason=reason,
        initiated_by="system",
        change_timestamp=datetime.now(timezone.utc)
    )
    db.add(change_log)
    
    # Update marketplace primary URL
    marketplace.primary_url = new_url
    marketplace.last_url_change = datetime.now(timezone.utc)
    
    db.commit()
    
    # Send notification
    send_notification(
        "marketplace_url_switchover",
        {
            "marketplace_name": marketplace.name,
            "old_url": old_url,
            "new_url": new_url,
            "reason": reason,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
    )
    
    logger.info(f"Switchover complete for {marketplace.name}: {old_url} → {new_url}")


@get_celery_app().task(bind=True, name="discover_mirrors_from_dread")
def discover_mirrors_from_dread(self):
    """
    Scrape Dread forum for marketplace mirror announcements
    Runs every 1 hour
    """
    db = SessionLocal()
    try:
        logger.info("Starting Dread forum mirror discovery")
        
        # Get all marketplaces with Dread threads configured
        marketplaces = db.query(Marketplace).filter(
            Marketplace.dread_thread_url.isnot(None),
            Marketplace.enable_mirror_discovery == True
        ).all()
        
        discovered_count = 0
        
        for marketplace in marketplaces:
            try:
                mirrors = scrape_dread_thread(marketplace.dread_thread_url)
                
                for mirror_url in mirrors:
                    # Check if mirror already exists
                    existing = db.query(MarketplaceMirror).filter(
                        MarketplaceMirror.marketplace_id == marketplace.id,
                        MarketplaceMirror.url_encrypted == MarketplaceMirror(url=mirror_url).url_encrypted
                    ).first()
                    
                    if not existing:
                        # Add new mirror
                        new_mirror = MarketplaceMirror(
                            marketplace_id=marketplace.id,
                            url=mirror_url,
                            verification_source=VerificationSource.DREAD_FORUM,
                            verified_by="dread_scraper",
                            status=MirrorStatus.UNVERIFIED,
                            priority=7,
                            discovered_at=datetime.now(timezone.utc)
                        )
                        db.add(new_mirror)
                        
                        # Log the discovery
                        change_log = URLChangeLog(
                            marketplace_id=marketplace.id,
                            change_type="mirror_added",
                            new_url=mirror_url,
                            reason="Discovered from Dread forum",
                            initiated_by="dread_scraper",
                            change_timestamp=datetime.now(timezone.utc)
                        )
                        db.add(change_log)
                        
                        discovered_count += 1
                        logger.info(f"New mirror discovered for {marketplace.name}: {mirror_url}")
                        
                        # Send notification
                        send_notification(
                            "new_mirror_discovered",
                            {
                                "marketplace_name": marketplace.name,
                                "mirror_url": mirror_url,
                                "source": "Dread Forum",
                                "timestamp": datetime.now(timezone.utc).isoformat()
                            }
                        )
                
                db.commit()
                
            except Exception as e:
                logger.error(f"Error discovering mirrors for {marketplace.name}: {e}")
                db.rollback()
                continue
        
        logger.info(f"Dread discovery complete: {discovered_count} new mirrors found")
        return {"discovered": discovered_count}
        
    except Exception as e:
        logger.error(f"Dread mirror discovery failed: {e}")
        raise
    finally:
        db.close()


def scrape_dread_thread(thread_url):
    """
    Scrape a Dread forum thread for .onion URLs
    Returns list of discovered mirror URLs
    """
    tor_controller = TorController()
    mirrors = []
    
    try:
        session = tor_controller.get_session()
        response = session.get(thread_url, timeout=30)
        
        if response.status_code == 200:
            # Extract .onion URLs from thread content
            onion_pattern = r'http[s]?://[a-z2-7]{16,56}\.onion[/\w\-\.]*'
            found_urls = re.findall(onion_pattern, response.text, re.IGNORECASE)
            
            # Deduplicate
            mirrors = list(set(found_urls))
            
            logger.info(f"Scraped {len(mirrors)} mirrors from Dread thread")
        
    except Exception as e:
        logger.error(f"Failed to scrape Dread thread: {e}")
    
    return mirrors


@get_celery_app().task(bind=True, name="discover_mirrors_from_telegram")
def discover_mirrors_from_telegram(self):
    """
    Monitor Telegram channels for marketplace mirror announcements
    Requires Telegram API credentials
    Runs every 2 hours
    """
    db = SessionLocal()
    try:
        logger.info("Starting Telegram channel mirror discovery")
        
        # Get marketplaces with Telegram channels
        marketplaces = db.query(Marketplace).filter(
            Marketplace.telegram_channel.isnot(None),
            Marketplace.enable_mirror_discovery == True
        ).all()
        
        discovered_count = 0
        
        for marketplace in marketplaces:
            try:
                # Extract .onion URLs from recent messages
                mirrors = scrape_telegram_channel(marketplace.telegram_channel)
                
                for mirror_url in mirrors:
                    existing = db.query(MarketplaceMirror).filter(
                        MarketplaceMirror.marketplace_id == marketplace.id,
                        MarketplaceMirror.url_encrypted == MarketplaceMirror(url=mirror_url).url_encrypted
                    ).first()
                    
                    if not existing:
                        new_mirror = MarketplaceMirror(
                            marketplace_id=marketplace.id,
                            url=mirror_url,
                            verification_source=VerificationSource.TELEGRAM,
                            verified_by="telegram_scraper",
                            status=MirrorStatus.UNVERIFIED,
                            priority=6,
                            discovered_at=datetime.now(timezone.utc)
                        )
                        db.add(new_mirror)
                        
                        change_log = URLChangeLog(
                            marketplace_id=marketplace.id,
                            change_type="mirror_added",
                            new_url=mirror_url,
                            reason="Discovered from Telegram",
                            initiated_by="telegram_scraper",
                            change_timestamp=datetime.now(timezone.utc)
                        )
                        db.add(change_log)
                        
                        discovered_count += 1
                        
                        send_notification(
                            "new_mirror_discovered",
                            {
                                "marketplace_name": marketplace.name,
                                "mirror_url": mirror_url,
                                "source": "Telegram",
                                "timestamp": datetime.now(timezone.utc).isoformat()
                            }
                        )
                
                db.commit()
                
            except Exception as e:
                logger.error(f"Error discovering Telegram mirrors for {marketplace.name}: {e}")
                db.rollback()
                continue
        
        logger.info(f"Telegram discovery complete: {discovered_count} new mirrors found")
        return {"discovered": discovered_count}
        
    except Exception as e:
        logger.error(f"Telegram mirror discovery failed: {e}")
        raise
    finally:
        db.close()


def scrape_telegram_channel(channel_name):
    """
    Scrape Telegram channel for .onion URLs
    NOTE: Requires telethon library and Telegram API credentials
    Returns list of mirror URLs
    """
    mirrors = []
    
    try:
        # Placeholder for Telegram scraping
        # Requires telethon library and API setup
        # See: https://docs.telethon.dev/en/stable/
        
        logger.warning("Telegram scraping not yet implemented - requires API credentials")
        
    except Exception as e:
        logger.error(f"Failed to scrape Telegram channel: {e}")
    
    return mirrors


@get_celery_app().task(bind=True, name="cleanup_old_health_checks")
def cleanup_old_health_checks(self):
    """
    Delete health check records older than 30 days
    Runs daily
    """
    db = SessionLocal()
    try:
        cutoff_date = datetime.now(timezone.utc) - timedelta(days=30)
        
        deleted = db.query(MirrorHealthCheck).filter(
            MirrorHealthCheck.check_timestamp < cutoff_date
        ).delete()
        
        db.commit()
        
        logger.info(f"Cleaned up {deleted} old health check records")
        return {"deleted": deleted}
        
    except Exception as e:
        logger.error(f"Health check cleanup failed: {e}")
        db.rollback()
        raise
    finally:
        db.close()
