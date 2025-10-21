"""
Trigger manual crawl via API and monitor results
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import requests
import time
from backend.database import SessionLocal
from backend.models import MonitoringTarget, CrawlLog, Finding

def trigger_api_crawl(target_id):
    """Trigger crawl via API endpoint"""
    print(f"\n🚀 Triggering crawl for target {target_id} via API...")
    
    try:
        url = f"http://localhost:8001/api/v1/targets/{target_id}/crawl"
        
        response = requests.post(url, headers={"Content-Type": "application/json"}, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Crawl triggered successfully!")
            print(f"   Task ID: {data.get('task_id', 'N/A')}")
            print(f"   Message: {data.get('message', 'N/A')}")
            return data.get('task_id')
        else:
            print(f"❌ API Error: {response.status_code}")
            print(f"   {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return None


def wait_for_results(target_id, timeout=180):
    """Wait for crawl to complete and show results"""
    print(f"\n⏳ Waiting for crawl results (timeout: {timeout}s)...")
    print("   Note: Dark web sites may take several minutes\n")
    
    db = SessionLocal()
    start_time = time.time()
    last_log_count = 0
    
    try:
        while time.time() - start_time < timeout:
            # Check for new crawl logs
            logs = db.query(CrawlLog).filter(
                CrawlLog.target_id == target_id
            ).order_by(CrawlLog.started_at.desc()).limit(1).all()
            
            if logs and len(logs) > last_log_count:
                last_log_count = len(logs)
                log = logs[0]
                
                print(f"   [{time.strftime('%H:%M:%S')}] New crawl log detected!")
                print(f"   Status: {log.status}")
                
                if log.status == "success":
                    print(f"   ✅ Pages crawled: {log.pages_crawled}")
                    
                    # Check for findings
                    findings = db.query(Finding).filter(
                        Finding.target_id == target_id
                    ).count()
                    
                    print(f"   🔍 Total findings for this target: {findings}")
                    
                    if findings > 0:
                        recent = db.query(Finding).filter(
                            Finding.target_id == target_id
                        ).order_by(Finding.discovered_at.desc()).limit(5).all()
                        
                        print("\n   Recent matches:")
                        for finding in recent:
                            print(f"      • {finding.matched_patterns}")
                    
                    return True
                    
                elif log.status == "failed":
                    print(f"   ❌ Error: {log.error_message}")
                    return False
            
            # Refresh session
            db.expire_all()
            time.sleep(5)
        
        print(f"\n   ⏱️  Timeout reached")
        return False
        
    finally:
        db.close()


def show_all_activity():
    """Show all recent activity"""
    print("\n" + "=" * 80)
    print("RECENT ACTIVITY")
    print("=" * 80)
    
    db = SessionLocal()
    
    try:
        # All crawl logs
        logs = db.query(CrawlLog).order_by(CrawlLog.started_at.desc()).limit(10).all()
        
        print(f"\n📋 Recent Crawl Logs: {len(logs)}")
        
        for log in logs:
            status_icon = "✅" if log.status == "success" else "❌" if log.status == "failed" else "⏳"
            print(f"\n   {status_icon} [{log.started_at.strftime('%Y-%m-%d %H:%M:%S')}]")
            print(f"      Target: {log.target.name}")
            print(f"      Status: {log.status}")
            if log.pages_crawled:
                print(f"      Pages: {log.pages_crawled}")
            if log.error_message:
                print(f"      Error: {log.error_message[:150]}")
        
        # All findings
        findings = db.query(Finding).order_by(Finding.discovered_at.desc()).limit(10).all()
        
        print(f"\n🔍 Recent Findings: {len(findings)}")
        
        for finding in findings:
            print(f"\n   • [{finding.discovered_at.strftime('%Y-%m-%d %H:%M:%S')}]")
            print(f"     Target: {finding.target.name}")
            print(f"     Patterns: {finding.matched_patterns}")
            print(f"     URL: {finding.page_url}")
        
    finally:
        db.close()


def main():
    print("""
╔══════════════════════════════════════════════════════════════════════════════╗
║                    MANUAL CRAWL TEST VIA API                                 ║
╚══════════════════════════════════════════════════════════════════════════════╝

This will trigger a crawl using the API endpoint and monitor for results.
""")
    
    db = SessionLocal()
    
    try:
        # Show targets
        targets = db.query(MonitoringTarget).filter(
            MonitoringTarget.is_active == True
        ).all()
        
        print("\nAvailable targets:")
        for target in targets[:5]:  # Show first 5
            print(f"   {target.id}. {target.name} ({target.target_type})")
        
        # Get input
        target_id = input(f"\nEnter target ID to test (1-{len(targets)}): ").strip()
        
        try:
            target_id = int(target_id)
        except:
            print("❌ Invalid ID")
            return
        
        # Verify target
        target = db.query(MonitoringTarget).filter(
            MonitoringTarget.id == target_id
        ).first()
        
        if not target:
            print(f"❌ Target {target_id} not found")
            return
        
        print(f"\n✓ Selected: {target.name}")
        print(f"  URL: {target.url}")
        
        # Trigger crawl
        task_id = trigger_api_crawl(target_id)
        
        if task_id:
            # Wait for results
            success = wait_for_results(target_id, timeout=180)
            
            if success:
                print("\n✅ Crawl completed successfully!")
            else:
                print("\n⚠️  Check Flower for task status:")
                print(f"   http://localhost:5555/task/{task_id}")
        
        # Show all activity
        show_all_activity()
        
    finally:
        db.close()
    
    print("\n" + "=" * 80)
    print("💡 NEXT STEPS:")
    print("=" * 80)
    print("  • View dashboard: http://localhost:8001/dashboard")
    print("  • Monitor tasks: http://localhost:5555")
    print("  • Check findings: python scripts/view_recent_findings.py")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    main()
