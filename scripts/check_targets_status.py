#!/usr/bin/env python3
"""
Check all monitoring targets status and recent crawl activity
"""

import sys
import os
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Load .env
from dotenv import load_dotenv
load_dotenv(Path(__file__).parent.parent / '.env')
os.environ['URL_ENCRYPTION_KEY'] = "uKksV-_PZRgN6ZQJ8s-_xpk65yzYPVBHZFiRojDS9PY="

from backend.database import SessionLocal
from backend.models import MonitoringTarget, CrawlLog
from backend.models_marketplace import Marketplace
from datetime import datetime, timezone, timedelta

db = SessionLocal()

print("\n" + "="*100)
print("MONITORING TARGETS STATUS REPORT")
print("="*100)

# Get all targets
targets = db.query(MonitoringTarget).order_by(MonitoringTarget.id).all()

print(f"\nTotal Targets: {len(targets)}")
print(f"Active: {sum(1 for t in targets if t.is_active)}")
print(f"Inactive: {sum(1 for t in targets if not t.is_active)}")

print("\n" + "-"*100)
print(f"{'ID':3} | {'Active':6} | {'Name':35} | {'URL':45} | {'Last Crawled':19}")
print("-"*100)

for t in targets:
    active = "YES" if t.is_active else "NO"
    url_short = t.url[:45] if len(t.url) > 45 else t.url
    last_crawl = str(t.last_crawled_at)[:19] if t.last_crawled_at else "Never"
    
    print(f"{t.id:3d} | {active:6} | {t.name[:35]:35} | {url_short:45} | {last_crawl:19}")

print("-"*100)

# Check recent crawl activity (last 24 hours)
print("\n" + "="*100)
print("RECENT CRAWL ACTIVITY (Last 24 Hours)")
print("="*100)

yesterday = datetime.now(timezone.utc) - timedelta(hours=24)
recent_crawls = db.query(CrawlLog).filter(CrawlLog.started_at >= yesterday).order_by(CrawlLog.started_at.desc()).limit(50).all()

print(f"\nTotal crawls in last 24h: {len(recent_crawls)}")

if recent_crawls:
    print("\n" + "-"*100)
    print(f"{'Target ID':9} | {'Target Name':35} | {'Status':10} | {'Findings':8} | {'Started At':19}")
    print("-"*100)
    
    for log in recent_crawls[:20]:  # Show top 20
        target = db.query(MonitoringTarget).filter(MonitoringTarget.id == log.target_id).first()
        target_name = target.name[:35] if target else "Unknown"
        started = str(log.started_at)[:19] if log.started_at else "N/A"
        
        print(f"{log.target_id:9d} | {target_name:35} | {log.status:10} | {log.findings_count or 0:8d} | {started:19}")
    
    if len(recent_crawls) > 20:
        print(f"\n... and {len(recent_crawls) - 20} more crawls")
else:
    print("\n⚠️  No crawls found in the last 24 hours!")
    print("   - Check if Celery Beat scheduler is running")
    print("   - Check if Celery workers are running")
    print("   - Check logs/celery_beat.log for scheduled tasks")

print("-"*100)

# Check marketplace health monitoring
print("\n" + "="*100)
print("MARKETPLACE HEALTH MONITORING STATUS")
print("="*100)

marketplaces = db.query(Marketplace).order_by(Marketplace.id).all()
print(f"\nTotal Marketplaces: {len(marketplaces)}")
print(f"Active: {sum(1 for m in marketplaces if m.status.value == 'active')}")

if marketplaces:
    print("\n" + "-"*100)
    print(f"{'ID':3} | {'Name':35} | {'Status':10} | {'Monitored':9}")
    print("-"*100)
    
    for m in marketplaces:
        monitored = "YES" if m.is_monitored else "NO"
        print(f"{m.id:3d} | {m.name[:35]:35} | {m.status.value:10} | {monitored:9}")
    
    print("-"*100)

# Check Celery Beat schedule
print("\n" + "="*100)
print("CELERY BEAT SCHEDULE STATUS")
print("="*100)

try:
    from backend.crawler.tasks import celery_app
    
    # Get beat schedule
    schedule = celery_app.conf.beat_schedule
    
    print(f"\nScheduled Tasks: {len(schedule)}")
    print("\n" + "-"*100)
    print(f"{'Task Name':40} | {'Schedule':30} | {'Enabled':7}")
    print("-"*100)
    
    for task_name, task_config in schedule.items():
        schedule_str = str(task_config.get('schedule', 'Unknown'))[:30]
        enabled = "YES" if task_config.get('enabled', True) else "NO"
        
        print(f"{task_name:40} | {schedule_str:30} | {enabled:7}")
    
    print("-"*100)
    
except Exception as e:
    print(f"⚠️  Could not load Celery schedule: {e}")

# Summary and recommendations
print("\n" + "="*100)
print("SUMMARY & RECOMMENDATIONS")
print("="*100)

active_targets = sum(1 for t in targets if t.is_active)
never_crawled = sum(1 for t in targets if t.is_active and t.last_crawled_at is None)
recent_crawl_count = len(recent_crawls)

print(f"\n✓ {active_targets} active monitoring targets configured")
print(f"✓ {len(marketplaces)} marketplaces configured for health monitoring")

if never_crawled > 0:
    print(f"\n⚠️  {never_crawled} active targets have NEVER been crawled!")
    print("   Targets that need crawling:")
    for t in targets:
        if t.is_active and t.last_crawled_at is None:
            print(f"     - ID {t.id}: {t.name}")

if recent_crawl_count == 0:
    print("\n⚠️  NO CRAWLS in the last 24 hours!")
    print("   Action needed:")
    print("     1. Start Celery Beat: celery -A backend.crawler.tasks beat")
    print("     2. Start Celery Worker: celery -A backend.crawler.tasks worker --pool=solo")
    print("     3. Check logs: Get-Content logs\\celery_beat.log -Tail 50")
elif recent_crawl_count < active_targets:
    print(f"\n⚠️  Only {recent_crawl_count} crawls in 24h, but {active_targets} targets are active")
    print("   Some targets may not be crawling on schedule")

print("\n" + "="*100)

db.close()
