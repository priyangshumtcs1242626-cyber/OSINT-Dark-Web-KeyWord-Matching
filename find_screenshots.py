"""
Find screenshots and check where they're stored
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from backend.database import SessionLocal
from backend.models import CrawlLog, Finding
from datetime import datetime, timedelta

def find_screenshots():
    """Find screenshots on disk and in database"""
    
    print("\n" + "=" * 80)
    print("SCREENSHOT LOCATION ANALYSIS")
    print("=" * 80)
    
    # Check file system
    base_dir = Path("D:/Dark Web BackUp")
    screenshot_locations = [
        base_dir / "screenshots",
        base_dir / "html_archives",
        base_dir / "evidence"
    ]
    
    print("\n📂 CHECKING FILE SYSTEM:")
    print("-" * 80)
    
    for location in screenshot_locations:
        if location.exists():
            files = list(location.glob("**/*"))
            image_files = [f for f in files if f.suffix.lower() in ['.png', '.jpg', '.jpeg']]
            html_files = [f for f in files if f.suffix.lower() in ['.html', '.htm']]
            
            print(f"\n📁 {location.name}/")
            print(f"   Total files: {len(files)}")
            print(f"   Images: {len(image_files)}")
            print(f"   HTML: {len(html_files)}")
            
            if image_files:
                print(f"\n   Recent screenshots:")
                recent = sorted(image_files, key=lambda x: x.stat().st_mtime, reverse=True)[:5]
                for img in recent:
                    mtime = datetime.fromtimestamp(img.stat().st_mtime)
                    size_kb = img.stat().st_size / 1024
                    rel_path = img.relative_to(location)
                    print(f"   • {rel_path}")
                    print(f"     Size: {size_kb:.2f} KB | Created: {mtime}")
        else:
            print(f"\n❌ {location} - Not found")
    
    # Check database for findings with screenshots
    db = SessionLocal()
    try:
        print("\n" + "=" * 80)
        print("DATABASE - RECENT FINDINGS WITH POTENTIAL SCREENSHOTS")
        print("=" * 80)
        
        recent_time = datetime.utcnow() - timedelta(hours=24)
        findings = db.query(Finding).filter(
            Finding.discovered_at >= recent_time
        ).order_by(Finding.discovered_at.desc()).limit(10).all()
        
        print(f"\n📋 Recent findings (last 24 hours): {len(findings)}")
        
        for i, finding in enumerate(findings, 1):
            print(f"\n{i}. Finding ID: {finding.id}")
            print(f"   Target: {finding.target.name}")
            print(f"   Discovered: {finding.discovered_at}")
            print(f"   Matched: {finding.matched_patterns[:100]}")
            
            # Check for associated crawl log
            crawl = db.query(CrawlLog).filter(
                CrawlLog.target_id == finding.target_id,
                CrawlLog.started_at <= finding.discovered_at,
                CrawlLog.status == 'success'
            ).order_by(CrawlLog.started_at.desc()).first()
            
            if crawl:
                print(f"   Crawl ID: {crawl.id}")
                print(f"   Findings in crawl: {crawl.findings_count}")
        
        print("\n" + "=" * 80)
        print("RECOMMENDATION")
        print("=" * 80)
        print("\n💡 Screenshots are only captured when:")
        print("   1. The site loads successfully (no timeout)")
        print("   2. Pattern matches are found")
        print("   3. The browser can take a screenshot")
        print("\n📸 To get screenshots:")
        print("   • Wait for sites to be responsive (not timing out)")
        print("   • Ensure watchlist patterns match content on the sites")
        print("   • Check MinIO object storage (http://localhost:9001)")
        print("\n" + "=" * 80)
        
    finally:
        db.close()

if __name__ == "__main__":
    find_screenshots()
