"""
Celery tasks for distributed crawling
"""

from celery import Celery, Task
from typing import Dict, Any, List
import time
from datetime import datetime, timezone
import random

from backend.config import settings
from backend.crawler.engine import DarkWebCrawler
from backend.tor.controller import get_tor_controller
from backend.utils.logger import setup_logger
from backend.storage.object_store import storage
from backend.models import MonitoringTarget, Finding, CrawlLog
from backend.database import SessionLocal

logger = setup_logger(__name__)

# Import marketplace management tasks (imported at end to register with Celery)
# This ensures all marketplace tasks are auto-discovered by Celery

# Initialize Celery
celery_app = Celery(
    'darkweb_crawler',
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND
)

celery_app.conf.update(
    task_serializer=settings.CELERY_TASK_SERIALIZER,
    result_serializer=settings.CELERY_RESULT_SERIALIZER,
    accept_content=settings.CELERY_ACCEPT_CONTENT,
    timezone=settings.CELERY_TIMEZONE,
    enable_utc=True,
    task_track_started=True,
    task_time_limit=3600,  # 1 hour max
    task_soft_time_limit=3300,  # 55 minutes soft limit
)


class CrawlerTask(Task):
    """Base crawler task with error handling"""
    
    autoretry_for = (Exception,)
    retry_kwargs = {'max_retries': settings.CRAWL_MAX_RETRIES}
    retry_backoff = True
    retry_backoff_max = 600
    retry_jitter = True


@celery_app.task(base=CrawlerTask, name='crawler.crawl_target', queue='crawler')
def crawl_target(target_id: int) -> Dict[str, Any]:
    """
    Crawl a specific monitoring target
    
    Args:
        target_id: Database ID of monitoring target
        
    Returns:
        Crawl results dictionary
    """
    db = SessionLocal()
    crawl_log = None
    
    try:
        # Get target from database
        target = db.query(MonitoringTarget).filter(MonitoringTarget.id == target_id).first()
        
        if not target:
            logger.error(f"Target {target_id} not found")
            return {'success': False, 'error': 'Target not found'}
        
        if not target.is_active:
            logger.info(f"Target {target_id} is inactive, skipping")
            return {'success': False, 'error': 'Target inactive'}
        
        logger.info(f"Starting crawl of target: {target.name} ({target.url})")
        
        # Fix URL if missing http:// prefix
        url = target.url
        if url and not url.startswith(('http://', 'https://')):
            url = f"http://{url}"
            logger.info(f"Fixed URL to include protocol: {url}")
        
        # Create crawl log (use UTC timezone-aware datetime to match DB schema)
        crawl_log = CrawlLog(
            target_id=target_id,
            status='running',
            started_at=datetime.now(timezone.utc)
        )
        db.add(crawl_log)
        db.commit()
        
        # Get watchlist patterns
        from backend.crawler.watchlist_manager import get_active_patterns
        patterns = get_active_patterns(db)
        
        # Renew Tor circuit before crawling
        tor_controller = get_tor_controller()
        tor_controller.renew_circuit()
        circuit_info = tor_controller.get_circuit_info()
        crawl_log.tor_circuit_id = circuit_info.get('id', 'unknown')
        db.commit()
        
        # Execute crawl
        crawler = DarkWebCrawler(url, use_tor=True)
        result = crawler.crawl(patterns=patterns)
        
        # Process findings
        findings_count = 0
        
        if result['success'] and result.get('findings'):
            findings_count = len(result['findings'])
            
            # Save screenshot and HTML once (not per match)
            screenshot_saved = False
            html_saved = False
            
            for match in result['findings']:
                # Save finding to database FIRST
                finding = Finding(
                    target_id=target_id,
                    url=target.url,
                    content=match['context'],
                    matched_patterns=[match],
                    discovered_at=datetime.now(timezone.utc)
                )
                
                db.add(finding)
                db.flush()  # Get the finding ID without full commit
                
                # Store screenshot if available (only once for first finding)
                if result.get('screenshot') and not screenshot_saved:
                    try:
                        screenshot_path = storage.save_screenshot(
                            result['screenshot'],
                            target_id,
                            finding.id
                        )
                        if screenshot_path:
                            finding.screenshot_path = screenshot_path
                            screenshot_saved = True
                            logger.info(f"Screenshot saved: {screenshot_path}")
                    except Exception as e:
                        logger.error(f"Screenshot save failed: {e}")
                
                # Store HTML if available (only once for first finding)
                if result.get('html') and not html_saved:
                    try:
                        html_path = storage.save_html(
                            result['html'],
                            target_id,
                            finding.id
                        )
                        if html_path:
                            finding.raw_html_path = html_path
                            html_saved = True
                    except Exception as e:
                        logger.error(f"HTML save failed: {e}")
                
        
        # Commit all findings to database FIRST
        db.commit()
        
        # NOW trigger NLP classification (after commit)
        if result['success'] and result.get('findings'):
            from backend.nlp.tasks import classify_finding
            for match in result['findings']:
                # Re-query to get the committed finding IDs
                finding = db.query(Finding).filter(
                    Finding.target_id == target_id,
                    Finding.content == match['context']
                ).order_by(Finding.id.desc()).first()
                
                if finding:
                    classify_finding.delay(finding.id)
        
        # Update crawl log
        crawl_log.status = 'success' if result['success'] else 'failed'
        crawl_log.findings_count = findings_count
        crawl_log.completed_at = datetime.now(timezone.utc)
        crawl_log.duration_seconds = int((crawl_log.completed_at - crawl_log.started_at).total_seconds())
        
        if result.get('errors'):
            crawl_log.error_message = '; '.join(result['errors'])
        
        # Update target
        target.last_crawled_at = datetime.now(timezone.utc)
        if result['success']:
            target.last_successful_crawl = datetime.now(timezone.utc)
            target.crawl_error_count = 0
        else:
            target.crawl_error_count += 1
        
        db.commit()
        
        logger.info(f"Crawl completed: {target.name} - Found {findings_count} matches")
        
        return {
            'success': True,
            'target_id': target_id,
            'findings_count': findings_count
        }
        
    except Exception as e:
        logger.error(f"Crawl error for target {target_id}: {e}", exc_info=True)
        
        if crawl_log:
            crawl_log.status = 'failed'
            crawl_log.error_message = str(e)
            crawl_log.completed_at = datetime.utcnow()
            db.commit()
        
        raise  # Re-raise for Celery retry
        
    finally:
        db.close()


