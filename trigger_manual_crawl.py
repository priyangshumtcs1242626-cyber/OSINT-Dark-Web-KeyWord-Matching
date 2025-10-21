"""
Manually trigger a crawl task to see immediate results
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from backend.crawler.tasks import crawl_target
from backend.database import SessionLocal
from backend.models import MonitoringTarget

def trigger_crawl():
    """Trigger a manual crawl"""
    db = SessionLocal()
    
    try:
        # Get an active target (Tor66 - ID 5, which is a marketplace with screenshots)
        target = db.query(MonitoringTarget).filter(
            MonitoringTarget.id == 5,
            MonitoringTarget.is_active == True
        ).first()
        
        if not target:
            print("❌ Target not found or not active")
            return
        
        print(f"\n🚀 Manually triggering crawl for: {target.name}")
        print(f"   URL: {target.url}")
        print(f"   Type: {target.target_type}")
        
        # Trigger the crawl task
        result = crawl_target.delay(target.id)
        
        print(f"\n✅ Crawl task queued successfully!")
        print(f"   Task ID: {result.id}")
        print(f"   Monitor at: http://localhost:5555/task/{result.id}")
        print(f"\n⏳ Check your terminal to see the crawl execution...")
        print(f"   Results will appear in the database and Flower UI")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        
    finally:
        db.close()

if __name__ == "__main__":
    print("""
╔══════════════════════════════════════════════════════════════════════════════╗
║                    MANUAL CRAWL TRIGGER - TEST SYSTEM                        ║
╚══════════════════════════════════════════════════════════════════════════════╝
""")
    trigger_crawl()
