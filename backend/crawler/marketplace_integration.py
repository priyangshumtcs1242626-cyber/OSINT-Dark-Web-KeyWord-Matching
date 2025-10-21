"""
Integration patch for existing crawler to use Marketplace Mirror Management
Add this code to your existing backend/crawler/tasks.py
"""

from backend.models_marketplace import Marketplace, MarketplaceMirror, MirrorStatus
from backend.tasks_marketplace import check_url_health, perform_switchover, find_best_mirror


def get_best_url_for_target(target_name, db):
    """
    Get the best available URL for a target, using marketplace mirror system if available
    
    This function bridges the old MonitoringTarget system with the new Marketplace system:
    - If target exists in Marketplace table, use intelligent mirror selection
    - Otherwise, fall back to original MonitoringTarget URL
    
    Args:
        target_name: Name of the target marketplace/site
        db: Database session
        
    Returns:
        (url, is_marketplace): Tuple of URL to use and whether it's from marketplace system
    """
    # Try to find marketplace by name
    marketplace = db.query(Marketplace).filter(
        Marketplace.name == target_name,
        Marketplace.is_monitored == True
    ).first()
    
    if marketplace:
        # Use marketplace system's intelligent URL selection
        current_url = marketplace.current_url  # Uses primary or best mirror
        logger.info(f"Using marketplace mirror system for {target_name}: {current_url[:50]}...")
        return (current_url, True)
    
    # Fall back to MonitoringTarget
    from backend.models import MonitoringTarget
    target = db.query(MonitoringTarget).filter(
        MonitoringTarget.name == target_name
    ).first()
    
    if target:
        logger.info(f"Using legacy MonitoringTarget for {target_name}")
        return (target.url, False)
    
    raise ValueError(f"Target '{target_name}' not found in Marketplace or MonitoringTarget")


def enhanced_crawl_target_with_failover(target_id, is_marketplace=False):
    """
    Enhanced crawl_target function with automatic mirror failover
    
    Replaces or wraps existing crawl_target function to add:
    - Automatic mirror failover on connection failures
    - Health status updates
    - URL change logging
    
    Usage:
        # In your existing crawl_target function, add at the start:
        db = SessionLocal()
        marketplace = db.query(Marketplace).filter(Marketplace.id == target_id).first()
        if marketplace:
            return enhanced_crawl_target_with_failover(target_id, is_marketplace=True)
        # ... rest of original crawl_target code
    """
    db = SessionLocal()
    
    try:
        if is_marketplace:
            marketplace = db.query(Marketplace).filter(Marketplace.id == target_id).first()
            if not marketplace:
                raise ValueError(f"Marketplace {target_id} not found")
            
            url = marketplace.current_url
            max_retries = 3
            retry_count = 0
            
            while retry_count < max_retries:
                try:
                    # Attempt crawl with current URL
                    logger.info(f"Crawling {marketplace.name} at {url[:50]}... (attempt {retry_count + 1}/{max_retries})")
                    
                    # Your existing crawl logic here
                    crawler = DarkWebCrawler()
                    result = crawler.crawl(
                        url=url,
                        max_depth=marketplace.crawl_depth,
                        max_pages=marketplace.max_pages
                    )
                    
                    # Success! Update health status
                    if marketplace.status != MarketplaceStatus.ACTIVE:
                        marketplace.status = MarketplaceStatus.ACTIVE
                        db.commit()
                    
                    return result
                    
                except (ConnectionError, TimeoutError, Exception) as e:
                    logger.warning(f"Crawl failed for {marketplace.name}: {e}")
                    retry_count += 1
                    
                    # Record health check failure
                    check_url_health(url, marketplace.id, None, db)
                    
                    if retry_count < max_retries and marketplace.auto_switchover:
                        # Try to switch to a healthy mirror
                        best_mirror = find_best_mirror(marketplace)
                        
                        if best_mirror:
                            logger.info(f"Switching to mirror: {best_mirror.url[:50]}...")
                            perform_switchover(
                                marketplace,
                                best_mirror,
                                f"Automatic failover after crawl failure: {str(e)[:100]}",
                                db
                            )
                            url = marketplace.current_url
                        else:
                            logger.error(f"No healthy mirrors available for {marketplace.name}")
                            marketplace.status = MarketplaceStatus.OFFLINE
                            db.commit()
                            raise
                    else:
                        # All retries exhausted
                        marketplace.status = MarketplaceStatus.OFFLINE
                        db.commit()
                        raise
            
        else:
            # Original MonitoringTarget crawl logic
            from backend.models import MonitoringTarget
            target = db.query(MonitoringTarget).filter(MonitoringTarget.id == target_id).first()
            
            # Your original crawl_target code here
            pass
            
    finally:
        db.close()


