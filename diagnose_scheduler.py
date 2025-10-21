"""
Diagnose why automatic crawling isn't scheduling tasks
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from backend.database import SessionLocal
from backend.models import MonitoringTarget
from datetime import datetime, timezone

def diagnose_scheduler():
    """Check why crawls aren't being scheduled"""
    db = SessionLocal()
    
    try:
        now = datetime.now(timezone.utc)
        
        print("\n" + "=" * 80)
        print("SCHEDULER DIAGNOSTIC - WHY NO CRAWLS ARE SCHEDULED")
        print("=" * 80)
        
        print(f"\nCurrent Time (UTC): {now}")
        print(f"Current Time (Local): {datetime.now()}")
        
        targets = db.query(MonitoringTarget).filter(
            MonitoringTarget.is_active == True
        ).all()
        
        print(f"\n📍 Total Active Targets: {len(targets)}")
        print("\n" + "-" * 80)
        
        should_schedule = 0
        
        for target in targets:
            print(f"\n🎯 Target: {target.name} (ID: {target.id})")
            print(f"   URL: {target.url}")
            print(f"   Type: {target.target_type}")
            print(f"   Crawl Frequency: {target.crawl_frequency} seconds ({target.crawl_frequency / 3600} hours)")
            
            if target.last_crawled_at:
                # Make timezone-aware
                last_crawled = target.last_crawled_at
                if last_crawled.tzinfo is None:
                    last_crawled = last_crawled.replace(tzinfo=timezone.utc)
                
                time_since_last = (now - last_crawled).total_seconds()
                time_until_next = target.crawl_frequency - time_since_last
                
                print(f"   Last Crawled: {target.last_crawled_at}")
                print(f"   Time Since Last: {time_since_last / 3600:.2f} hours")
                print(f"   Time Until Next: {time_until_next / 3600:.2f} hours")
                
                if time_since_last >= target.crawl_frequency:
                    print(f"   ✅ SHOULD BE SCHEDULED (overdue by {(time_since_last - target.crawl_frequency) / 3600:.2f} hours)")
                    should_schedule += 1
                else:
                    print(f"   ⏳ Not yet due (need to wait {time_until_next / 3600:.2f} hours)")
            else:
                print(f"   ❌ Never crawled - SHOULD BE SCHEDULED!")
                should_schedule += 1
        
        print("\n" + "=" * 80)
        print(f"SUMMARY: {should_schedule} targets should be scheduled")
        print("=" * 80)
        
        if should_schedule == 0:
            print("\n💡 REASON: All targets were recently crawled and are not yet due")
            print("   Solution: Wait for next scheduled interval or use manual trigger")
        else:
            print(f"\n⚠️  WARNING: {should_schedule} targets should be scheduled but aren't!")
            print("   Possible issues:")
            print("   1. Beat scheduler not running (run: celery -A backend.crawler.tasks beat)")
            print("   2. Worker not processing tasks")
            print("   3. Redis connection issue")
        
        print("\n" + "=" * 80)
        
    finally:
        db.close()

if __name__ == "__main__":
    diagnose_scheduler()
