"""
View Recent Findings from Dark Web Monitoring
Quick tool to see latest keyword matches
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.database import SessionLocal
from backend.models import Finding, MonitoringTarget, Watchlist
from datetime import datetime, timedelta
from sqlalchemy import desc


def format_context(context, max_length=200):
    """Format context with ellipsis if too long"""
    if not context:
        return "[No context]"
    if len(context) <= max_length:
        return context
    return context[:max_length] + "..."


def view_recent_findings(hours=24, limit=50):
    """Display recent findings"""
    
    db = SessionLocal()
    
    try:
        # Calculate time threshold
        since = datetime.utcnow() - timedelta(hours=hours)
        
        # Query recent findings
        findings = db.query(Finding).filter(
            Finding.discovered_at >= since
        ).order_by(desc(Finding.discovered_at)).limit(limit).all()
        
        if not findings:
            print(f"\n📭 No findings in the last {hours} hours.")
            print("   This could mean:")
            print("   • No keyword matches found (good news!)")
            print("   • Crawlers haven't run recently")
            print("   • Tor connection issues")
            print("\n💡 Check system status: python scripts/system_status.py")
            return
        
        print("\n" + "=" * 80)
        print(f"🔍 RECENT FINDINGS (Last {hours} hours)")
        print("=" * 80)
        print(f"Found: {len(findings)} matches\n")
        
        for i, finding in enumerate(findings, 1):
            # Get severity color
            severity_icons = {
                'critical': '🔴',
                'high': '🟠',
                'medium': '🟡',
                'low': '🟢',
                'info': '⚪'
            }
            icon = severity_icons.get(finding.severity, '⚪')
            
            print(f"{icon} FINDING #{i}")
            print(f"   Date: {finding.discovered_at.strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"   Keyword: '{finding.matched_pattern}'")
            print(f"   Target: {finding.monitoring_target.name}")
            print(f"   URL: {finding.url}")
            print(f"   Severity: {finding.severity.upper()}")
            print(f"   Watchlist: {finding.watchlist.name}")
            print(f"   Context: {format_context(finding.context)}")
            
            if finding.screenshot_url:
                print(f"   Screenshot: {finding.screenshot_url}")
            
            if finding.html_archive_url:
                print(f"   HTML Archive: {finding.html_archive_url}")
            
            print("-" * 80)
        
        # Summary by category
        print("\n📊 SUMMARY BY CATEGORY")
        print("-" * 80)
        
        from collections import Counter
        
        by_watchlist = Counter(f.watchlist.name for f in findings)
        for watchlist, count in by_watchlist.most_common():
            print(f"   {watchlist}: {count} findings")
        
        print("\n📊 SUMMARY BY TARGET")
        print("-" * 80)
        
        by_target = Counter(f.monitoring_target.name for f in findings)
        for target, count in by_target.most_common():
            print(f"   {target}: {count} findings")
        
        print("\n📊 SUMMARY BY SEVERITY")
        print("-" * 80)
        
        by_severity = Counter(f.severity for f in findings)
        for severity in ['critical', 'high', 'medium', 'low', 'info']:
            count = by_severity.get(severity, 0)
            icon = severity_icons.get(severity, '⚪')
            if count > 0:
                print(f"   {icon} {severity.upper()}: {count}")
        
        print("\n" + "=" * 80)
        
        # Export option
        export = input("\n💾 Export to CSV? (y/n): ").strip().lower()
        if export == 'y':
            export_to_csv(findings)
        
    finally:
        db.close()


def export_to_csv(findings):
    """Export findings to CSV file"""
    import csv
    from datetime import datetime
    
    filename = f"findings_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([
            'Date', 'Time', 'Keyword', 'Target', 'URL', 'Severity',
            'Watchlist', 'Context', 'Screenshot', 'HTML Archive'
        ])
        
        for finding in findings:
            writer.writerow([
                finding.discovered_at.strftime('%Y-%m-%d'),
                finding.discovered_at.strftime('%H:%M:%S'),
                finding.matched_pattern,
                finding.monitoring_target.name,
                finding.url,
                finding.severity,
                finding.watchlist.name,
                finding.context,
                finding.screenshot_url or '',
                finding.html_archive_url or ''
            ])
    
    print(f"✅ Exported to {filename}")


def view_findings_by_keyword(keyword):
    """View all findings for a specific keyword"""
    
    db = SessionLocal()
    
    try:
        findings = db.query(Finding).filter(
            Finding.matched_pattern.ilike(f'%{keyword}%')
        ).order_by(desc(Finding.discovered_at)).all()
        
        if not findings:
            print(f"\n📭 No findings for keyword: '{keyword}'")
            return
        
        print("\n" + "=" * 80)
        print(f"🔍 FINDINGS FOR KEYWORD: '{keyword}'")
        print("=" * 80)
        print(f"Total: {len(findings)} matches\n")
        
        for i, finding in enumerate(findings, 1):
            print(f"#{i} [{finding.discovered_at.strftime('%Y-%m-%d %H:%M')}]")
            print(f"   Target: {finding.monitoring_target.name}")
            print(f"   URL: {finding.url}")
            print(f"   Context: {format_context(finding.context)}")
            print("-" * 80)
        
    finally:
        db.close()


def view_statistics():
    """Show overall statistics"""
    
    db = SessionLocal()
    
    try:
        print("\n" + "=" * 80)
        print("📊 OVERALL STATISTICS")
        print("=" * 80)
        
        # Total findings
        total = db.query(Finding).count()
        print(f"\n🎯 Total Findings: {total}")
        
        # Findings by time period
        now = datetime.utcnow()
        
        last_hour = db.query(Finding).filter(
            Finding.discovered_at >= now - timedelta(hours=1)
        ).count()
        
        last_24h = db.query(Finding).filter(
            Finding.discovered_at >= now - timedelta(hours=24)
        ).count()
        
        last_week = db.query(Finding).filter(
            Finding.discovered_at >= now - timedelta(days=7)
        ).count()
        
        print(f"\n⏰ By Time Period:")
        print(f"   Last Hour: {last_hour}")
        print(f"   Last 24 Hours: {last_24h}")
        print(f"   Last Week: {last_week}")
        
        # Active targets
        active_targets = db.query(MonitoringTarget).filter(
            MonitoringTarget.is_active == True
        ).count()
        
        total_targets = db.query(MonitoringTarget).count()
        
        print(f"\n🎯 Monitoring Targets:")
        print(f"   Active: {active_targets}")
        print(f"   Total: {total_targets}")
        
        # Watchlists
        watchlists = db.query(Watchlist).all()
        total_patterns = sum(len(w.patterns) for w in watchlists)
        
        print(f"\n🔑 Keywords:")
        print(f"   Watchlists: {len(watchlists)}")
        print(f"   Total Keywords: {total_patterns}")
        
        print("\n" + "=" * 80)
        
    finally:
        db.close()


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='View recent dark web findings')
    parser.add_argument('--hours', type=int, default=24, help='Hours to look back (default: 24)')
    parser.add_argument('--limit', type=int, default=50, help='Max results (default: 50)')
    parser.add_argument('--keyword', type=str, help='Search for specific keyword')
    parser.add_argument('--stats', action='store_true', help='Show overall statistics')
    
    args = parser.parse_args()
    
    if args.stats:
        view_statistics()
    elif args.keyword:
        view_findings_by_keyword(args.keyword)
    else:
        view_recent_findings(hours=args.hours, limit=args.limit)


if __name__ == "__main__":
    main()
