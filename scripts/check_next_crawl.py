"""
Check when next automatic crawl will happen for each target
"""
from datetime import datetime, timezone, timedelta
from backend.database import SessionLocal
from backend.models import MonitoringTarget

db = SessionLocal()

try:
    targets = db.query(MonitoringTarget).filter(
        MonitoringTarget.is_active == True
    ).all()
    
    if not targets:
        print("No active targets found in database")
        exit(0)
    
    print("\n" + "="*70)
    print("ACTIVE TARGETS - NEXT CRAWL SCHEDULE")
    print("="*70)
    
    now = datetime.now(timezone.utc)
    print(f"\nCurrent Time (UTC): {now.strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    for target in targets:
        print(f"Target: {target.name}")
        print(f"  URL: {target.url}")
        print(f"  Crawl Frequency: {target.crawl_frequency} seconds ({target.crawl_frequency/60:.1f} minutes)")
        
        if target.last_crawled_at:
            # Make timezone aware if needed
            last_crawl = target.last_crawled_at
            if last_crawl.tzinfo is None:
                last_crawl = last_crawl.replace(tzinfo=timezone.utc)
            
            time_since_last = (now - last_crawl).total_seconds()
            next_crawl_time = last_crawl + timedelta(seconds=target.crawl_frequency)
            time_until_next = (next_crawl_time - now).total_seconds()
            
            print(f"  Last Crawled: {last_crawl.strftime('%Y-%m-%d %H:%M:%S')} ({time_since_last/60:.1f} minutes ago)")
            print(f"  Next Crawl: {next_crawl_time.strftime('%Y-%m-%d %H:%M:%S')}")
            
            if time_until_next > 0:
                print(f"  ⏰ NEXT CRAWL IN: {int(time_until_next)} seconds ({time_until_next/60:.1f} minutes)")
            else:
                print(f"  ✅ DUE NOW (overdue by {abs(time_until_next)/60:.1f} minutes)")
                print(f"     Will be scheduled on next Beat cycle (every 5 min)")
        else:
            print(f"  Last Crawled: Never")
            print(f"  ✅ DUE NOW - Will crawl on next Beat cycle")
        
        print()
    
    print("="*70)
    print("\nNOTE: Beat scheduler runs 'schedule_crawls' every 5 minutes.")
    print("Targets that are due will be enqueued on the next Beat cycle.")
    print("="*70)

finally:
    db.close()
