"""Check recent crawl activity"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.database import SessionLocal
from backend.models import CrawlLog
from datetime import datetime, timedelta

db = SessionLocal()

try:
    # Last hour
    recent = db.query(CrawlLog).filter(
        CrawlLog.started_at >= datetime.now() - timedelta(hours=1)
    ).order_by(CrawlLog.started_at.desc()).all()
    
    print(f'\n🔍 Crawls in last hour: {len(recent)}\n')
    
    for i, log in enumerate(recent[:10], 1):
        print(f'{i}. {log.target.name}')
        print(f'   Status: {log.status}')
        print(f'   Started: {log.started_at}')
        print(f'   Completed: {log.completed_at}')
        print(f'   Pages: {log.pages_crawled or 0}')
        if log.error_message:
            print(f'   Error: {log.error_message[:150]}...')
        print()
    
    # Last 24 hours
    last_24h = db.query(CrawlLog).filter(
        CrawlLog.started_at >= datetime.now() - timedelta(hours=24)
    ).count()
    
    print(f'📊 Total crawls in last 24 hours: {last_24h}')
    
finally:
    db.close()