# Example integration in existing schedule_crawls function:
def enhanced_schedule_crawls():
    """
    Enhanced schedule_crawls that works with both MonitoringTarget and Marketplace
    
    Add this to your existing schedule_crawls() function or replace it:
    """
    db = SessionLocal()
    
    try:
        now = datetime.now(timezone.utc)
        scheduled_count = 0
        
        # Schedule Marketplace crawls (NEW)
        marketplaces = db.query(Marketplace).filter(
            Marketplace.is_monitored == True,
            Marketplace.status != MarketplaceStatus.SEIZED
        ).all()
        
        for marketplace in marketplaces:
            # Calculate if crawl is due based on priority and frequency
            if marketplace.last_verified_at:
                time_since_last = (now - marketplace.last_verified_at).total_seconds()
            else:
                time_since_last = float('inf')
            
            # Adjust frequency based on priority
            # Higher priority = more frequent crawls
            adjusted_frequency = marketplace.crawl_frequency / (marketplace.priority / 5)
            
            if time_since_last >= adjusted_frequency:
                # Queue crawl task
                crawl_target.apply_async(
                    args=[marketplace.id],
                    kwargs={'is_marketplace': True},
                    queue='crawler'
                )
                scheduled_count += 1
                logger.info(f"Scheduled crawl for marketplace: {marketplace.name}")
        
        # Schedule MonitoringTarget crawls (EXISTING - keep for backward compatibility)
        from backend.models import MonitoringTarget
        targets = db.query(MonitoringTarget).filter(
            MonitoringTarget.is_active == True
        ).all()
        
        for target in targets:
            if target.last_crawled_at:
                time_since_last = (now - target.last_crawled_at).total_seconds()
            else:
                time_since_last = float('inf')
            
            if time_since_last >= target.crawl_frequency:
                crawl_target.apply_async(
                    args=[target.id],
                    kwargs={'is_marketplace': False},
                    queue='crawler'
                )
                scheduled_count += 1
                logger.info(f"Scheduled crawl for target: {target.name}")
        
        logger.info(f"Scheduled {scheduled_count} crawls (marketplace + legacy)")
        return {"scheduled": scheduled_count}
        
    except Exception as e:
        logger.error(f"Error scheduling crawls: {e}")
        raise
    finally:
        db.close()


# Migration utility: Convert MonitoringTargets to Marketplaces
def migrate_targets_to_marketplaces():
    """
    One-time migration script to convert MonitoringTargets to Marketplaces
    
    Run this once to migrate your existing targets to the new system:
    
    python -c "from backend.crawler.tasks import migrate_targets_to_marketplaces; migrate_targets_to_marketplaces()"
    """
    from backend.models import MonitoringTarget
    
    db = SessionLocal()
    
    try:
        targets = db.query(MonitoringTarget).all()
        migrated = 0
        
        for target in targets:
            # Check if already migrated
            existing = db.query(Marketplace).filter(
                Marketplace.name == target.name
            ).first()
            
            if existing:
                logger.info(f"Marketplace '{target.name}' already exists, skipping")
                continue
            
            # Determine category from name/URL patterns
            category = "marketplace"
            marketplace_type = "general"
            
            if any(word in target.name.lower() for word in ['forum', 'dread', 'cryptbb']):
                category = "forum"
                marketplace_type = "discussion"
            elif any(word in target.name.lower() for word in ['paste', 'leak']):
                category = "paste_site"
                marketplace_type = "data_leaks"
            
            # Create marketplace
            marketplace = Marketplace(
                name=target.name,
                primary_url=target.url,
                category=category,
                marketplace_type=marketplace_type,
                priority=5,  # Default medium priority
                crawl_frequency=target.crawl_frequency,
                status=MarketplaceStatus.ACTIVE if target.is_active else MarketplaceStatus.OFFLINE,
                is_monitored=target.is_active,
                enable_mirror_discovery=True,
                auto_switchover=True,
                created_at=datetime.now(timezone.utc)
            )
            
            db.add(marketplace)
            migrated += 1
            logger.info(f"Migrated '{target.name}' to Marketplace")
        
        db.commit()
        logger.info(f"Migration complete: {migrated} targets converted to marketplaces")
        
        return {"migrated": migrated}
        
    except Exception as e:
        logger.error(f"Migration failed: {e}")
        db.rollback()
        raise
    finally:
        db.close()


"""
INTEGRATION INSTRUCTIONS:
========================

1. Import these functions at the top of backend/crawler/tasks.py:
   
   from backend.models_marketplace import Marketplace, MarketplaceMirror, MarketplaceStatus
   from backend.tasks_marketplace import check_url_health, perform_switchover, find_best_mirror

2. Modify your existing crawl_target function to use failover:
   
   @celery_app.task(base=CrawlerTask, name='crawler.crawl_target', queue='crawler')
   def crawl_target(target_id: int, is_marketplace: bool = False, **kwargs):
       if is_marketplace:
           return enhanced_crawl_target_with_failover(target_id, is_marketplace=True)
       
       # Your existing code for MonitoringTarget crawls
       # ...

3. Update schedule_crawls to include marketplaces:
   
   Replace or enhance your existing schedule_crawls() with enhanced_schedule_crawls()

4. Run one-time migration (optional):
   
   python -c "from backend.crawler.tasks import migrate_targets_to_marketplaces; migrate_targets_to_marketplaces()"

5. Gradually transition:
   
   - Keep both systems running initially
   - MonitoringTarget for simple targets (paste sites, blogs)
   - Marketplace for marketplaces and forums with mirror management
   - Eventually deprecate MonitoringTarget when ready

TESTING:
========

1. Test health check:
   from backend.tasks_marketplace import check_all_mirrors_health
   check_all_mirrors_health.apply_async()

2. Test failover:
   - Temporarily disable a marketplace's primary URL
   - Trigger crawl
   - Verify automatic switchover to healthy mirror
   - Check url_change_logs table

3. Test discovery:
   from backend.tasks_marketplace import discover_mirrors_from_dread
   discover_mirrors_from_dread.apply_async()

4. Monitor logs:
   Get-Content logs\celery_worker.log -Wait | Select-String "marketplace|mirror|switchover"
"""
