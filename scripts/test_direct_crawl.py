"""
Direct test of crawl functionality (no API needed)
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import time
from backend.database import SessionLocal
from backend.models import MonitoringTarget, CrawlLog, Finding
from backend.crawler.tasks import crawl_target

def show_target_info(target_id):
    """Show target information"""
    db = SessionLocal()
    try:
        target = db.query(MonitoringTarget).filter(
            MonitoringTarget.id == target_id
        ).first()
        
        if target:
            print("\n" + "=" * 80)
            print(f"TARGET: {target.name}")
            print("=" * 80)
            print(f"   URL: {target.url}")
            print(f"   Type: {target.target_type}")
            print(f"   Frequency: Every {target.crawl_frequency // 3600} hours")
            print(f"   Active: {target.is_active}")
            print("=" * 80)
            return target
        else:
            print(f"❌ Target {target_id} not found")
            return None
    finally:
        db.close()


def monitor_crawl_logs(target_id, initial_count, timeout=180):
    """Monitor for new crawl logs"""
    print(f"\n⏳ Monitoring for crawl completion (timeout: {timeout}s)...")
    print(f"   This may take time for .onion sites over Tor\n")
    
    db = SessionLocal()
    start_time = time.time()
    
    try:
        while time.time() - start_time < timeout:
            # Check crawl logs
            current_logs = db.query(CrawlLog).filter(
                CrawlLog.target_id == target_id
            ).order_by(CrawlLog.started_at.desc()).all()
            
            if len(current_logs) > initial_count:
                print(f"\n   ✅ New crawl log detected!")
                
                latest_log = current_logs[0]
                print(f"\n   " + "=" * 70)
                print(f"   CRAWL LOG")
                print(f"   " + "=" * 70)
                print(f"   Started: {latest_log.started_at}")
                print(f"   Completed: {latest_log.completed_at}")
                print(f"   Status: {latest_log.status}")
                print(f"   Pages crawled: {latest_log.pages_crawled or 0}")
                
                if latest_log.error_message:
                    print(f"   Error: {latest_log.error_message}")
                
                # Check for findings
                if latest_log.status == "success":
                    findings = db.query(Finding).filter(
                        Finding.target_id == target_id
                    ).all()
                    
                    print(f"\n   🔍 FINDINGS: {len(findings)} total")
                    
                    if findings:
                        print(f"\n   Recent matches:")
                        for finding in findings[-5:]:  # Last 5
                            print(f"      • Pattern: {finding.matched_patterns}")
                            print(f"        URL: {finding.page_url}")
                            print(f"        Found at: {finding.discovered_at}\n")
                    
                    return True
                else:
                    print(f"\n   ⚠️  Crawl status: {latest_log.status}")
                    return False
            
            # Progress indicator
            elapsed = int(time.time() - start_time)
            print(f"\r   Waiting... {elapsed}s elapsed", end='', flush=True)
            
            db.expire_all()
            time.sleep(3)
        
        print(f"\n\n   ⏱️  Timeout after {timeout}s")
        print(f"   Crawl may still be running - check Flower UI")
        return False
        
    finally:
        db.close()


def main():
    print("""
╔══════════════════════════════════════════════════════════════════════════════╗
║                     DIRECT CRAWL TEST (CELERY TASK)                          ║
╚══════════════════════════════════════════════════════════════════════════════╝

This directly queues a crawl task using Celery.
Perfect for testing that the entire pipeline works.
""")
    
    db = SessionLocal()
    
    try:
        # Show available targets
        targets = db.query(MonitoringTarget).filter(
            MonitoringTarget.is_active == True
        ).all()
        
        print("\n📋 AVAILABLE TARGETS:\n")
        for target in targets:
            print(f"   {target.id:2d}. {target.name:<30s} ({target.target_type})")
        
        print("\n" + "=" * 80)
        
        # Get target ID
        target_input = input("Enter target ID to test: ").strip()
        
        try:
            target_id = int(target_input)
        except ValueError:
            print("❌ Invalid ID")
            return
        
        # Get initial log count
        initial_log_count = db.query(CrawlLog).filter(
            CrawlLog.target_id == target_id
        ).count()
        
    finally:
        db.close()
    
    # Show target info
    target = show_target_info(target_id)
    if not target:
        return
    
    print(f"\n⚠️  WARNING: This will attempt to connect to:")
    print(f"   {target.url}")
    print(f"   via Tor network (may be slow or unreachable)\n")
    
    confirm = input("Proceed with crawl test? (yes/no): ").strip().lower()
    
    if confirm != 'yes':
        print("❌ Cancelled")
        return
    
    print("\n" + "=" * 80)
    print("🚀 QUEUEING CRAWL TASK")
    print("=" * 80)
    
    try:
        # Queue the task
        result = crawl_target.delay(target_id)
        
        print(f"\n✅ Task queued successfully!")
        print(f"   Task ID: {result.id}")
        print(f"   Initial status: {result.status}")
        print(f"\n   Monitor at: http://localhost:5555/task/{result.id}")
        
        # Monitor for completion
        success = monitor_crawl_logs(target_id, initial_log_count, timeout=180)
        
        if success:
            print("\n" + "=" * 80)
            print("✅ TEST SUCCESSFUL - SYSTEM IS WORKING!")
            print("=" * 80)
            print("\nYour monitoring system is operational:")
            print("  ✓ Celery workers are processing tasks")
            print("  ✓ Tor connectivity is working")
            print("  ✓ Crawl engine is functional")
            print("  ✓ Database logging is active")
            print("  ✓ Pattern matching is running")
        else:
            print("\n" + "=" * 80)
            print("⚠️  CRAWL INCOMPLETE")
            print("=" * 80)
            print("\nPossible reasons:")
            print("  • .onion site is down/unreachable")
            print("  • Tor circuit issues")
            print("  • Task still running (check Flower)")
            print(f"\nFlower: http://localhost:5555/task/{result.id}")
        
    except Exception as e:
        print(f"\n❌ Error queueing task: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "=" * 80)
    print("📊 VIEW RESULTS:")
    print("=" * 80)
    print("  • Dashboard: http://localhost:8001/dashboard")
    print("  • Flower: http://localhost:5555")
    print("  • View findings: python scripts/view_recent_findings.py")
    print("  • System status: python scripts/diagnose_system.py")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    main()
