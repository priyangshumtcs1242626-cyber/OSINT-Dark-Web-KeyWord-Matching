"""
Production Configuration Script for Dark Web Marketplace Monitoring
MTech Research Project Setup

This script configures real monitoring targets and keyword patterns for dark marketplace surveillance.
"""

import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.database import SessionLocal, engine
from backend.models import Base, MonitoringTarget, Watchlist, WatchlistPattern
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# Known Dark Web Marketplaces (as of research date)
# NOTE: These URLs are for research purposes only. Many may be defunct or seized.
MARKETPLACE_TARGETS = [
    {
        "name": "AlphaBay Successor (Research)",
        "url": "http://alphabaywb2gp2qcwis7ks3u4aa3avjlxbvpslqtysohcxlhd2qvfnoid.onion",
        "description": "Major marketplace - drugs, fraud, digital goods",
        "category": "marketplace",
        "priority": "high",
        "crawl_frequency_hours": 6
    },
    {
        "name": "Hydra Market (Russian)",
        "url": "http://hydraruzxpnew4af.onion",
        "description": "Largest Russian-language marketplace",
        "category": "marketplace",
        "priority": "high",
        "crawl_frequency_hours": 4
    },
    {
        "name": "White House Market",
        "url": "http://76p5k6gw25l5jpy5dqbku4kjbfkz4fskkdk2lqxdw4afslcg.onion",
        "description": "Monero-only marketplace",
        "category": "marketplace",
        "priority": "medium",
        "crawl_frequency_hours": 8
    },
    {
        "name": "Dark0de Reborn",
        "url": "http://dark0dewkdwrrzj.onion",
        "description": "Multi-vendor marketplace",
        "category": "marketplace",
        "priority": "medium",
        "crawl_frequency_hours": 12
    },
    {
        "name": "Tor66 (Search Engine)",
        "url": "http://tor66sewebgixwhcqfnp5inzp5x5uohhdy3kvtnyfxc2e5mxiuh34iid.onion",
        "description": "Dark web search engine for discovery",
        "category": "search_engine",
        "priority": "low",
        "crawl_frequency_hours": 24
    }
]

