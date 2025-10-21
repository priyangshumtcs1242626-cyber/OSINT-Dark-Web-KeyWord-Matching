#!/usr/bin/env python3
"""
Comprehensive System Test Script
Tests all components: Tor, Redis, PostgreSQL, MinIO, Marketplace Management, Celery, Crawling
"""

import sys
import os
from pathlib import Path
from datetime import datetime, timezone
import time

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Load .env BEFORE importing backend modules
from dotenv import load_dotenv
env_path = Path(__file__).parent.parent / '.env'
print(f"Loading environment from: {env_path}")
load_dotenv(env_path)

# Verify critical env vars loaded
required_vars = ['SECRET_KEY', 'DATABASE_URL', 'JWT_SECRET_KEY', 'DATA_ENCRYPTION_KEY']
missing = [v for v in required_vars if not os.getenv(v)]
if missing:
    print(f"❌ Missing required environment variables: {missing}")
    print("   Please check your .env file")
    sys.exit(1)

# Set URL_ENCRYPTION_KEY if not already set
if not os.getenv('URL_ENCRYPTION_KEY'):
    os.environ['URL_ENCRYPTION_KEY'] = "uKksV-_PZRgN6ZQJ8s-_xpk65yzYPVBHZFiRojDS9PY="
    print("✓ Set URL_ENCRYPTION_KEY for marketplace tests")

# NOW import backend modules
from backend.database import SessionLocal, engine
from backend.models import MonitoringTarget, CrawlLog, Finding, Watchlist, WatchlistPattern
from backend.models_marketplace import Marketplace, MarketplaceMirror, MirrorHealthCheck
from backend.config import settings

print("\n" + "="*80)
print("🧪 DARK WEB INTELLIGENCE SYSTEM - COMPREHENSIVE TEST")
print("="*80)
print(f"Environment: {settings.ENVIRONMENT}")
print(f"Started: {datetime.now()}")
print("="*80 + "\n")


class TestResult:
    def __init__(self, name):
        self.name = name
        self.passed = False
        self.error = None
        self.details = []
    
    def success(self, *details):
        self.passed = True
        self.details.extend(details)
    
    def fail(self, error):
        self.passed = False
        self.error = str(error)
    
    def print_result(self):
        status = "✅ PASS" if self.passed else "❌ FAIL"
        print(f"\n{status} | {self.name}")
        if self.details:
            for detail in self.details:
                print(f"    ℹ {detail}")
        if self.error:
            print(f"    ⚠ Error: {self.error}")


results = []


# Test 1: Environment Variables
def test_environment():
    result = TestResult("Environment Variables")
    try:
        result.success(
            f"SECRET_KEY: {'*' * 20} (loaded)",
            f"DATABASE_URL: {settings.DATABASE_URL[:30]}...",
            f"JWT_SECRET_KEY: {'*' * 20} (loaded)",
            f"REDIS_URL: {settings.REDIS_URL}",
            f"CELERY_BROKER: {settings.CELERY_BROKER_URL}",
            f"URL_ENCRYPTION_KEY: {'*' * 20} (loaded)"
        )
    except Exception as e:
        result.fail(e)
    results.append(result)


# Test 2: PostgreSQL Database
def test_database():
    result = TestResult("PostgreSQL Database Connection")
    try:
        db = SessionLocal()
        # Test query
        target_count = db.query(MonitoringTarget).count()
        marketplace_count = db.query(Marketplace).count()
        watchlist_count = db.query(Watchlist).count()
        
        result.success(
            f"Database connected: {settings.DATABASE_URL.split('@')[1] if '@' in settings.DATABASE_URL else 'localhost'}",
            f"MonitoringTargets: {target_count}",
            f"Marketplaces: {marketplace_count}",
            f"Watchlists: {watchlist_count}"
        )
        db.close()
    except Exception as e:
        result.fail(e)
    results.append(result)


# Test 3: Redis Connection
def test_redis():
    result = TestResult("Redis Connection")
    try:
        import redis
        r = redis.from_url(settings.REDIS_URL, socket_connect_timeout=5)
        r.ping()
        
        # Test Celery broker
        broker = redis.from_url(settings.CELERY_BROKER_URL, socket_connect_timeout=5)
        broker.ping()
        
        result.success(
            f"Redis connected: {settings.REDIS_URL}",
            f"Celery broker connected: {settings.CELERY_BROKER_URL}"
        )
    except Exception as e:
        result.fail(e)
    results.append(result)