@celery_app.task(name='crawler.schedule_crawls', queue='crawler')
def schedule_crawls():
    """
    Schedule crawls for all active targets based on their frequency
    """
    db = SessionLocal()
    
    try:
        now = datetime.now(timezone.utc)  # Use timezone-aware datetime
        
        # Get targets that need crawling
        targets = db.query(MonitoringTarget).filter(
            MonitoringTarget.is_active == True
        ).all()
        
        scheduled_count = 0
        
        for target in targets:
            # Check if crawl is due
            if target.last_crawled_at:
                # Make target.last_crawled_at timezone-aware to match 'now'
                last_crawled = target.last_crawled_at
                if last_crawled.tzinfo is None:
                    last_crawled = last_crawled.replace(tzinfo=timezone.utc)
                
                time_since_last = (now - last_crawled).total_seconds()
                if time_since_last < target.crawl_frequency:
                    continue
            
            # Schedule crawl with random delay to avoid bursts
            delay = random.randint(0, 60)
            crawl_target.apply_async(args=[target.id], countdown=delay)
            scheduled_count += 1
            
            logger.info(f"Scheduled crawl for {target.name} (delay: {delay}s)")
        
        logger.info(f"Scheduled {scheduled_count} crawls")
        
        return {'scheduled': scheduled_count}
        
    except Exception as e:
        logger.error(f"Error scheduling crawls: {e}", exc_info=True)
        raise
        
    finally:
        db.close()


@celery_app.task(name='crawler.health_check', queue='crawler')
def health_check():
    """Health check task for monitoring"""
    tor_controller = get_tor_controller()
    
    return {
        'status': 'healthy',
        'tor_connected': tor_controller.is_connected(),
        'timestamp': datetime.utcnow().isoformat()
    }


# Setup periodic tasks
from celery.schedules import crontab

celery_app.conf.beat_schedule = {
    'schedule-crawls-every-5-minutes': {
        'task': 'crawler.schedule_crawls',
        'schedule': crontab(minute='*/5'),
    },
    'health-check-every-minute': {
        'task': 'crawler.health_check',
        'schedule': crontab(minute='*/1'),
    },
    # Marketplace mirror management tasks
    'check-all-mirrors-every-15-minutes': {
        'task': 'check_all_mirrors_health',
        'schedule': crontab(minute='*/15'),
    },
    'discover-mirrors-from-dread-hourly': {
        'task': 'discover_mirrors_from_dread',
        'schedule': crontab(minute=0),  # Every hour
    },
    'discover-mirrors-from-telegram-every-2-hours': {
        'task': 'discover_mirrors_from_telegram',
        'schedule': crontab(minute=0, hour='*/2'),
    },
    'cleanup-old-health-checks-daily': {
        'task': 'cleanup_old_health_checks',
        'schedule': crontab(minute=0, hour=3),  # 3 AM daily
    },
}

# Import marketplace tasks to register them with Celery
# This must be at the end to avoid circular imports
try:
    from backend.tasks_marketplace import (
        check_all_mirrors_health,
        discover_mirrors_from_dread,
        discover_mirrors_from_telegram,
        cleanup_old_health_checks
    )
    logger.info("Marketplace management tasks imported successfully")
except ImportError as e:
    logger.warning(f"Could not import marketplace tasks: {e}")
except Exception as e:
    logger.error(f"Error importing marketplace tasks: {e}")
