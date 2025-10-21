"""
Add Dark Forums and Discussion Sites to Monitoring
Expands coverage beyond marketplaces to forums, Q&A sites, and discussion boards
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.database import SessionLocal
from backend.models import MonitoringTarget, Watchlist, WatchlistPattern

# Forum-specific keywords
FORUM_KEYWORDS = {
    "Forum Discussions": [
        "vendor review", "marketplace down", "exit scam", "new market",
        "admin warning", "LE warning", "law enforcement", "compromised",
        "phishing link", "scam warning", "verified vendor", "trust level",
        "dispute resolution", "mod announcement", "sticky thread",
        "subforum", "thread locked", "user banned"
    ],
    "Exploit & Vulnerability Discussions": [
        "zero day", "0day", "new exploit", "vulnerability found", 
        "CVE-2024", "CVE-2023", "unpatched", "proof of concept",
        "working exploit", "full disclosure", "responsible disclosure",
        "bug bounty", "security flaw", "remote code execution",
        "privilege escalation", "SQL injection", "XSS vulnerability"
    ],
    "Data Breach Discussions": [
        "database dump", "leaked credentials", "data breach",
        "breach notification", "compromised database", "hacked data",
        "stolen database", "credential dump", "combo list",
        "email:pass", "full info", "dox", "personal information",
        "SSN dump", "credit report", "medical records"
    ],
    "Criminal Services Discussion": [
        "DDoS for hire", "hitman service", "document forgery",
        "money laundering", "bitcoin mixer", "tumbler service",
        "carding tutorial", "fraud guide", "social engineering",
        "phishing kit", "RAT installation", "botnet rental",
        "spam service", "account takeover", "SIM swap"
    ]
}

FORUM_TARGETS = [
    {
        "name": "Dread Forum",
        "url": "dreadytofatroptsdj6io7l3xptbet6onoyno2yv7jicoxknyazubrad.onion",
        "description": "Reddit-like dark web forum for marketplace discussions, vendor reviews, and security topics",
        "target_type": "forum",
        "crawl_frequency_hours": 12,
        "is_active": True
    },
    {
        "name": "Hidden Answers",
        "url": "answerszuvs3gg2l64e6hmnryudl5zgrmwm3vh65hzszdghblddvfiqd.onion",
        "description": "Q&A forum for hacking, security, anonymity, and dark web topics",
        "target_type": "forum",
        "crawl_frequency_hours": 24,
        "is_active": True
    },
    {
        "name": "Onion Forum (The Hub)",
        "url": "thehub7gqe43miyc.onion",
        "description": "General dark web discussions, vendor reviews, and marketplace updates",
        "target_type": "forum",
        "crawl_frequency_hours": 12,
        "is_active": True
    },
    {
        "name": "RaidForums",
        "url": "rfggzvt3qa7f437h.onion",
        "description": "Data breach discussions, database leaks, and credential dumps",
        "target_type": "forum",
        "crawl_frequency_hours": 24,
        "is_active": True
    },
    {
        "name": "Exploit.in",
        "url": "exploitf7z6jlwbgxb.onion",
        "description": "Hacking forum focused on exploits, vulnerabilities, and zero-days",
        "target_type": "forum",
        "crawl_frequency_hours": 12,
        "is_active": True
    },
    {
        "name": "Torum",
        "url": "torumxnqvssqk3s4w.onion",
        "description": "Cybercrime forum covering malware, fraud, carding, and exploits",
        "target_type": "forum",
        "crawl_frequency_hours": 24,
        "is_active": True
    },
    {
        "name": "EndChan Dark",
        "url": "enxx3byspwsdo446jujc52ucy2pf5urdbhqw3kbsfhlfjwmbpj5smdad.onion",
        "description": "Imageboard-style forum with discussions on hacking and privacy",
        "target_type": "forum",
        "crawl_frequency_hours": 48,
        "is_active": True
    },
    {
        "name": "8chan (8kun onion)",
        "url": "jthnx5wyvjvzsxtu.onion",
        "description": "Imageboard with various discussion topics including cybersecurity",
        "target_type": "forum",
        "crawl_frequency_hours": 48,
        "is_active": True
    }
]


def create_forum_targets(db):
    """Create monitoring targets for dark forums"""
    
    print("\n" + "=" * 80)
    print("ADDING DARK WEB FORUMS TO MONITORING")
    print("=" * 80)
    
    added = 0
    skipped = 0
    
    for forum_data in FORUM_TARGETS:
        # Check if already exists
        existing = db.query(MonitoringTarget).filter(
            MonitoringTarget.url == forum_data['url']
        ).first()
        
        if existing:
            print(f"\n⏭️  SKIPPED: {forum_data['name']}")
            print(f"   Already exists in database")
            skipped += 1
            continue
        
        # Create new target
        # Convert crawl_frequency from hours to seconds
        crawl_frequency_seconds = forum_data['crawl_frequency_hours'] * 3600
        
        target = MonitoringTarget(
            name=forum_data['name'],
            url=forum_data['url'],
            description=forum_data['description'],
            target_type=forum_data['target_type'],
            crawl_frequency=crawl_frequency_seconds,
            is_active=forum_data['is_active']
        )
        
        db.add(target)
        added += 1
        
        print(f"\n✅ ADDED: {forum_data['name']}")
        print(f"   URL: {forum_data['url']}")
        print(f"   Type: {forum_data['target_type']}")
        print(f"   Crawl Frequency: Every {forum_data['crawl_frequency_hours']} hours")
        print(f"   Description: {forum_data['description']}")
    
    db.commit()
    
    print("\n" + "=" * 80)
    print(f"✅ Added {added} new forum targets")
    print(f"⏭️  Skipped {skipped} existing targets")
    print("=" * 80)
    
    return added


def create_forum_watchlists(db):
    """Create watchlists for forum-specific keywords"""
    
    print("\n" + "=" * 80)
    print("CREATING FORUM-SPECIFIC WATCHLISTS")
    print("=" * 80)
    
    created_watchlists = 0
    created_patterns = 0
    
    # Get admin user for watchlists
    from backend.models import User
    admin_user = db.query(User).filter(User.username == "admin").first()
    if not admin_user:
        print("❌ Admin user not found. Run init_db.py first.")
        return 0, 0
    
    for watchlist_name, keywords in FORUM_KEYWORDS.items():
        # Check if watchlist exists
        watchlist = db.query(Watchlist).filter(
            Watchlist.name == watchlist_name,
            Watchlist.user_id == admin_user.id
        ).first()
        
        if not watchlist:
            watchlist = Watchlist(
                name=watchlist_name,
                description=f"Forum-specific keywords for {watchlist_name.lower()}",
                user_id=admin_user.id,
                is_active=True,
                is_shared=True,
                priority=3  # Medium priority
            )
            db.add(watchlist)
            db.flush()  # Get ID
            created_watchlists += 1
            print(f"\n✅ Created watchlist: {watchlist_name}")
        else:
            print(f"\n⏭️  Using existing watchlist: {watchlist_name}")
        
        # Add patterns
        for keyword in keywords:
            # Check if pattern already exists
            existing = db.query(WatchlistPattern).filter(
                WatchlistPattern.watchlist_id == watchlist.id,
                WatchlistPattern.pattern_value == keyword
            ).first()
            
            if existing:
                continue
            
            pattern = WatchlistPattern(
                watchlist_id=watchlist.id,
                pattern_value=keyword,
                pattern_type="keyword",
                case_sensitive=False,
                is_active=True
            )
            db.add(pattern)
            created_patterns += 1
        
        print(f"   Added {len(keywords)} keywords")
    
    db.commit()
    
    print("\n" + "=" * 80)
    print(f"✅ Created {created_watchlists} new watchlists")
    print(f"✅ Added {created_patterns} new keyword patterns")
    print("=" * 80)
    
    return created_watchlists, created_patterns


def show_summary(db):
    """Show summary of all monitoring targets"""
    
    print("\n" + "=" * 80)
    print("MONITORING TARGET SUMMARY")
    print("=" * 80)
    
    # Get all targets
    all_targets = db.query(MonitoringTarget).all()
    
    # Separate by type
    marketplaces = [t for t in all_targets if t.target_type == "marketplace"]
    forums = [t for t in all_targets if t.target_type == "forum"]
    others = [t for t in all_targets if t.target_type not in ["marketplace", "forum"]]
    
    print(f"\n📊 MARKETPLACES: {len(marketplaces)}")
    for m in marketplaces:
        status = "🟢 Active" if m.is_active else "🔴 Inactive"
        hours = m.crawl_frequency // 3600
        print(f"   {status} - {m.name} (every {hours}h)")
    
    print(f"\n💬 FORUMS: {len(forums)}")
    for f in forums:
        status = "🟢 Active" if f.is_active else "🔴 Inactive"
        hours = f.crawl_frequency // 3600
        print(f"   {status} - {f.name} (every {hours}h)")
    
    if others:
        print(f"\n🔍 OTHER TARGETS: {len(others)}")
        for s in others:
            status = "🟢 Active" if s.is_active else "🔴 Inactive"
            hours = s.crawl_frequency // 3600
            print(f"   {status} - {s.name} (every {hours}h)")
    
    total = len(all_targets)
    active = sum(1 for t in all_targets if t.is_active)
    
    print(f"\n📈 TOTAL TARGETS: {total}")
    print(f"   Active: {active}")
    print(f"   Inactive: {total - active}")
    
    # Watchlist summary
    watchlists = db.query(Watchlist).all()
    total_patterns = sum(len(w.patterns) for w in watchlists)
    
    print(f"\n🔑 KEYWORD WATCHLISTS: {len(watchlists)}")
    print(f"   Total Keywords: {total_patterns}")
    
    print("\n" + "=" * 80)


def main():
    print("""