# Comprehensive Keyword Patterns for Research
WATCHLIST_PATTERNS = {
    "Narcotics & Controlled Substances": {
        "keywords": [
            # Stimulants
            "cocaine", "crack", "methamphetamine", "meth", "crystal meth", "amphetamine",
            "adderall", "ritalin", "speed",
            # Opioids
            "heroin", "fentanyl", "oxycodone", "hydrocodone", "morphine", "opium",
            "oxy", "percocet", "vicodin", "tramadol",
            # Hallucinogens
            "LSD", "acid", "DMT", "psilocybin", "mushrooms", "shrooms", "ayahuasca",
            # Depressants
            "xanax", "valium", "benzodiazepine", "alprazolam", "clonazepam",
            # MDMA & Party Drugs
            "MDMA", "ecstasy", "molly", "ketamine", "GHB",
            # Cannabis
            "cannabis", "marijuana", "weed", "hash", "hashish", "THC", "CBD oil",
            # General Terms
            "pharmaceutical", "prescription", "pill", "narcotic", "synthetic drug"
        ],
        "regex_patterns": [
            r"\b\d+\s*(?:mg|g|oz|lb)\s+(?:cocaine|heroin|meth|mdma)\b",  # Quantity mentions
            r"bitcoin.*(?:cocaine|heroin|meth)",  # Payment + drug
        ]
    },
    
    "Weapons & Explosives": {
        "keywords": [
            # Firearms
            "firearm", "gun", "pistol", "rifle", "shotgun", "handgun", "revolver",
            "AK-47", "AR-15", "Glock", "9mm", "45 caliber",
            # Ammunition
            "ammunition", "ammo", "rounds", "bullets", "cartridge",
            # Explosives
            "explosives", "C4", "dynamite", "TNT", "grenades", "IED",
            "gunpowder", "blasting cap", "detonator",
            # Components
            "silencer", "suppressor", "extended magazine", "bump stock"
        ],
        "regex_patterns": [
            r"\b(?:AK|AR)[-\s]?\d+\b",  # Weapon models
            r"\b\d+mm\s+(?:pistol|handgun)\b"
        ]
    },
    
    "Stolen Financial Data": {
        "keywords": [
            # Credit Cards
            "credit card dump", "CVV", "fullz", "carding", "card not present",
            "track 1", "track 2", "mag stripe", "EMV chip",
            # Banking
            "bank account", "routing number", "IBAN", "SWIFT", "wire transfer",
            "money laundering", "cash out",
            # Identity
            "SSN", "social security", "date of birth", "DOB", "mother maiden name",
            "driver license", "passport scan", "utility bill",
            # Cryptocurrency
            "bitcoin wallet", "private key", "seed phrase", "crypto exchange hack"
        ],
        "regex_patterns": [
            r"\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b",  # CC number pattern
            r"\b\d{3}[-\s]?\d{2}[-\s]?\d{4}\b",  # SSN pattern
            r"\b[13][a-km-zA-HJ-NP-Z1-9]{25,34}\b"  # Bitcoin address
        ]
    },
    
    "Hacking Tools & Services": {
        "keywords": [
            # Malware
            "ransomware", "trojan", "RAT", "remote access", "keylogger",
            "cryptolocker", "botnet", "malware",
            # Hacking Services
            "DDoS attack", "SQL injection", "phishing kit", "exploit",
            "zero-day", "vulnerability", "backdoor", "rootkit",
            # Data Breaches
            "database dump", "leaked database", "hacked account",
            "compromised server", "data breach",
            # Tools
            "metasploit", "kali linux", "burp suite", "wireshark"
        ],
        "regex_patterns": [
            r"CVE-\d{4}-\d+",  # CVE vulnerability IDs
            r"\b(?:exploit|0day|zero.day)\b.*\b(?:windows|linux|ios|android)\b"
        ]
    },
    
    "Counterfeit & Fraud": {
        "keywords": [
            # Documents
            "fake ID", "fake passport", "forged document", "diploma mill",
            "driver license template", "social security card",
            # Currency
            "counterfeit money", "fake bills", "prop money", "undetectable",
            # Luxury Goods
            "replica watch", "fake designer", "counterfeit handbag"
        ],
        "regex_patterns": []
    },
    
    "Child Exploitation (CRITICAL)": {
        # Redacted for safety - these would be configured in secure database only
        # Matches trigger immediate alerts to NCMEC and law enforcement
        "keywords": [],  # Configured securely, not in code
        "regex_patterns": [],
        "alert_priority": "CRITICAL",
        "auto_report": True
    },
    
    "Human Trafficking Indicators": {
        "keywords": [
            # Contextual patterns only - requires NLP
            "escort service", "massage", "delivery available",
            "young", "fresh", "new girl", "barely legal"
        ],
        "regex_patterns": [],
        "requires_nlp": True,
        "alert_priority": "HIGH"
    },
    
    "General Marketplace Terms": {
        "keywords": [
            "vendor", "escrow", "multisig", "PGP key", "stealth shipping",
            "tracked shipping", "reship", "domestic", "international",
            "bitcoin accepted", "monero only", "listings", "feedback",
            "dispute resolution", "moderator"
        ],
        "regex_patterns": []
    }
}


def create_monitoring_targets(db):
    """Create dark marketplace monitoring targets"""
    logger.info("Creating monitoring targets...")
    
    created_count = 0
    
    for target_data in MARKETPLACE_TARGETS:
        # Check if already exists
        existing = db.query(MonitoringTarget).filter(
            MonitoringTarget.url == target_data["url"]
        ).first()
        
        if existing:
            logger.info(f"Target already exists: {target_data['name']}")
            continue
        
        # Convert crawl_frequency from hours to seconds
        crawl_frequency_seconds = target_data["crawl_frequency_hours"] * 3600
        
        # Store category and priority in metadata
        metadata = {
            "category": target_data["category"],
            "priority": target_data["priority"]
        }
        
        target = MonitoringTarget(
            name=target_data["name"],
            url=target_data["url"],
            description=target_data["description"],
            target_type="marketplace",  # Set appropriate target type
            crawl_frequency=crawl_frequency_seconds,
            is_active=True,
            metadata_=metadata
        )
        
        db.add(target)
        created_count += 1
        logger.info(f"Created target: {target_data['name']}")
    
    db.commit()
    logger.info(f"Created {created_count} new monitoring targets")
    return created_count