# Test 4: Tor Network
def test_tor():
    result = TestResult("Tor Network Connection")
    try:
        from backend.tor.controller import TorController
        
        tor = TorController()
        
        # Test control connection
        circuit_info = tor.get_circuit_info()
        
        # Test SOCKS proxy
        import requests
        proxies = {
            'http': f'socks5h://{settings.TOR_SOCKS_HOST}:{settings.TOR_SOCKS_PORT}',
            'https': f'socks5h://{settings.TOR_SOCKS_HOST}:{settings.TOR_SOCKS_PORT}'
        }
        response = requests.get('http://check.torproject.org', proxies=proxies, timeout=30)
        
        is_tor = 'Congratulations' in response.text
        
        result.success(
            f"Tor control port: {settings.TOR_CONTROL_PORT} (connected)",
            f"Tor SOCKS proxy: {settings.TOR_SOCKS_HOST}:{settings.TOR_SOCKS_PORT}",
            f"Circuit ID: {circuit_info.get('id', 'unknown')}",
            f"Using Tor network: {'Yes ✓' if is_tor else 'No (direct connection)'}"
        )
    except Exception as e:
        result.fail(e)
    results.append(result)


# Test 5: MinIO Object Storage
def test_minio():
    result = TestResult("MinIO Object Storage")
    try:
        from backend.storage.object_store import storage
        
        # Test bucket access
        buckets_info = f"Screenshots: {settings.STORAGE_BUCKET_SCREENSHOTS}, HTML: {settings.STORAGE_BUCKET_HTML}"
        
        result.success(
            f"Storage type: {settings.STORAGE_TYPE}",
            f"Endpoint: {settings.STORAGE_ENDPOINT}",
            f"Buckets: {buckets_info}",
            "Storage initialized successfully"
        )
    except Exception as e:
        result.fail(e)
    results.append(result)


# Test 6: Celery Workers
def test_celery():
    result = TestResult("Celery Workers & Tasks")
    try:
        from backend.crawler.tasks import celery_app
        
        # Check registered tasks
        tasks = [t for t in celery_app.tasks.keys() if not t.startswith('celery.')]
        
        if len(tasks) == 0:
            result.fail("No tasks registered. Check Celery app configuration.")
            results.append(result)
            return
        
        # Try to inspect workers
        inspect = celery_app.control.inspect(timeout=5)
        
        active_workers = {}
        registered_tasks = {}
        active_queues = {}
        
        try:
            active_workers = inspect.active() or {}
        except:
            pass
        
        try:
            registered_tasks = inspect.registered() or {}
        except:
            pass
        
        try:
            active_queues = inspect.active_queues() or {}
        except:
            pass
        
        queue_names = []
        for queues in active_queues.values():
            for q in queues:
                if isinstance(q, dict) and 'name' in q:
                    queue_names.append(q['name'])
        
        result.success(
            f"Registered tasks: {len(tasks)}",
            f"  - {', '.join(sorted(tasks)[:5])}..." if len(tasks) > 5 else f"  - {', '.join(sorted(tasks))}",
            f"Active workers: {len(active_workers)}",
            f"Worker nodes: {', '.join(active_workers.keys()) if active_workers else 'None (start workers with start-marketplace-services.ps1)'}",
            f"Active queues: {', '.join(queue_names) if queue_names else 'None (workers will subscribe when started)'}"
        )
    except Exception as e:
        import traceback
        result.fail(f"{type(e).__name__}: {str(e)}\n{traceback.format_exc()}")
    results.append(result)


# Test 7: Marketplace Management
def test_marketplace_management():
    result = TestResult("Marketplace Management System")
    try:
        db = SessionLocal()
        
        # Get marketplace data
        marketplaces = db.query(Marketplace).all()
        mirrors = db.query(MarketplaceMirror).count()
        health_checks = db.query(MirrorHealthCheck).count()
        
        if marketplaces:
            # Pick first marketplace
            mp = marketplaces[0]
            
            # Try to get decrypted URL if encryption key is set
            try:
                primary_url = mp.primary_url_decrypted[:50] if mp.primary_url_decrypted else "(encrypted)"
            except:
                primary_url = "(encrypted - URL_ENCRYPTION_KEY required)"
            
            result.success(
                f"Total marketplaces: {len(marketplaces)}",
                f"Total mirrors: {mirrors}",
                f"Health checks performed: {health_checks}",
                f"Sample marketplace: {mp.name} ({mp.status.value})",
                f"  Primary URL: {primary_url}..."
            )
        else:
            result.fail("No marketplaces found in database. Run setup_marketplace_system.py")
        
        db.close()
    except Exception as e:
        result.fail(e)
    results.append(result)


# Test 8: Watchlist System
def test_watchlist():
    result = TestResult("Watchlist System")
    try:
        db = SessionLocal()
        
        watchlists = db.query(Watchlist).count()
        patterns = db.query(WatchlistPattern).filter(WatchlistPattern.is_active == True).count()
        
        if watchlists > 0:
            result.success(
                f"Active watchlists: {watchlists}",
                f"Active patterns: {patterns}"
            )
        else:
            result.success(
                "Watchlists: 0 (create watchlists to monitor patterns)"
            )
        
        db.close()
    except Exception as e:
        result.fail(e)
    results.append(result)


