"""
Quick test crawl - automatically trigger and show results
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from backend.database import SessionLocal
from backend.models import MonitoringTarget, CrawlLog, Finding
import time

def show_results():
    """Show recent crawl results and findings"""
    db = SessionLocal()
    
    try:
        print("\n" + "=" * 80)
        print("DARK WEB MONITORING SYSTEM - CURRENT RESULTS")
        print("=" * 80)
        
        # Show active targets
        targets = db.query(MonitoringTarget).filter(
            MonitoringTarget.is_active == True
        ).count()
        
        print(f"\n📍 Active Monitoring Targets: {targets}")
        
        # Recent crawl logs
        recent_crawls = db.query(CrawlLog).order_by(
            CrawlLog.started_at.desc()
        ).limit(10).all()
        
        print(f"\n📋 RECENT CRAWL LOGS: {len(recent_crawls)}")
        print("-" * 80)
        
        for log in recent_crawls:
            status_icon = "✅" if log.status == "success" else "❌" if log.status == "failed" else "⏳"
            print(f"{status_icon} [{log.started_at.strftime('%Y-%m-%d %H:%M:%S')}]")
            print(f"   Target: {log.target.name}")
            print(f"   Status: {log.status}")
            if log.pages_crawled:
                print(f"   Pages: {log.pages_crawled}")
            if log.error_message:
                print(f"   Error: {log.error_message[:100]}")
            print()
        
        # Total findings
        total_findings = db.query(Finding).count()
        
        print("=" * 80)
        print(f"🔍 TOTAL FINDINGS: {total_findings}")
        print("=" * 80)
        
        if total_findings > 0:
            recent_findings = db.query(Finding).order_by(
                Finding.discovered_at.desc()
            ).limit(10).all()
            
            print(f"\nRecent matches:")
            for i, finding in enumerate(recent_findings, 1):
                print(f"\n{i}. [{finding.discovered_at.strftime('%Y-%m-%d %H:%M:%S')}]")
                print(f"   Target: {finding.target.name}")
                print(f"   URL: {finding.target.url}")
                print(f"   Pattern: {finding.matched_patterns[:100]}")
                if hasattr(finding, 'content_snippet') and finding.content_snippet:
                    snippet = finding.content_snippet[:200].replace('\n', ' ')
                    print(f"   Snippet: {snippet}...")
        else:
            print("\n   No findings yet")
        
        print("\n" + "=" * 80)
        print("📊 VIEW MORE DETAILS:")
        print("=" * 80)
        print("  • Flower UI: http://localhost:5555")
        print("  • Dashboard: http://localhost:8001/dashboard")
        print("=" * 80 + "\n")
        
    finally:
        db.close()


def trigger_new_crawl(target_id=6):
    """Trigger a new crawl for testing"""
    db = SessionLocal()
    
    try:
        target = db.query(MonitoringTarget).filter(
            MonitoringTarget.id == target_id
        ).first()
        
        if not target:
            print(f"❌ Target ID {target_id} not found")
            return
        
        print(f"\n🚀 Triggering crawl for: {target.name}")
        print(f"   URL: {target.url}")
        
        try:
            from backend.crawler.tasks import crawl_target
            
            # Queue the task
            result = crawl_target.delay(target_id)
            
            print(f"✅ Crawl task queued!")
            print(f"   Task ID: {result.id}")
            print(f"   Monitor at: http://localhost:5555/task/{result.id}")
            
            return result.id
            
        except Exception as e:
            print(f"❌ Error: {e}")
            import traceback
            traceback.print_exc()
            return None
            
    finally:
        db.close()


if __name__ == "__main__":
    print("""
╔══════════════════════════════════════════════════════════════════════════════╗
║                    QUICK TEST CRAWL - VIEW RESULTS                           ║
╚══════════════════════════════════════════════════════════════════════════════╝
""")
    
    # Show current results
    show_results()
    
    # Ask if user wants to trigger a new crawl
    print("\nWould you like to trigger a new test crawl?")
    print("This will queue a crawl task (Target: Dread Forum)")
    response = input("Enter 'yes' to proceed: ").strip().lower()
    
    if response == 'yes':
        trigger_new_crawl(target_id=6)
        print("\n⏳ Task queued! Check Flower UI to monitor progress.")
        print("   It may take several minutes due to Tor network latency.")
    else:
        print("\n✓ Skipped new crawl trigger")
