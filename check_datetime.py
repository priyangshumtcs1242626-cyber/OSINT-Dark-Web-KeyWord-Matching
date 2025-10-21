from backend.database import SessionLocal
from backend.models import CrawlLog
from datetime import datetime

db = SessionLocal()
try:
    log = db.query(CrawlLog).first()
    if log:
        print(f"Log ID: {log.id}")
        print(f"Started at: {log.started_at}")
        print(f"Type: {type(log.started_at)}")
        print(f"Has timezone: {log.started_at.tzinfo if log.started_at else 'None'}")
        
        if log.completed_at:
            print(f"\nCompleted at: {log.completed_at}")
            print(f"Type: {type(log.completed_at)}")
            print(f"Has timezone: {log.completed_at.tzinfo if log.completed_at else 'None'}")
    else:
        print("No crawl logs in database yet")
finally:
    db.close()