def create_watchlists(db):
    """Create watchlists with keyword patterns"""
    logger.info("Creating watchlists and patterns...")
    
    # Get or create admin user for watchlists
    from backend.models import User
    admin_user = db.query(User).filter(User.username == "admin").first()
    if not admin_user:
        logger.error("Admin user not found. Run init_db.py first.")
        return 0, 0
    
    created_watchlists = 0
    created_patterns = 0
    
    for watchlist_name, pattern_data in WATCHLIST_PATTERNS.items():
        # Check if watchlist exists
        watchlist = db.query(Watchlist).filter(
            Watchlist.name == watchlist_name,
            Watchlist.user_id == admin_user.id
        ).first()
        
        if not watchlist:
            # Map alert_priority to numeric priority (1-5)
            alert_priority = pattern_data.get("alert_priority", "MEDIUM")
            priority_map = {"LOW": 1, "MEDIUM": 3, "HIGH": 4, "CRITICAL": 5}
            numeric_priority = priority_map.get(alert_priority, 3)
            
            watchlist = Watchlist(
                name=watchlist_name,
                description=f"Patterns for {watchlist_name}",
                user_id=admin_user.id,
                is_active=True,
                is_shared=True,  # Make it available to all users
                priority=numeric_priority
            )
            db.add(watchlist)
            db.flush()  # Get watchlist ID
            created_watchlists += 1
            logger.info(f"Created watchlist: {watchlist_name}")
        
        # Add keyword patterns
        for keyword in pattern_data.get("keywords", []):
            existing_pattern = db.query(WatchlistPattern).filter(
                WatchlistPattern.watchlist_id == watchlist.id,
                WatchlistPattern.pattern_value == keyword,
                WatchlistPattern.pattern_type == "keyword"
            ).first()
            
            if not existing_pattern:
                pattern = WatchlistPattern(
                    watchlist_id=watchlist.id,
                    pattern_value=keyword,
                    pattern_type="keyword",
                    case_sensitive=False,
                    is_active=True
                )
                db.add(pattern)
                created_patterns += 1
        
        # Add regex patterns
        for regex in pattern_data.get("regex_patterns", []):
            existing_pattern = db.query(WatchlistPattern).filter(
                WatchlistPattern.watchlist_id == watchlist.id,
                WatchlistPattern.pattern_value == regex,
                WatchlistPattern.pattern_type == "regex"
            ).first()
            
            if not existing_pattern:
                pattern = WatchlistPattern(
                    watchlist_id=watchlist.id,
                    pattern_value=regex,
                    pattern_type="regex",
                    case_sensitive=False,
                    is_active=True
                )
                db.add(pattern)
                created_patterns += 1
    
    db.commit()
    logger.info(f"Created {created_watchlists} watchlists and {created_patterns} patterns")
    return created_watchlists, created_patterns


def main():
    """Main configuration function"""
    logger.info("=" * 60)
    logger.info("Dark Web Marketplace Monitoring - Production Configuration")
    logger.info("=" * 60)
    
    print("\n⚠️  WARNING: This configures REAL dark web monitoring!")
    print("This is for legitimate research purposes only.")
    print("Ensure you have:")
    print("  - IRB/Ethics approval from your institution")
    print("  - Legal authorization for monitoring")
    print("  - Proper security clearances if required")
    print("  - Tor properly configured and running\n")
    
    response = input("Continue with production setup? (yes/no): ").strip().lower()
    
    if response != "yes":
        print("Setup cancelled.")
        return
    
    db = SessionLocal()
    
    try:
        # Create targets
        targets_count = create_monitoring_targets(db)
        
        # Create watchlists
        watchlists_count, patterns_count = create_watchlists(db)
        
        print("\n" + "=" * 60)
        print("✓ Configuration Complete!")
        print("=" * 60)
        print(f"  Monitoring Targets: {targets_count} created")
        print(f"  Watchlists: {watchlists_count} created")
        print(f"  Patterns: {patterns_count} created")
        print("\nNext Steps:")
        print("  1. Verify Tor is running: Test-NetConnection 127.0.0.1 -Port 9050")
        print("  2. Start workers: celery -A backend.crawler.tasks worker")
        print("  3. Start scheduler: celery -A backend.crawler.tasks beat")
        print("  4. Monitor dashboard: http://localhost:8001/dashboard")
        print("  5. Check Flower: http://localhost:5555")
        print("\n⚠️  Remember: Passive monitoring only. Never interact with marketplaces.")
        print("=" * 60)
        
    except Exception as e:
        logger.error(f"Configuration failed: {e}", exc_info=True)
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
