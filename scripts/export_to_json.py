"""
Export Findings to JSON for Custom Analysis
Generates structured JSON with all finding data
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import json
from datetime import datetime, timedelta
from backend.database import SessionLocal
from backend.models import Finding


def export_findings_to_json(output_file=None, days=None, pretty=True):
    """Export all findings to JSON"""
    
    if output_file is None:
        output_file = f"findings_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    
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
        
        print(f"\n📊 Exporting {len(findings)} findings to JSON...")
        
        # Build JSON structure
        data = {
            "export_metadata": {
                "export_date": datetime.utcnow().isoformat(),
                "total_findings": len(findings),
                "days_included": days if days else "all",
                "generated_by": "Dark Web Monitoring System"
            },
            "findings": []
        }
        
        for finding in findings:
            finding_data = {
                "id": finding.id,
                "discovered_at": finding.discovered_at.isoformat(),
                "matched_pattern": finding.matched_pattern,
                "url": finding.url,
                "severity": finding.severity,
                "context": finding.context,
                "screenshot_url": finding.screenshot_url,
                "html_archive_url": finding.html_archive_url,
                "metadata": finding.metadata_,
                "target": {
                    "id": finding.monitoring_target.id,
                    "name": finding.monitoring_target.name,
                    "type": finding.monitoring_target.target_type,
                    "url": finding.monitoring_target.url
                },
                "watchlist": {
                    "id": finding.watchlist.id,
                    "name": finding.watchlist.name,
                    "category": finding.watchlist.category
                }
            }
            
            data["findings"].append(finding_data)
        
        # Add statistics
        from collections import Counter
        
        data["statistics"] = {
            "by_severity": dict(Counter(f.severity for f in findings)),
            "by_target": dict(Counter(f.monitoring_target.name for f in findings)),
            "by_watchlist": dict(Counter(f.watchlist.name for f in findings)),
            "by_date": dict(Counter(f.discovered_at.strftime('%Y-%m-%d') for f in findings))
        }
        
        # Write JSON
        with open(output_file, 'w', encoding='utf-8') as f:
            if pretty:
                json.dump(data, f, indent=2, ensure_ascii=False)
            else:
                json.dump(data, f, ensure_ascii=False)
        
        print(f"✅ Exported to: {output_file}")
        print(f"\n📈 Export Summary:")
        print(f"   Total Findings: {len(findings)}")
        print(f"   File Size: {Path(output_file).stat().st_size / 1024:.1f} KB")
        
        print(f"\n💡 Use this JSON for:")
        print(f"   • Python data analysis (pandas, matplotlib)")
        print(f"   • JavaScript visualization (D3.js, Chart.js)")
        print(f"   • Custom reporting scripts")
        print(f"   • Machine learning datasets")
        
    finally:
        db.close()


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Export findings to JSON')
    parser.add_argument('--output', '-o', type=str, help='Output filename')
    parser.add_argument('--days', '-d', type=int, help='Only export last N days')
    parser.add_argument('--compact', action='store_true', help='Compact JSON (no pretty print)')
    
    args = parser.parse_args()
    
    export_findings_to_json(
        output_file=args.output,
        days=args.days,
        pretty=not args.compact
    )


if __name__ == "__main__":
    main()
