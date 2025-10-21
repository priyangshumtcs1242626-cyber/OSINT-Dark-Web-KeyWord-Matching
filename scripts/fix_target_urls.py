"""
Fix URLs in database that are missing http:// prefix
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.database import SessionLocal
from backend.models import MonitoringTarget

def fix_urls():
    """Add http:// prefix to URLs that are missing it"""
    db = SessionLocal()
    
    try:
        targets = db.query(MonitoringTarget).all()
        
        fixed_count = 0
        
        print("\n" + "=" * 80)
        print("FIXING TARGET URLs")
        print("=" * 80)
        
        for target in targets:
            if target.url and not target.url.startswith(('http://', 'https://')):
                old_url = target.url
                target.url = f"http://{old_url}"
                fixed_count += 1
                
                print(f"\n✓ Fixed: {target.name}")
                print(f"  Before: {old_url}")
                print(f"  After:  {target.url}")
        
        if fixed_count > 0:
            db.commit()
            print(f"\n✅ Fixed {fixed_count} URLs")
        else:
            print("\n✓ All URLs already have proper protocol prefix")
        
        print("=" * 80 + "\n")
        
    finally:
        db.close()


if __name__ == "__main__":
    fix_urls()
