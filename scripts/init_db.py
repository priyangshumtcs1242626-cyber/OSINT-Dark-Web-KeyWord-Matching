"""
Database initialization script
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.database import engine, Base
from backend.models import (
    User, MonitoringTarget, Watchlist, WatchlistPattern,
    Finding, ThreatClassification, Alert, Notification,
    CrawlLog, AuditLog
)
from backend.config import settings
from backend.utils.logger import setup_logger
from sqlalchemy import text

logger = setup_logger(__name__)


def init_database():
    """Initialize database tables"""
    try:
        logger.info("Creating database tables...")
        
        # Create all tables
        Base.metadata.create_all(bind=engine)
        
        logger.info("Database tables created successfully")
        
        # Create initial admin user
        from backend.routers.auth import get_password_hash
        from backend.database import SessionLocal
        
        db = SessionLocal()
        
        try:
            admin = db.query(User).filter(User.username == "admin").first()
            
            if not admin:
                # bcrypt has a 72-byte input limit; ensure the password is truncated
                # before hashing to avoid runtime errors on some bcrypt bindings.
                raw_admin_password = "Admin@123456"
                safe_password = raw_admin_password[:72]

                admin = User(
                    username="admin",
                    email="admin@darkweb-intel.local",
                    hashed_password=get_password_hash(safe_password),
                    full_name="System Administrator",
                    role="admin",
                    is_active=True
                )
                
                db.add(admin)
                db.commit()
                
                logger.info(f"Created initial admin user (username: admin, password: {raw_admin_password})")
            else:
                logger.info("Admin user already exists")
                
        except Exception as e:
            logger.error(f"Error creating admin user: {e}")
            db.rollback()
        finally:
            db.close()
        
        # Enable PostgreSQL extensions if available
        try:
            with engine.connect() as conn:
                conn.execute(text("CREATE EXTENSION IF NOT EXISTS pg_trgm"))
                conn.commit()
                logger.info("Enabled PostgreSQL pg_trgm extension for text search")
        except Exception as e:
            logger.warning(f"Could not enable pg_trgm extension: {e}")
        
        # List all created tables
        print("\n" + "=" * 80)
        print("DATABASE TABLES CREATED")
        print("=" * 80)
        
        try:
            with engine.connect() as conn:
                result = conn.execute(text("""
                    SELECT table_name 
                    FROM information_schema.tables 
                    WHERE table_schema = 'public' 
                    ORDER BY table_name
                """))
                
                tables = [row[0] for row in result]
                
                if tables:
                    print(f"\n✅ Successfully created {len(tables)} tables:\n")
                    for i, table in enumerate(tables, 1):
                        print(f"   {i:2d}. {table}")
                    
                    # Show table details
                    print("\n" + "-" * 80)
                    print("TABLE PURPOSES:")
                    print("-" * 80)
                    
                    table_descriptions = {
                        'users': 'System users and authentication',
                        'monitoring_targets': 'Dark web sites being monitored',
                        'watchlists': 'Keyword categories (e.g., Narcotics, Weapons)',
                        'watchlist_patterns': 'Individual keywords/patterns',
                        'findings': 'Detected keyword matches from crawls',
                        'threat_classifications': 'NLP-based threat categorization',
                        'alerts': 'High-priority notifications',
                        'notifications': 'User notification queue',
                        'crawl_logs': 'Crawl execution history',
                        'audit_logs': 'System activity audit trail'
                    }
                    
                    for table in tables:
                        desc = table_descriptions.get(table, 'Custom table')
                        print(f"   • {table:25s} - {desc}")
                    
                    print("\n" + "=" * 80)
                else:
                    print("\n⚠️  No tables found (this shouldn't happen)")
                    
        except Exception as e:
            logger.warning(f"Could not list tables: {e}")
        
        return True
        
    except Exception as e:
        logger.error(f"Database initialization failed: {e}", exc_info=True)
        return False


if __name__ == "__main__":
    success = init_database()
    sys.exit(0 if success else 1)