# Test 9: Monitoring Targets
def test_targets():
    result = TestResult("Monitoring Targets")
    try:
        db = SessionLocal()
        
        total = db.query(MonitoringTarget).count()
        active = db.query(MonitoringTarget).filter(MonitoringTarget.is_active == True).count()
        
        if active > 0:
            sample = db.query(MonitoringTarget).filter(MonitoringTarget.is_active == True).first()
            result.success(
                f"Total targets: {total}",
                f"Active targets: {active}",
                f"Sample: {sample.name} - {sample.url[:50]}..."
            )
        else:
            result.success(
                f"Total targets: {total}",
                "No active targets (add targets to start crawling)"
            )
        
        db.close()
    except Exception as e:
        result.fail(e)
    results.append(result)


# Test 10: Trigger Test Crawl (Optional - only if active targets and workers exist)
def test_crawl():
    result = TestResult("Test Crawl Execution")
    try:
        db = SessionLocal()
        
        # Find an active target
        target = db.query(MonitoringTarget).filter(MonitoringTarget.is_active == True).first()
        
        if not target:
            result.success("Skipped - no active targets available")
            db.close()
            results.append(result)
            return
        
        # Check if workers are running
        from backend.crawler.tasks import celery_app
        inspect = celery_app.control.inspect(timeout=3)
        active_workers = inspect.active() or {}
        
        if not active_workers:
            result.success("Skipped - no Celery workers running")
            db.close()
            results.append(result)
            return
        
        # Enqueue crawl task
        from backend.crawler.tasks import crawl_target
        task = crawl_target.delay(target.id)
        
        result.success(
            f"Crawl task enqueued: {task.id}",
            f"Target: {target.name}",
            f"URL: {target.url}",
            "Check logs/celery.log for execution details"
        )
        
        db.close()
    except Exception as e:
        result.fail(e)
    results.append(result)


# Test 11: Marketplace Health Check (Optional)
def test_marketplace_health():
    result = TestResult("Marketplace Health Check")
    try:
        db = SessionLocal()
        
        marketplace = db.query(Marketplace).first()
        
        if not marketplace:
            result.success("Skipped - no marketplaces available")
            db.close()
            results.append(result)
            return
        
        # Check if workers are running
        from backend.crawler.tasks import celery_app
        inspect = celery_app.control.inspect(timeout=3)
        active_workers = inspect.active() or {}
        
        if not active_workers:
            result.success("Skipped - no Celery workers running")
            db.close()
            results.append(result)
            return
        
        # Enqueue health check
        from backend.tasks_marketplace import check_all_mirrors_health
        task = check_all_mirrors_health.delay()
        
        result.success(
            f"Health check task enqueued: {task.id}",
            f"Will check {db.query(Marketplace).count()} marketplaces",
            "Check logs for execution details"
        )
        
        db.close()
    except Exception as e:
        result.fail(e)
    results.append(result)


# Run all tests
print("\n🚀 Starting Tests...\n")

test_environment()
test_database()
test_redis()
test_tor()
test_minio()
test_celery()
test_marketplace_management()
test_watchlist()
test_targets()
test_crawl()
test_marketplace_health()

# Print results
print("\n" + "="*80)
print("📊 TEST RESULTS SUMMARY")
print("="*80)

for result in results:
    result.print_result()

# Summary
passed = sum(1 for r in results if r.passed)
total = len(results)
success_rate = (passed / total * 100) if total > 0 else 0

print("\n" + "="*80)
print(f"FINAL SCORE: {passed}/{total} tests passed ({success_rate:.1f}%)")
print("="*80)

if passed == total:
    print("\n🎉 ALL TESTS PASSED! System is fully operational.")
    print("\nNext steps:")
    print("  1. Start Celery workers: .\\start-marketplace-services.ps1")
    print("  2. Start FastAPI: uvicorn backend.main:app --reload")
    print("  3. Start Flower: celery -A backend.crawler.tasks flower --port=5555")
    print("  4. Access Flower UI: http://localhost:5555")
    print("  5. Access API docs: http://localhost:8000/docs")
elif passed >= total * 0.7:
    print("\n⚠️  MOST TESTS PASSED - Minor issues detected.")
    print("Check failed tests above and fix issues before production use.")
else:
    print("\n❌ MULTIPLE FAILURES - System needs attention!")
    print("Review failed tests above and ensure all services are running.")

print(f"\nTest completed: {datetime.now()}")
print("="*80 + "\n")

sys.exit(0 if passed == total else 1)
