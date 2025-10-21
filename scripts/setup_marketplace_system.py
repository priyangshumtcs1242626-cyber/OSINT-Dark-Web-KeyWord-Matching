"""
Database migration and seed script for marketplace mirror management
Adds new tables and populates initial marketplace data
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.database import engine, SessionLocal, Base
from backend.models_marketplace import (
    Marketplace, MarketplaceMirror, MirrorHealthCheck, URLChangeLog,
    MirrorDiscoverySource, MarketplaceStatus, MirrorStatus, VerificationSource
)
from datetime import datetime, timezone
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def create_tables():
    """
    Create all marketplace management tables
    """
    try:
        logger.info("Creating marketplace management tables...")
        Base.metadata.create_all(bind=engine)
        logger.info("✓ Tables created successfully")
        return True
    except Exception as e:
        logger.error(f"✗ Failed to create tables: {e}")
        return False


def seed_marketplaces():
    """
    Seed initial marketplace data
    14 major dark web marketplaces and forums
    """
    db = SessionLocal()
    
    marketplaces_data = [
        {
            "name": "Abacus Market",
            "primary_url": "http://abacusli5gzctda5lz3gvbpfonvtt23ewzhzyv3hldipjjlkhk2h3qd.onion",
            "category": "marketplace",
            "marketplace_type": "drugs, fraud, digital goods",
            "language": "english",
            "region": "international",
            "priority": 9,
            "crawl_frequency": 14400,  # 4 hours
            "tags": {"verified": True, "escrow": True, "active": True}
        },
        {
            "name": "STYX Market",
            "primary_url": "http://styxmarketqljc3jgxcqymqkobvgqfz3l5w3wk4y53xvebbj3bmbdapid.onion",
            "category": "marketplace",
            "marketplace_type": "fraud, stolen data, hacking",
            "language": "english",
            "region": "international",
            "priority": 8,
            "crawl_frequency": 21600,  # 6 hours
            "tags": {"verified": True, "crypto_only": True}
        },
        {
            "name": "Brian's Club",
            "primary_url": "http://briansclubcvv4wraumez2ajhbrjkidpvix42ggbzmgk4cda3zvh3pcid.onion",
            "category": "marketplace",
            "marketplace_type": "stolen credit cards, fraud",
            "language": "english",
            "region": "international",
            "priority": 8,
            "crawl_frequency": 21600,
            "tags": {"verified": True, "card_shop": True}
        },
        {
            "name": "Russian Market",
            "primary_url": "http://russianmarketet3w34gj7d3r4bkmqrsjd4kkrqwaxfsvxvjcdnqmszqyd.onion",
            "category": "marketplace",
            "marketplace_type": "fraud, stolen data, malware",
            "language": "russian",
            "region": "russian",
            "priority": 9,
            "crawl_frequency": 14400,
            "tags": {"verified": True, "active": True, "russian_only": True}
        },
        {
            "name": "Exodus Marketplace",
            "primary_url": "http://exodusrdrx2pcbdxz3k4nynp6zzrvzv5qzhwc4vnbwqd4kkmqrq5kid.onion",
            "category": "marketplace",
            "marketplace_type": "drugs, fraud, services",
            "language": "english",
            "region": "international",
            "priority": 7,
            "crawl_frequency": 21600,
            "tags": {"verified": True, "multisig": True}
        },
        {
            "name": "TorZon Market",
            "primary_url": "http://torzonhchznrlfgp4wh4iuhxqk2a62jrhfegkb3vxo7j3pufxfqsoid.onion",
            "category": "marketplace",
            "marketplace_type": "drugs, digital goods",
            "language": "english",
            "region": "international",
            "priority": 8,
            "crawl_frequency": 14400,
            "tags": {"verified": True, "escrow": True}
        },
        {
            "name": "WeTheNorth",
            "primary_url": "http://wethnorthx4clqr5txnr23gujmvgyhwsqmwwfpqsjcwxcg42yhwqo3yd.onion",
            "category": "marketplace",
            "marketplace_type": "drugs, fraud",
            "language": "english",
            "region": "canada",
            "priority": 7,
            "crawl_frequency": 21600,
            "tags": {"verified": True, "canada_focus": True}
        },
        {
            "name": "Dread",
            "primary_url": "http://dreadytofatroptsdj6io7l3xptbet6onoyno2yv7jicoxknyazubrad.onion",
            "category": "forum",
            "marketplace_type": "discussion, news, announcements",
            "language": "english",
            "region": "international",
            "priority": 10,  # Highest priority - source of mirror info
            "crawl_frequency": 7200,  # 2 hours
            "enable_mirror_discovery": True,
            "tags": {"verified": True, "trusted_source": True, "reddit_clone": True}
        },
        {
            "name": "CryptBB",
            "primary_url": "http://cryptbbu27m6s2kcp4zhonegbubvfjpvz5j4lbawwakljqb62u6k6lad.onion",
            "category": "forum",
            "marketplace_type": "carding, fraud discussion",
            "language": "english",
            "region": "international",
            "priority": 7,
            "crawl_frequency": 21600,
            "tags": {"verified": True, "carding_forum": True}
        },
        {
            "name": "LeakBase",
            "primary_url": "http://leakbaseedgdwn7i33j2a4wumgxpmupqxpuuvugj7q3ijnxyfid.onion",
            "category": "forum",
            "marketplace_type": "data breaches, leaked databases",
            "language": "english",
            "region": "international",
            "priority": 8,
            "crawl_frequency": 14400,
            "tags": {"verified": True, "data_breach_forum": True}
        },
        {
            "name": "FreeHacks",
            "primary_url": "http://freehackshvqw5ww3zqpbhb3yjb4zexgttzxf3m7cgkxq4f52fxbqd.onion",
            "category": "forum",
            "marketplace_type": "hacking, tutorials, tools",
            "language": "english",
            "region": "international",
            "priority": 6,
            "crawl_frequency": 43200,  # 12 hours
            "tags": {"verified": True, "hacking_tutorials": True}
        },
        {
            "name": "BHF (BlackHatForum)",
            "primary_url": "http://bhforu7s4gfj6xdj6vqq3xqnxnmskfbnl7m4rw7twmfpbgjx4c4cqd.onion",
            "category": "forum",
            "marketplace_type": "blackhat, hacking, fraud",
            "language": "english",
            "region": "international",
            "priority": 7,
            "crawl_frequency": 21600,
            "tags": {"verified": True, "blackhat": True}
        },
        {
            "name": "DarkForums",
            "primary_url": "http://darkforums7bcr5yjy26r2h3ij2s5ujsqhyy3u7l5qlhfagmkqrkvhid.onion",
            "category": "forum",
            "marketplace_type": "general dark web discussion",
            "language": "english",
            "region": "international",
            "priority": 6,
            "crawl_frequency": 43200,
            "tags": {"verified": True, "general_forum": True}
        },
        {
            "name": "RAMP",
            "primary_url": "http://rampxmm7cd535wzqebxhyvhnw5skuwxo3e2ksnzz56wpd6f6m2tqqd.onion",
            "category": "marketplace",
            "marketplace_type": "drugs, digital goods",
            "language": "russian",
            "region": "russian",
            "priority": 7,
            "crawl_frequency": 21600,
            "tags": {"verified": True, "russian_market": True},
            "notes": "Russian Anonymous Marketplace - Reborn version"
        }
    ]
    
    try:
        logger.info("Seeding marketplace data...")
        
        for mp_data in marketplaces_data:
            # Check if already exists
            existing = db.query(Marketplace).filter(Marketplace.name == mp_data["name"]).first()
            
            if existing:
                logger.info(f"  ⊙ {mp_data['name']} already exists, skipping")
                continue
            
            marketplace = Marketplace(
                name=mp_data["name"],
                primary_url=mp_data["primary_url"],
                category=mp_data["category"],
                marketplace_type=mp_data["marketplace_type"],
                language=mp_data["language"],
                region=mp_data["region"],
                priority=mp_data["priority"],
                crawl_frequency=mp_data["crawl_frequency"],
                status=MarketplaceStatus.ACTIVE,
                is_monitored=True,
                enable_mirror_discovery=mp_data.get("enable_mirror_discovery", True),
                auto_switchover=True,
                tags=mp_data.get("tags", {}),
                notes=mp_data.get("notes", ""),
                created_at=datetime.now(timezone.utc)
            )
            
            db.add(marketplace)
            logger.info(f"  ✓ Added {mp_data['name']}")
        
        db.commit()
        logger.info("✓ Marketplace data seeded successfully")
        return True
        
    except Exception as e:
        logger.error(f"✗ Failed to seed marketplaces: {e}")
        db.rollback()
        return False
    finally:
        db.close()


def seed_discovery_sources():
    """
    Seed trusted sources for mirror discovery
    """
    db = SessionLocal()
    
    sources_data = [
        {
            "name": "Dread Official Announcements",
            "source_type": VerificationSource.DREAD_FORUM,
            "url": "http://dreadytofatroptsdj6io7l3xptbet6onoyno2yv7jicoxknyazubrad.onion/d/DarknetMarkets",
            "is_active": True,
            "check_frequency": 3600,
            "priority": 10,
            "verification_required": False,
            "notes": "Primary source for marketplace mirrors and status updates"
        },
        {
            "name": "Dread DNM Superlist",
            "source_type": VerificationSource.DREAD_FORUM,
            "url": "http://dreadytofatroptsdj6io7l3xptbet6onoyno2yv7jicoxknyazubrad.onion/d/DNMSuperlist",
            "is_active": True,
            "check_frequency": 7200,
            "priority": 9,
            "verification_required": False,
            "notes": "Comprehensive list of active markets with verified mirrors"
        }
    ]
    
    try:
        logger.info("Seeding discovery sources...")
        
        for source_data in sources_data:
            existing = db.query(MirrorDiscoverySource).filter(
                MirrorDiscoverySource.name == source_data["name"]
            ).first()
            
            if existing:
                logger.info(f"  ⊙ {source_data['name']} already exists, skipping")
                continue
            
            source = MirrorDiscoverySource(
                name=source_data["name"],
                source_type=source_data["source_type"],
                url=source_data["url"],
                is_active=source_data["is_active"],
                check_frequency=source_data["check_frequency"],
                priority=source_data["priority"],
                verification_required=source_data["verification_required"],
                notes=source_data["notes"],
                created_at=datetime.now(timezone.utc)
            )
            
            db.add(source)
            logger.info(f"  ✓ Added {source_data['name']}")
        
        db.commit()
        logger.info("✓ Discovery sources seeded successfully")
        return True
        
    except Exception as e:
        logger.error(f"✗ Failed to seed discovery sources: {e}")
        db.rollback()
        return False
    finally:
        db.close()


def main():
    """
    Main migration and seed function
    """
    logger.info("=" * 60)
    logger.info("Marketplace Mirror Management - Database Setup")
    logger.info("=" * 60)
    
    # Create tables
    if not create_tables():
        logger.error("Failed to create tables. Aborting.")
        return False
    
    # Seed data
    if not seed_marketplaces():
        logger.error("Failed to seed marketplaces. Continuing anyway.")
    
    if not seed_discovery_sources():
        logger.error("Failed to seed discovery sources. Continuing anyway.")
    
    logger.info("=" * 60)
    logger.info("✓ Database setup complete!")
    logger.info("=" * 60)
    
    # Print summary
    db = SessionLocal()
    try:
        marketplace_count = db.query(Marketplace).count()
        mirror_count = db.query(MarketplaceMirror).count()
        
        logger.info(f"\nCurrent database state:")
        logger.info(f"  • Marketplaces: {marketplace_count}")
        logger.info(f"  • Mirrors: {mirror_count}")
        logger.info(f"\nNext steps:")
        logger.info(f"  1. Configure encryption key: Set URL_ENCRYPTION_KEY environment variable")
        logger.info(f"  2. Add Celery Beat tasks to backend/crawler/tasks.py")
        logger.info(f"  3. Register API routes in backend/main.py")
        logger.info(f"  4. Start health check tasks: celery -A backend.crawler.tasks beat")
        logger.info(f"  5. Access API documentation: http://localhost:8000/docs")
        
    finally:
        db.close()
    
    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
