"""
Analyze which targets are working vs failing
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from backend.database import SessionLocal
from backend.models import MonitoringTarget, CrawlLog
from datetime import datetime, timedelta
from sqlalchemy import func

def analyze_target_health():
    """Analyze which targets are healthy vs failing"""
    db = SessionLocal()
    
    try:
        print("\n" + "=" * 80)
        print("TARGET HEALTH ANALYSIS - LAST 24 HOURS")
        print("=" * 80)
        
        # Get all targets
        targets = db.query(MonitoringTarget).filter(
            MonitoringTarget.is_active == True
        ).all()
        
        cutoff_time = datetime.utcnow() - timedelta(hours=24)
        
        healthy_targets = []
        failing_targets = []
        
        for target in targets:
            # Get recent crawl logs
            recent_crawls = db.query(CrawlLog).filter(
                CrawlLog.target_id == target.id,
                CrawlLog.started_at >= cutoff_time
            ).order_by(CrawlLog.started_at.desc()).limit(10).all()
            
            if not recent_crawls:
                print(f"\n⚠️  {target.name}")
                print(f"   Status: No recent crawls")
                print(f"   URL: {target.url}")
                continue
            
            # Calculate success rate
            total_crawls = len(recent_crawls)
            successful_crawls = sum(1 for c in recent_crawls if c.status == "success")
            success_rate = (successful_crawls / total_crawls) * 100 if total_crawls > 0 else 0
            
            if success_rate >= 50:
                icon = "✅"
                healthy_targets.append(target)
            elif success_rate > 0:
                icon = "⚠️ "
            else:
                icon = "❌"
                failing_targets.append(target)
            
            print(f"\n{icon} {target.name}")
            print(f"   URL: {target.url}")
            print(f"   Recent Crawls: {total_crawls}")
            print(f"   Successful: {successful_crawls}")
            print(f"   Success Rate: {success_rate:.1f}%")
            
            if recent_crawls:
                last_crawl = recent_crawls[0]
                print(f"   Last Status: {last_crawl.status}")
                if last_crawl.error_message:
                    error_preview = last_crawl.error_message[:80]
                    print(f"   Last Error: {error_preview}...")
        
        print("\n" + "=" * 80)
        print("SUMMARY")
        print("=" * 80)
        print(f"✅ Healthy Targets: {len(healthy_targets)}")
        for t in healthy_targets:
            print(f"   - {t.name}")
        
        print(f"\n❌ Failing Targets: {len(failing_targets)}")
        for t in failing_targets:
            print(f"   - {t.name} ({t.url})")
        
        print("\n" + "=" * 80)
        print("RECOMMENDATION")
        print("=" * 80)
        
        if failing_targets:
            print("\n⚠️  The following targets are consistently failing:")
            print("   These sites may be shut down, seized, or moved to new addresses.")
            print("\n   Options:")
            print("   1. Disable these targets to reduce failed crawls")
            print("   2. Search for updated .onion addresses")
            print("   3. Wait - dark web sites sometimes come back online")
            
            print("\n   To disable failing targets, respond 'yes' below:")
            response = input("\nDisable consistently failing targets? (yes/no): ").strip().lower()
            
            if response == 'yes':
                for target in failing_targets:
                    target.is_active = False
                    print(f"   ✓ Disabled: {target.name}")
                
                db.commit()
                print(f"\n✅ Disabled {len(failing_targets)} failing targets")
                print("   The crawler will now focus on working sites only!")
            else:
                print("\n✓ No changes made")
        else:
            print("\n✅ All active targets are healthy!")
        
        print("\n" + "=" * 80)
        
    finally:
        db.close()

if __name__ == "__main__":
    print("""
╔══════════════════════════════════════════════════════════════════════════════╗
║                     TARGET HEALTH ANALYSIS                                   ║
╚══════════════════════════════════════════════════════════════════════════════╝
""")
    analyze_target_health()
