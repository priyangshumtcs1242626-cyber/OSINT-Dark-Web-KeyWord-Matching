"""
Check crawl results and view screenshots
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from backend.database import SessionLocal
from backend.models import MonitoringTarget, CrawlLog, Finding
from datetime import datetime, timedelta
import os

def check_recent_crawls():
    """Check recent crawl results"""
    db = SessionLocal()
    
    try:
        print("\n" + "=" * 80)
        print("RECENT CRAWL RESULTS - LAST 30 MINUTES")
        print("=" * 80)
        
        # Get crawls from last 30 minutes
        cutoff_time = datetime.utcnow() - timedelta(minutes=30)
        
        recent_crawls = db.query(CrawlLog).filter(
            CrawlLog.started_at >= cutoff_time
        ).order_by(CrawlLog.started_at.desc()).all()
        
        print(f"\n📋 Found {len(recent_crawls)} crawls in last 30 minutes\n")
        
        for crawl in recent_crawls:
            status_icon = "✅" if crawl.status == "success" else "❌" if crawl.status == "failed" else "⏳"
            
            print(f"{status_icon} Crawl ID: {crawl.id}")
            print(f"   Target: {crawl.target.name}")
            print(f"   URL: {crawl.target.url}")
            print(f"   Status: {crawl.status}")
            print(f"   Started: {crawl.started_at}")
            
            if crawl.completed_at:
                duration = (crawl.completed_at - crawl.started_at).total_seconds()
                print(f"   Duration: {duration:.2f} seconds")
            
            if crawl.pages_crawled:
                print(f"   Pages Crawled: {crawl.pages_crawled}")
            
            if crawl.findings_count:
                print(f"   � Findings: {crawl.findings_count}")
            
            if crawl.tor_circuit_id:
                print(f"   🧅 Tor Circuit: {crawl.tor_circuit_id}")
            
            if crawl.error_message:
                print(f"   ❌ Error: {crawl.error_message[:150]}")
            
            # Look for screenshots related to this crawl
            screenshot_dir = Path("D:/Dark Web BackUp/screenshots")
            if screenshot_dir.exists():
                # Look for screenshots created around the crawl time
                target_name_clean = crawl.target.name.replace(" ", "_").replace("(", "").replace(")", "")
                crawl_time = crawl.started_at.replace(tzinfo=None) if crawl.started_at.tzinfo else crawl.started_at
                
                for ss_file in screenshot_dir.glob("**/*.png"):
                    ss_time = datetime.fromtimestamp(ss_file.stat().st_mtime)
                    time_diff = abs((ss_time - crawl_time).total_seconds())
                    
                    # If screenshot was created within 5 minutes of crawl
                    if time_diff < 300:
                        print(f"   📸 Screenshot: {ss_file.relative_to(screenshot_dir)}")
            
            # Check for findings from this crawl
            if crawl.findings_count and crawl.findings_count > 0:
                findings = db.query(Finding).filter(
                    Finding.target_id == crawl.target_id,
                    Finding.discovered_at >= crawl.started_at
                ).count()
                
                if findings > 0:
                    print(f"   ✓ Confirmed findings in database: {findings}")
            
            print()
        
        # Check screenshot directory
        print("=" * 80)
        print("SCREENSHOT DIRECTORY")
        print("=" * 80)
        
        screenshot_dir = Path("D:/Dark Web BackUp/screenshots")
        if screenshot_dir.exists():
            screenshots = list(screenshot_dir.glob("**/*.png"))
            print(f"\n📸 Total screenshots found: {len(screenshots)}")
            
            # Show recent screenshots (last 10)
            recent_screenshots = sorted(screenshots, key=lambda x: x.stat().st_mtime, reverse=True)[:10]
            
            if recent_screenshots:
                print(f"\nMost recent screenshots:")
                for i, ss in enumerate(recent_screenshots, 1):
                    mtime = datetime.fromtimestamp(ss.stat().st_mtime)
                    size_kb = ss.stat().st_size / 1024
                    print(f"   {i}. {ss.name}")
                    print(f"      Path: {ss}")
                    print(f"      Size: {size_kb:.2f} KB")
                    print(f"      Created: {mtime}")
                    print()
        else:
            print(f"\n❌ Screenshot directory not found: {screenshot_dir}")
        
        print("=" * 80)
        
    finally:
        db.close()


def trigger_new_crawl_for_screenshots():
    """Trigger a new crawl to generate fresh screenshots"""
    db = SessionLocal()
    
    try:
        # Pick a target that's likely to work (Tor66 or Dread Forum)
        target = db.query(MonitoringTarget).filter(
            MonitoringTarget.id == 5,  # Tor66
            MonitoringTarget.is_active == True
        ).first()
        
        if not target:
            print("❌ Target not found")
            return None
        
        print("\n" + "=" * 80)
        print("TRIGGERING NEW CRAWL FOR SCREENSHOTS")
        print("=" * 80)
        
        print(f"\n🚀 Target: {target.name}")
        print(f"   URL: {target.url}")
        print(f"   Type: {target.target_type}")
        
        from backend.crawler.tasks import crawl_target
        
        # Queue the task
        result = crawl_target.delay(target.id)
        
        print(f"\n✅ Crawl task queued!")
        print(f"   Task ID: {result.id}")
        print(f"   Monitor: http://localhost:5555/task/{result.id}")
        print(f"\n⏳ This may take 2-5 minutes due to Tor network...")
        print(f"   Watch your crawler worker terminal for progress!")
        
        return result.id
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return None
        
    finally:
        db.close()


if __name__ == "__main__":
    print("""
╔══════════════════════════════════════════════════════════════════════════════╗
║                   CRAWL RESULTS & SCREENSHOT VIEWER                          ║
╚══════════════════════════════════════════════════════════════════════════════╝
""")
    
    # Check recent crawls
    check_recent_crawls()
    
    # Ask if user wants to trigger a new crawl
    print("\n" + "=" * 80)
    response = input("Trigger a NEW crawl to capture fresh screenshots? (yes/no): ").strip().lower()
    
    if response == 'yes':
        task_id = trigger_new_crawl_for_screenshots()
        
        if task_id:
            print("\n" + "=" * 80)
            print("WHAT TO DO NEXT:")
            print("=" * 80)
            print("1. Watch your crawler worker terminal for execution logs")
            print("2. Check Flower UI: http://localhost:5555")
            print("3. Wait 2-5 minutes for crawl to complete")
            print("4. Run this script again to see the new results!")
            print("=" * 80)
    else:
        print("\n✓ No new crawl triggered")
