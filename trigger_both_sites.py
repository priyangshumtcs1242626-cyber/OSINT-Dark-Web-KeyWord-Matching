"""
Trigger manual crawls for both active sites (Dread Forum and Tor66)
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from backend.database import SessionLocal
from backend.models import MonitoringTarget
from backend.crawler.tasks import crawl_target

def trigger_all_active():
    """Trigger crawls for all active targets"""
    db = SessionLocal()
    
    try:
        print("\n" + "=" * 80)
        print("TRIGGERING CRAWLS FOR ALL ACTIVE SITES")
        print("=" * 80)
        
        # Get all active targets
        targets = db.query(MonitoringTarget).filter(
            MonitoringTarget.is_active == True
        ).order_by(MonitoringTarget.id).all()
        
        if not targets:
            print("\n❌ No active targets found!")
            return
        
        print(f"\n📍 Found {len(targets)} active sites")
        
        task_ids = []
        
        for target in targets:
            print(f"\n🚀 Triggering: {target.name}")
            print(f"   URL: {target.url}")
            print(f"   Type: {target.target_type}")
            
            try:
                # Queue the crawl task
                result = crawl_target.delay(target.id)
                task_ids.append({
                    'name': target.name,
                    'task_id': result.id,
                    'url': target.url
                })
                
                print(f"   ✅ Queued - Task ID: {result.id}")
                
            except Exception as e:
                print(f"   ❌ Failed: {e}")
        
        # Summary
        print("\n" + "=" * 80)
        print("CRAWL TASKS QUEUED")
        print("=" * 80)
        
        for task in task_ids:
            print(f"\n📋 {task['name']}")
            print(f"   Task ID: {task['task_id']}")
            print(f"   Monitor: http://localhost:5555/task/{task['task_id']}")
        
        print("\n" + "=" * 80)
        print("NEXT STEPS")
        print("=" * 80)
        print("\n1. Watch your crawler worker terminal for execution logs")
        print("2. Monitor all tasks in Flower UI: http://localhost:5555")
        print("3. Wait 2-5 minutes for crawls to complete")
        print("4. Run: .venv\\Scripts\\python.exe view_crawl_results.py")
        print("\n💡 Tip: Crawls may timeout if sites are slow on Tor network")
        print("=" * 80 + "\n")
        
    finally:
        db.close()

if __name__ == "__main__":
    print("""
╔══════════════════════════════════════════════════════════════════════════════╗
║              TRIGGER CRAWLS FOR ALL ACTIVE SITES                             ║
╚══════════════════════════════════════════════════════════════════════════════╝
""")
    trigger_all_active()
