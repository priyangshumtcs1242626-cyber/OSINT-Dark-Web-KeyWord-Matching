"""
Quick script to check Celery task status and worker activity
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import requests
import time
from celery.result import AsyncResult
from backend.crawler.tasks import celery_app
from backend.database import SessionLocal
from backend.models import CrawlLog, Finding

def check_celery_workers():
    """Check if workers are active"""
    print("\n" + "=" * 80)
    print("CELERY WORKER STATUS")
    print("=" * 80)
    
    try:
        inspect = celery_app.control.inspect()
        
        # Active workers
        active_workers = inspect.active()
        if active_workers:
            print(f"\n✅ Active Workers: {len(active_workers)}")
            for worker_name, tasks in active_workers.items():
                print(f"\n   Worker: {worker_name}")
                print(f"   Running tasks: {len(tasks)}")
                for task in tasks:
                    print(f"      • {task['name']} (ID: {task['id'][:8]}...)")
        else:
            print("\n⚠️  No active tasks")
        
        # Registered tasks
        registered = inspect.registered()
        if registered:
            worker_name = list(registered.keys())[0]
            tasks = registered[worker_name]
            print(f"\n📋 Registered Tasks ({len(tasks)}):")
            for task in sorted(tasks):
                if 'crawler' in task or 'health' in task:
                    print(f"   • {task}")
        
    except Exception as e:
        print(f"\n❌ Error checking workers: {e}")


def check_task_status(task_id):
    """Check specific task status"""
    print("\n" + "=" * 80)
    print(f"TASK STATUS: {task_id}")
    print("=" * 80)
    
    try:
        result = AsyncResult(task_id, app=celery_app)
        
        print(f"\n   Status: {result.status}")
        print(f"   Ready: {result.ready()}")
        print(f"   Successful: {result.successful() if result.ready() else 'N/A'}")
        
        if result.status == 'SUCCESS':
            print(f"   ✅ Result: {result.result}")
        elif result.status == 'FAILURE':
            print(f"   ❌ Error: {result.traceback}")
        elif result.status == 'PENDING':
            print(f"   ⏳ Task is queued or running...")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")


def check_database():
    """Check database for recent activity"""
    print("\n" + "=" * 80)
    print("DATABASE ACTIVITY")
    print("=" * 80)
    
    db = SessionLocal()
    try:
        # Crawl logs
        crawl_count = db.query(CrawlLog).count()
        print(f"\n📋 Total Crawl Logs: {crawl_count}")
        
        if crawl_count > 0:
            recent = db.query(CrawlLog).order_by(
                CrawlLog.started_at.desc()
            ).limit(3).all()
            
            for log in recent:
                print(f"\n   [{log.started_at.strftime('%Y-%m-%d %H:%M:%S')}]")
                print(f"   Target: {log.target.name}")
                print(f"   Status: {log.status}")
                if log.pages_crawled:
                    print(f"   Pages: {log.pages_crawled}")
                if log.error_message:
                    print(f"   Error: {log.error_message[:200]}")
        
        # Findings
        finding_count = db.query(Finding).count()
        print(f"\n🔍 Total Findings: {finding_count}")
        
        if finding_count > 0:
            recent = db.query(Finding).order_by(
                Finding.discovered_at.desc()
            ).limit(5).all()
            
            print("\n   Recent matches:")
            for finding in recent:
                print(f"   • {finding.matched_patterns} on {finding.target.name}")
        
    finally:
        db.close()


def main():
    import sys
    
    print("""
╔══════════════════════════════════════════════════════════════════════════════╗
║                        SYSTEM STATUS CHECK                                   ║
╚══════════════════════════════════════════════════════════════════════════════╝
""")
    
    # Check workers
    check_celery_workers()
    
    # Check specific task if provided
    if len(sys.argv) > 1:
        task_id = sys.argv[1]
        check_task_status(task_id)
    
    # Check database
    check_database()
    
    print("\n" + "=" * 80)
    print("💡 MONITORING OPTIONS:")
    print("=" * 80)
    print("  • Flower UI: http://localhost:5555")
    print("  • Dashboard: http://localhost:8001/dashboard")
    print("  • Check task: python scripts/check_system.py <task_id>")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    main()