╔══════════════════════════════════════════════════════════════════════════════╗
║                    ADD DARK FORUMS TO MONITORING SYSTEM                      ║
╚══════════════════════════════════════════════════════════════════════════════╝

This script will add dark web forums and discussion sites to your monitoring
targets, expanding coverage beyond marketplaces.

FORUMS TO BE ADDED:
  • Dread Forum (marketplace discussions)
  • Hidden Answers (Q&A for hacking/security)
  • Onion Forum/The Hub (vendor reviews)
  • RaidForums (data breaches)
  • Exploit.in (exploits & vulnerabilities)
  • Torum (cybercrime forum)
  • EndChan Dark (imageboard)
  • 8chan/8kun (discussions)

FORUM-SPECIFIC KEYWORDS:
  • Vendor reviews & marketplace updates
  • Exploit & vulnerability discussions
  • Data breach announcements
  • Criminal service advertisements

""")
    
    # Confirmation
    confirm = input("⚠️  Add these forums to monitoring? (yes/no): ").strip().lower()
    
    if confirm != 'yes':
        print("\n❌ Cancelled. No changes made.")
        return
    
    # Connect to database
    db = SessionLocal()
    
    try:
        # Add forum targets
        added_targets = create_forum_targets(db)
        
        # Add forum-specific watchlists
        added_watchlists, added_patterns = create_forum_watchlists(db)
        
        # Show summary
        show_summary(db)
        
        print("\n" + "=" * 80)
        print("✅ SETUP COMPLETE!")
        print("=" * 80)
        print("\nNEXT STEPS:")
        print("1. Ensure Celery workers are running:")
        print("   celery -A backend.crawler.tasks worker -Q crawler")
        print("\n2. Ensure Celery Beat scheduler is running:")
        print("   celery -A backend.crawler.tasks beat")
        print("\n3. Forums will be crawled automatically based on frequency")
        print("\n4. View dashboard: http://localhost:8001/dashboard")
        print("\n5. Monitor workers: http://localhost:5555")
        print("\n" + "=" * 80)
        
    except Exception as e:
        db.rollback()
        print(f"\n❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


if __name__ == "__main__":
    main()
