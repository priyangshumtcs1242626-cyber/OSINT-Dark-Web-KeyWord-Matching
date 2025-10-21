"""
Interactive Keyword Management Tool
Allows researchers to add/remove/view custom keywords dynamically
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.database import SessionLocal
from backend.models import Watchlist, WatchlistPattern
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def list_watchlists(db):
    """Display all watchlists"""
    watchlists = db.query(Watchlist).all()
    
    print("\n" + "=" * 70)
    print("CURRENT WATCHLISTS")
    print("=" * 70)
    
    for wl in watchlists:
        pattern_count = db.query(WatchlistPattern).filter(
            WatchlistPattern.watchlist_id == wl.id,
            WatchlistPattern.is_active == True
        ).count()
        
        status = "✓ Active" if wl.is_active else "✗ Inactive"
        print(f"\nID: {wl.id} | {wl.name} ({status})")
        print(f"   Patterns: {pattern_count} | Priority: {wl.alert_priority}")
        print(f"   Description: {wl.description}")


def view_patterns(db, watchlist_id):
    """View all patterns in a watchlist"""
    watchlist = db.query(Watchlist).filter(Watchlist.id == watchlist_id).first()
    
    if not watchlist:
        print(f"❌ Watchlist ID {watchlist_id} not found!")
        return
    
    patterns = db.query(WatchlistPattern).filter(
        WatchlistPattern.watchlist_id == watchlist_id
    ).all()
    
    print("\n" + "=" * 70)
    print(f"PATTERNS IN: {watchlist.name}")
    print("=" * 70)
    
    if not patterns:
        print("No patterns found.")
        return
    
    keyword_patterns = [p for p in patterns if p.pattern_type == 'keyword']
    regex_patterns = [p for p in patterns if p.pattern_type == 'regex']
    
    if keyword_patterns:
        print(f"\n📝 KEYWORDS ({len(keyword_patterns)}):")
        for i, p in enumerate(keyword_patterns, 1):
            status = "✓" if p.is_active else "✗"
            print(f"   {i}. [{status}] {p.pattern_value}")
    
    if regex_patterns:
        print(f"\n🔍 REGEX PATTERNS ({len(regex_patterns)}):")
        for i, p in enumerate(regex_patterns, 1):
            status = "✓" if p.is_active else "✗"
            print(f"   {i}. [{status}] {p.pattern_value}")


def add_custom_keyword(db, keyword, watchlist_name="Custom Research Keywords"):
    """Add a custom keyword to monitoring"""
    
    # Get admin user
    from backend.models import User
    admin_user = db.query(User).filter(User.username == "admin").first()
    if not admin_user:
        print("❌ Admin user not found. Run init_db.py first.")
        return None
    
    # Get or create custom watchlist
    watchlist = db.query(Watchlist).filter(
        Watchlist.name == watchlist_name,
        Watchlist.user_id == admin_user.id
    ).first()
    
    if not watchlist:
        print(f"\n📝 Creating new watchlist: '{watchlist_name}'")
        watchlist = Watchlist(
            name=watchlist_name,
            description="Custom keywords added by researcher",
            user_id=admin_user.id,
            is_active=True,
            is_shared=True,
            priority=3  # Medium priority
        )
        db.add(watchlist)
        db.flush()  # Get ID
        print(f"✓ Watchlist created with ID: {watchlist.id}")
    
    # Check if keyword already exists
    existing = db.query(WatchlistPattern).filter(
        WatchlistPattern.watchlist_id == watchlist.id,
        WatchlistPattern.pattern_value == keyword,
        WatchlistPattern.pattern_type == 'keyword'
    ).first()
    
    if existing:
        print(f"\n⚠️  Keyword '{keyword}' already exists!")
        print(f"   Status: {'Active' if existing.is_active else 'Inactive'}")
        
        if not existing.is_active:
            response = input("   Reactivate it? (yes/no): ").strip().lower()
            if response == 'yes':
                existing.is_active = True
                db.commit()
                print("   ✓ Keyword reactivated!")
        return existing.id
    
    # Add new keyword
    pattern = WatchlistPattern(
        watchlist_id=watchlist.id,
        pattern_value=keyword,
        pattern_type='keyword',
        case_sensitive=False,
        is_active=True
    )
    
    db.add(pattern)
    db.commit()
    
    print(f"\n✓ Keyword '{keyword}' added successfully!")
    print(f"   Watchlist: {watchlist.name}")
    print(f"   Pattern ID: {pattern.id}")
    print(f"   Will be detected in next crawl")
    
    return pattern.id


def add_multiple_keywords(db):
    """Interactive mode to add multiple keywords"""
    
    print("\n" + "=" * 70)
    print("ADD CUSTOM KEYWORDS")
    print("=" * 70)
    print("Enter keywords one per line. Type 'done' when finished.")
    print("Example: nfsu.in, darkwebsite.com, specific-vendor-name")
    print("-" * 70)
    
    keywords_added = []
    
    while True:
        keyword = input("\nEnter keyword (or 'done'): ").strip()
        
        if keyword.lower() == 'done':
            break
        
        if not keyword:
            print("⚠️  Empty keyword, skipped.")
            continue
        
        # Ask for case sensitivity
        case_sensitive = input(f"  Case-sensitive match for '{keyword}'? (yes/no, default=no): ").strip().lower() == 'yes'
        
        # Ask for alert priority
        print("  Alert priority: LOW, MEDIUM, HIGH, CRITICAL")
        priority = input(f"  Priority for '{keyword}' (default=MEDIUM): ").strip().upper()
        if priority not in ['LOW', 'MEDIUM', 'HIGH', 'CRITICAL']:
            priority = 'MEDIUM'
        
        # Create/get watchlist for this priority
        watchlist_name = f"Custom Research Keywords ({priority} Priority)"
        
        # Get admin user
        from backend.models import User
        admin_user = db.query(User).filter(User.username == "admin").first()
        
        watchlist = db.query(Watchlist).filter(
            Watchlist.name == watchlist_name,
            Watchlist.user_id == admin_user.id
        ).first()
        
        if not watchlist:
            # Map priority to numeric value
            priority_map = {"LOW": 1, "MEDIUM": 3, "HIGH": 4, "CRITICAL": 5}
            numeric_priority = priority_map.get(priority, 3)
            
            watchlist = Watchlist(
                name=watchlist_name,
                description=f"Custom keywords with {priority} priority",
                user_id=admin_user.id,
                is_active=True,
                is_shared=True,
                priority=numeric_priority
            )
            db.add(watchlist)
            db.flush()  # Get ID
        
        # Check if exists
        existing = db.query(WatchlistPattern).filter(
            WatchlistPattern.watchlist_id == watchlist.id,
            WatchlistPattern.pattern_value == keyword,
            WatchlistPattern.pattern_type == 'keyword'
        ).first()
        
        if existing:
            print(f"  ⚠️  Keyword already exists!")
            continue
        
        # Add keyword
        pattern = WatchlistPattern(
            watchlist_id=watchlist.id,
            pattern_value=keyword,
            pattern_type='keyword',
            case_sensitive=case_sensitive,
            is_active=True
        )
        
        db.add(pattern)
        db.commit()
        
        print(f"  ✓ Added: '{keyword}' (Priority: {priority}, Case-sensitive: {case_sensitive})")
        keywords_added.append(keyword)
    
    print("\n" + "=" * 70)
    print(f"✓ SUMMARY: {len(keywords_added)} keywords added")
    print("=" * 70)
    
    if keywords_added:
        print("\nKeywords added:")
        for kw in keywords_added:
            print(f"  • {kw}")
        
        print("\n🔍 These keywords will be detected in the next crawl.")
        print("💡 Tip: Run a manual crawl to test immediately:")
        print("   python scripts/manual_crawl.py --target-id 1")


def remove_keyword(db, keyword):
    """Remove (deactivate) a keyword"""
    
    pattern = db.query(WatchlistPattern).filter(
        WatchlistPattern.pattern_value == keyword,
        WatchlistPattern.pattern_type == 'keyword'
    ).first()
    
    if not pattern:
        print(f"❌ Keyword '{keyword}' not found!")
        return False
    
    pattern.is_active = False
    db.commit()
    
    print(f"✓ Keyword '{keyword}' deactivated")
    print("  (It won't be detected in future crawls)")
    return True


def search_keyword(db, search_term):
    """Search for keywords matching a term"""
    
    patterns = db.query(WatchlistPattern).filter(
        WatchlistPattern.pattern_value.ilike(f'%{search_term}%'),
        WatchlistPattern.pattern_type == 'keyword'
    ).all()
    
    print(f"\n🔍 Found {len(patterns)} matching keywords:")
    
    for p in patterns:
        watchlist = db.query(Watchlist).filter(Watchlist.id == p.watchlist_id).first()
        status = "✓ Active" if p.is_active else "✗ Inactive"
        print(f"  • {p.pattern_value} ({status}) - {watchlist.name}")


def main():
    """Main interactive menu"""
    
    db = SessionLocal()
    
    try:
        while True:
            print("\n" + "=" * 70)
            print("KEYWORD MANAGEMENT SYSTEM")
            print("=" * 70)
            print("1. Add custom keyword(s)")
            print("2. View all watchlists")
            print("3. View patterns in a watchlist")
            print("4. Search for keyword")
            print("5. Remove/deactivate keyword")
            print("6. Quick add (single keyword)")
            print("7. Exit")
            print("-" * 70)
            
            choice = input("\nSelect option (1-7): ").strip()
            
            if choice == '1':
                add_multiple_keywords(db)
            
            elif choice == '2':
                list_watchlists(db)
            
            elif choice == '3':
                list_watchlists(db)
                wl_id = input("\nEnter Watchlist ID: ").strip()
                if wl_id.isdigit():
                    view_patterns(db, int(wl_id))
                else:
                    print("❌ Invalid ID")
            
            elif choice == '4':
                search_term = input("\nEnter search term: ").strip()
                if search_term:
                    search_keyword(db, search_term)
            
            elif choice == '5':
                keyword = input("\nEnter keyword to remove: ").strip()
                if keyword:
                    remove_keyword(db, keyword)
            
            elif choice == '6':
                keyword = input("\nEnter keyword: ").strip()
                if keyword:
                    add_custom_keyword(db, keyword)
            
            elif choice == '7':
                print("\n👋 Goodbye!")
                break
            
            else:
                print("❌ Invalid choice")
    
    finally:
        db.close()


if __name__ == "__main__":
    print("\n🔧 Dark Web Monitoring - Keyword Management")
    print("Add custom keywords like 'nfsu.in' to your monitoring watchlists")
    print("=" * 70)
    
    main()
