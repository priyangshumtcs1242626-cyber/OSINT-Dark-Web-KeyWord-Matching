"""
View findings from dark web monitoring system
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.database import SessionLocal
from backend.models import Finding, CrawlLog, MonitoringTarget
import json
from datetime import datetime

def view_findings():
    db = SessionLocal()
    
    try:
        # Get all findings
        findings = db.query(Finding).join(MonitoringTarget).order_by(Finding.discovered_at.desc()).all()
        
        print("\n" + "="*100)
        print(" " * 30 + "🎯 DARK WEB MONITORING RESULTS")
        print("="*100)
        print(f"\n📊 SUMMARY: {len(findings)} keyword matches found across dark web sites")
        print(f"📅 Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*100)
        
        # Group findings by target
        findings_by_target = {}
        for finding in findings:
            target_name = finding.target.name
            if target_name not in findings_by_target:
                findings_by_target[target_name] = []
            findings_by_target[target_name].append(finding)
        
        print(f"\n🌐 FINDINGS FROM {len(findings_by_target)} TARGETS:\n")
        
        for idx, (target_name, target_findings) in enumerate(findings_by_target.items(), 1):
            print(f"\n{'─'*100}")
            print(f"📍 TARGET #{idx}: {target_name}")
            print(f"   Total Matches: {len(target_findings)}")
            print(f"{'─'*100}")
            
            for f_idx, finding in enumerate(target_findings, 1):
                print(f"\n   🔍 FINDING #{f_idx}:")
                print(f"      📅 Discovered: {finding.discovered_at.strftime('%Y-%m-%d %H:%M:%S')}")
                print(f"      🌐 URL: {finding.url}")
                print(f"      📰 Title: {finding.title or 'Not Available'}")
                
                # Parse and display matched patterns nicely
                if finding.matched_patterns:
                    try:
                        patterns = json.loads(finding.matched_patterns) if isinstance(finding.matched_patterns, str) else finding.matched_patterns
                        print(f"\n      🎯 MATCHED KEYWORDS:")
                        for p_idx, pattern in enumerate(patterns, 1):
                            keyword = pattern.get('match_text', pattern.get('pattern', 'Unknown'))
                            pattern_type = pattern.get('pattern_type', 'keyword')
                            context = pattern.get('context', '')[:150]
                            
                            print(f"         [{p_idx}] Keyword: '{keyword}' (Type: {pattern_type})")
                            if context:
                                print(f"             Context: \"{context}...\"")
                    except:
                        print(f"      🎯 Matched Keywords: {finding.matched_patterns}")
                
                # Show content preview
                content_preview = finding.content[:300].replace('\n', ' ').strip()
                print(f"\n      📝 Content Preview:")
                print(f"         {content_preview}...")
                
                # Show screenshot path if available
                if hasattr(finding, 'screenshot_path') and finding.screenshot_path:
                    print(f"      📸 Screenshot: {finding.screenshot_path}")
                
                print(f"      🆔 Finding ID: {finding.id}")
        
        # Show crawl logs summary
        print(f"\n\n{'='*100}")
        print(" " * 35 + "📋 RECENT CRAWL ACTIVITY")
        print("="*100)
        
        recent_logs = db.query(CrawlLog).join(MonitoringTarget).order_by(CrawlLog.started_at.desc()).limit(15).all()
        
        success_count = sum(1 for log in recent_logs if log.status == "success")
        failed_count = sum(1 for log in recent_logs if log.status == "failed")
        running_count = sum(1 for log in recent_logs if log.status == "running")
        
        print(f"\n📊 Status Summary: ✅ {success_count} Success | ❌ {failed_count} Failed | ⏳ {running_count} Running")
        print(f"\n{'─'*100}")
        
        for idx, log in enumerate(recent_logs, 1):
            status_icon = "✅" if log.status == "success" else "❌" if log.status == "failed" else "⏳"
            print(f"\n{status_icon} [{idx}] {log.target.name}")
            print(f"    Status: {log.status.upper()}")
            print(f"    Started: {log.started_at.strftime('%Y-%m-%d %H:%M:%S')}")
            
            if log.completed_at and log.started_at:
                duration = (log.completed_at - log.started_at).total_seconds()
                print(f"    Duration: {int(duration)} seconds")
            elif log.status != "running":
                print(f"    Duration: Incomplete")
            
            if log.findings_count and log.findings_count > 0:
                print(f"    🎯 Findings: {log.findings_count}")
            
            if log.error_message:
                print(f"    ⚠️  Error: {log.error_message[:100]}...")
        
        print(f"\n{'='*100}")
        print(" " * 30 + "🚀 SYSTEM STATUS: OPERATIONAL")
        print("="*100)
        print("\n📌 NEXT STEPS:")
        print("   1. Review findings above for relevant intelligence")
        print("   2. Check screenshots: python scripts/view_screenshots.py")
        print("   3. Manual verification: python scripts/manual_verify.py")
        print("   4. Monitor live: http://localhost:5555 (Flower)")
        print("   5. Dashboard: http://localhost:8001/dashboard")
        print("\n💡 TIP: Screenshots are now saved to 'screenshots/' folder (local fallback)")
        print("="*100 + "\n")
        
    finally:
        db.close()

if __name__ == "__main__":
    view_findings()
