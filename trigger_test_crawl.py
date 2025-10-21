"""
Trigger a test crawl to verify the system is working
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import requests
import time
from backend.database import SessionLocal
from backend.models import MonitoringTarget, CrawlLog, Finding

def trigger_crawl_via_api(target_id):
    """Trigger crawl via API"""
    print(f"\n🚀 Triggering crawl for target ID: {target_id}")
    
    try:
        response = requests.post(
            f"http://localhost:8001/api/v1/targets/{target_id}/crawl",
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Crawl triggered successfully!")
            print(f"   Task ID: {data.get('task_id', 'N/A')}")
            return data.get('task_id')
        else:
            print(f"❌ Failed to trigger crawl: {response.status_code}")
            print(f"   Response: {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return None


def trigger_crawl_directly(target_id):
    """Trigger crawl directly via Celery task"""
    print(f"\n🚀 Triggering crawl directly for target ID: {target_id}")
    
    try:
        from backend.crawler.tasks import crawl_target
        
        # Queue the task
        result = crawl_target.delay(target_id)
        
        print(f"✅ Crawl task queued!")
        print(f"   Task ID: {result.id}")
        print(f"   Status: {result.status}")
        
        return result.id
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return None


def show_targets(db):
    """Show available targets"""
    targets = db.query(MonitoringTarget).filter(
        MonitoringTarget.is_active == True
    ).all()
    
    print("\n" + "=" * 80)
    print("AVAILABLE MONITORING TARGETS")
    print("=" * 80)
    
    for target in targets:
        print(f"\n  ID: {target.id}")
        print(f"  Name: {target.name}")
        print(f"  Type: {target.target_type}")
        print(f"  URL: {target.url}")
        print(f"  Frequency: Every {target.crawl_frequency // 3600} hours")
    
    print("\n" + "=" * 80)
    return targets


def monitor_task(task_id, timeout=60):
    """Monitor task progress"""
    
    if not task_id:
        return
    
    print(f"\n⏳ Monitoring task progress (timeout: {timeout}s)...")
    print("   (This may take a while for dark web sites)\n")
    
    from celery.result import AsyncResult
    from backend.crawler.tasks import celery_app
    
    result = AsyncResult(task_id, app=celery_app)
    
    start_time = time.time()
    last_status = None
    
    while time.time() - start_time < timeout:
        status = result.status
        
        if status != last_status:
            print(f"   [{time.strftime('%H:%M:%S')}] Status: {status}")
            last_status = status
        
        if status in ['SUCCESS', 'FAILURE']:
            break
        
        time.sleep(2)
    
    print(f"\n   Final Status: {result.status}")
    
    if result.status == 'SUCCESS':
        print(f"   ✅ Task completed successfully!")
        if result.result:
            print(f"   Result: {result.result}")
    elif result.status == 'FAILURE':
        print(f"   ❌ Task failed!")
        print(f"   Error: {result.traceback}")
    else:
        print(f"   ⏳ Task still running (check Flower for progress)")
        print(f"   Flower UI: http://localhost:5555/task/{task_id}")


def check_results(db):
    """Check for any findings or crawl logs"""
    
    print("\n" + "=" * 80)
    print("CHECKING RESULTS")
    print("=" * 80)
    
    # Recent crawl logs
    recent_crawls = db.query(CrawlLog).order_by(
        CrawlLog.started_at.desc()
    ).limit(5).all()
    
    print(f"\n📋 RECENT CRAWL LOGS: {len(recent_crawls)}")
    for log in recent_crawls:
        status_icon = "✅" if log.status == "success" else "❌" if log.status == "failed" else "⏳"
        print(f"   {status_icon} [{log.started_at.strftime('%H:%M:%S')}] "
              f"Target: {log.target.name} | Status: {log.status}")
        if log.error_message:
            print(f"      Error: {log.error_message[:100]}")
    
    # Total findings
    total_findings = db.query(Finding).count()
    
    print(f"\n🔍 TOTAL FINDINGS: {total_findings}")
    
    if total_findings > 0:
        recent_findings = db.query(Finding).order_by(
            Finding.discovered_at.desc()
        ).limit(5).all()
        
        print(f"\n   Recent matches:")
        for finding in recent_findings:
            print(f"   • [{finding.discovered_at.strftime('%H:%M:%S')}] "
                  f"Keyword: '{finding.matched_patterns}' on {finding.target.name}")
    else:
        print("   No findings yet (this is normal for test crawls)")
    
    print("\n" + "=" * 80)


def main():
    print("""
╔══════════════════════════════════════════════════════════════════════════════╗
║                       TEST CRAWL - VERIFY SYSTEM WORKING                     ║
╚══════════════════════════════════════════════════════════════════════════════╝

This script will:
  1. Show available targets
  2. Trigger a test crawl
  3. Monitor the task progress
  4. Show results

Note: Dark web crawls may be slow due to Tor network latency.
""")
    
    db = SessionLocal()
    
    try:
        # Show targets
        targets = show_targets(db)
        
        if not targets:
            print("\n❌ No active targets found!")
            print("   Run: python scripts/configure_darkweb_monitoring.py")
            return
        
        # Ask which target to test
        print("\n" + "=" * 80)
        target_id = input(f"Enter target ID to test (1-{len(targets)}): ").strip()
        
        try:
            target_id = int(target_id)
        except:
            print("❌ Invalid target ID")
            return
        
        # Verify target exists
        target = db.query(MonitoringTarget).filter(
            MonitoringTarget.id == target_id
        ).first()
        
        if not target:
            print(f"❌ Target ID {target_id} not found")
            return
        
        print(f"\n✓ Selected: {target.name}")
        print(f"  URL: {target.url}")
        print(f"  Type: {target.target_type}")
        
        confirm = input("\n⚠️  Proceed with test crawl? (yes/no): ").strip().lower()
        
        if confirm != 'yes':
            print("❌ Cancelled")
            return
        
        # Trigger crawl
        task_id = trigger_crawl_directly(target_id)
        
        if task_id:
            # Monitor task
            monitor_task(task_id, timeout=120)
        
        # Show results
        check_results(db)
        
        print("\n" + "=" * 80)
        print("📊 VIEW MORE DETAILS:")
        print("=" * 80)
        print(f"  • Flower UI: http://localhost:5555")
        print(f"  • Dashboard: http://localhost:8001/dashboard")
        print(f"  • Recent findings: python scripts/view_recent_findings.py")
        print("=" * 80 + "\n")
        
    finally:
        db.close()


if __name__ == "__main__":
    main()
