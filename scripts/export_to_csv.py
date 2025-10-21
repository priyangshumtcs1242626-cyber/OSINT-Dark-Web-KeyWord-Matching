"""
Export Findings to CSV for Analysis
Generates Excel-compatible CSV file with all findings
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import csv
from datetime import datetime, timedelta
from backend.database import SessionLocal
from backend.models import Finding


def export_findings_to_csv(output_file=None, days=None):
    """Export all findings to CSV"""
    
    if output_file is None:
        output_file = f"findings_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    
    db = SessionLocal()
    
    try:
        # Build query
        query = db.query(Finding)
        
        if days:
            since = datetime.utcnow() - timedelta(days=days)
            query = query.filter(Finding.discovered_at >= since)
        
        findings = query.all()
        
        if not findings:
            print(f"\n📭 No findings to export")
            return
        
        print(f"\n📊 Exporting {len(findings)} findings to CSV...")
        
        # Write CSV
        with open(output_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            
            # Header
            writer.writerow([
                'ID',
                'Date',
                'Time',
                'Timestamp (ISO)',
                'Keyword Matched',
                'Marketplace/Forum',
                'Target Type',
                'URL',
                'Severity',
                'Watchlist Category',
                'Context',
                'Screenshot URL',
                'HTML Archive URL',
                'Metadata'
            ])
            
            # Data rows
            for finding in findings:
                writer.writerow([
                    finding.id,
                    finding.discovered_at.strftime('%Y-%m-%d'),
                    finding.discovered_at.strftime('%H:%M:%S'),
                    finding.discovered_at.isoformat(),
                    finding.matched_pattern,
                    finding.monitoring_target.name,
                    finding.monitoring_target.target_type,
                    finding.url,
                    finding.severity,
                    finding.watchlist.name,
                    finding.context or '',
                    finding.screenshot_url or '',
                    finding.html_archive_url or '',
                    str(finding.metadata_) if finding.metadata_ else ''
                ])
        
        print(f"✅ Exported to: {output_file}")
        print(f"\n📈 Export Summary:")
        print(f"   Total Findings: {len(findings)}")
        
        # Show breakdown
        from collections import Counter
        
        by_severity = Counter(f.severity for f in findings)
        print(f"\n   By Severity:")
        for severity in ['critical', 'high', 'medium', 'low', 'info']:
            count = by_severity.get(severity, 0)
            if count > 0:
                print(f"     • {severity.upper()}: {count}")
        
        by_target = Counter(f.monitoring_target.name for f in findings)
        print(f"\n   Top Targets:")
        for target, count in by_target.most_common(5):
            print(f"     • {target}: {count}")
        
        by_watchlist = Counter(f.watchlist.name for f in findings)
        print(f"\n   Top Categories:")
        for watchlist, count in by_watchlist.most_common(5):
            print(f"     • {watchlist}: {count}")
        
        print(f"\n💡 Open in Excel:")
        print(f"   1. Right-click {output_file}")
        print(f"   2. Open with → Excel")
        print(f"   3. Create Pivot Tables for analysis")
        
    finally:
        db.close()


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Export findings to CSV')
    parser.add_argument('--output', '-o', type=str, help='Output filename')
    parser.add_argument('--days', '-d', type=int, help='Only export last N days')
    
    args = parser.parse_args()
    
    export_findings_to_csv(output_file=args.output, days=args.days)


if __name__ == "__main__":
    main()
