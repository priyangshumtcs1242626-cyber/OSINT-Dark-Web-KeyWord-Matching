"""
Comprehensive System Test - Verifies All Components
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import os
import time
import requests
from datetime import datetime
from backend.database import SessionLocal
from backend.models import MonitoringTarget, CrawlLog, Finding
from backend.storage.object_store import ObjectStorage
from backend.crawler.tasks import celery_app

def print_header(title):
    """Print formatted header"""
    print("\n" + "=" * 80)
    print(f"  {title}")
    print("=" * 80)

def check_redis():
    """Check Redis connection"""
    print_header("1. REDIS CONNECTION")
    
    try:
        from redis import Redis
        from backend.config import settings
        
        # Parse Redis URL
        redis_url = settings.CELERY_BROKER_URL.replace('redis://', '')
        host_port = redis_url.split('/')[0]
        db = redis_url.split('/')[-1] if '/' in redis_url else '0'
        
        host = host_port.split(':')[0] if ':' in host_port else 'localhost'
        port = int(host_port.split(':')[1]) if ':' in host_port else 6379
        
        redis_client = Redis(host=host, port=port, db=int(db), decode_responses=True)
        
        # Test connection
        pong = redis_client.ping()
        print(f"   ✅ Redis responding: {pong}")
        
        # Check for keys
        keys = redis_client.keys('*')
        print(f"   📊 Total keys: {len(keys)}")
        
        return True
    except Exception as e:
        print(f"   ❌ Redis error: {e}")
        return False

def check_database():
    """Check database connection and data"""
    print_header("2. DATABASE CONNECTION")
    
    db = SessionLocal()
    try:
        # Test connection
        target_count = db.query(MonitoringTarget).count()
        crawl_count = db.query(CrawlLog).count()
        finding_count = db.query(Finding).count()
        
        print(f"   ✅ Database connected")
        print(f"   📊 Monitoring Targets: {target_count}")
        print(f"   📊 Crawl Logs: {crawl_count}")
        print(f"   📊 Findings: {finding_count}")
        
        # Show active targets
        active_targets = db.query(MonitoringTarget).filter(
            MonitoringTarget.is_active == True
        ).all()
        
        if active_targets:
            print(f"\n   🎯 Active Targets:")
            for target in active_targets[:5]:
                print(f"      • ID {target.id}: {target.name} ({target.url})")
        
        return True, active_targets
    except Exception as e:
        print(f"   ❌ Database error: {e}")
        return False, []
    finally:
        db.close()

def check_minio():
    """Check MinIO/Object Storage"""
    print_header("3. OBJECT STORAGE (MinIO)")
    
    try:
        storage = ObjectStorage()
        
        print(f"   ✅ Storage initialized")
        print(f"   📦 Type: {storage.storage_type}")
        print(f"   🔗 Client ready: {storage.client is not None}")
        
        if storage.client:
            try:
                # List buckets
                buckets = storage.client.list_buckets()
                print(f"   📊 Buckets found: {len(buckets)}")
                for bucket in buckets:
                    print(f"      • {bucket.name}")
                
                # Check screenshot bucket
                screenshot_bucket = os.getenv('STORAGE_SCREENSHOT_BUCKET', 'darkweb-screenshots')
                objects = list(storage.client.list_objects(screenshot_bucket, recursive=True))
                print(f"\n   📸 Screenshots in '{screenshot_bucket}': {len(objects)}")
                
                if objects:
                    print(f"      Recent screenshots:")
                    for obj in sorted(objects, key=lambda x: x.last_modified, reverse=True)[:3]:
                        print(f"      • {obj.object_name} ({obj.size} bytes, {obj.last_modified})")
                
            except Exception as e:
                print(f"   ⚠️  MinIO list error: {e}")
        
        return True
    except Exception as e:
        print(f"   ❌ Storage error: {e}")
        return False

def check_celery_workers():
    """Check Celery workers"""
    print_header("4. CELERY WORKERS")
    
    try:
        inspect = celery_app.control.inspect()
        
        # Active workers
        stats = inspect.stats()
        if stats:
            print(f"   ✅ Workers online: {len(stats)}")
            for worker_name, worker_stats in stats.items():
                print(f"\n   Worker: {worker_name}")
                print(f"   Pool: {worker_stats.get('pool', {}).get('implementation', 'N/A')}")
                print(f"   Max concurrency: {worker_stats.get('pool', {}).get('max-concurrency', 'N/A')}")
        else:
            print(f"   ❌ No workers online!")
            return False
        
        # Active queues
        active_queues = inspect.active_queues()
        if active_queues:
            print(f"\n   📋 Active Queues:")
            for worker_name, queues in active_queues.items():
                for queue in queues:
                    print(f"      • {queue['name']} (worker: {worker_name.split('@')[0]})")
        
        # Registered tasks
        registered = inspect.registered()
        if registered:
            all_tasks = set()
            for worker_tasks in registered.values():
                all_tasks.update(worker_tasks)
            
            crawler_tasks = [t for t in all_tasks if 'crawler' in t or 'nlp' in t]
            print(f"\n   📋 Registered Tasks ({len(crawler_tasks)} relevant):")
            for task in sorted(crawler_tasks):
                print(f"      • {task}")
        
        return True
    except Exception as e:
        print(f"   ❌ Celery error: {e}")
        return False

def check_flower():
    """Check Flower monitoring"""
    print_header("5. FLOWER MONITORING UI")
    
    try:
        response = requests.get("http://localhost:5555/api/workers", timeout=5)
        
        if response.status_code == 200:
            workers = response.json()
            print(f"   ✅ Flower API responding")
            print(f"   👷 Workers visible: {len(workers)}")
            
            for worker_name, worker_info in workers.items():
                status = '🟢 Online' if worker_info.get('status') else '🔴 Offline'
                print(f"      • {worker_name}: {status}")
        else:
            print(f"   ⚠️  Flower API status: {response.status_code}")
        
        print(f"\n   🌐 Flower UI: http://localhost:5555")
        return True
    except requests.exceptions.ConnectionError:
        print(f"   ❌ Flower not accessible (is it running?)")
        return False
    except Exception as e:
        print(f"   ❌ Flower error: {e}")
        return False

def check_local_storage():
    """Check local filesystem storage"""
    print_header("6. LOCAL FILESYSTEM STORAGE")
    
    try:
        base_dir = Path(__file__).parent.parent
        screenshot_dir = base_dir / "screenshots"
        html_dir = base_dir / "html_archives"
        
        screenshot_count = 0
        html_count = 0
        
        if screenshot_dir.exists():
            screenshot_count = len(list(screenshot_dir.rglob("*.png")))
        
        if html_dir.exists():
            html_count = len(list(html_dir.rglob("*.html")))
        
        print(f"   📸 Screenshots: {screenshot_count} files")
        print(f"   📄 HTML archives: {html_count} files")
        
        if screenshot_count > 0:
            recent_screenshots = sorted(
                screenshot_dir.rglob("*.png"),
                key=lambda x: x.stat().st_mtime,
                reverse=True
            )[:3]
            
            print(f"\n   Recent screenshots:")
            for screenshot in recent_screenshots:
                size_kb = screenshot.stat().st_size / 1024
                mtime = datetime.fromtimestamp(screenshot.stat().st_mtime)
                print(f"      • {screenshot.name} ({size_kb:.1f} KB, {mtime.strftime('%Y-%m-%d %H:%M:%S')})")
        
        return True
    except Exception as e:
        print(f"   ❌ Storage check error: {e}")
        return False

def run_test_crawl(target_id):
    """Run a test crawl"""
    print_header("7. TEST CRAWL EXECUTION")
    
    db = SessionLocal()
    try:
        target = db.query(MonitoringTarget).filter(
            MonitoringTarget.id == target_id
        ).first()
        
        if not target:
            print(f"   ❌ Target {target_id} not found")
            return False
        
        print(f"   🎯 Target: {target.name}")
        print(f"   🔗 URL: {target.url}")
        
        # Get current counts
        initial_logs = db.query(CrawlLog).filter(
            CrawlLog.target_id == target_id
        ).count()
        
        initial_findings = db.query(Finding).filter(
            Finding.target_id == target_id
        ).count()
        
        print(f"\n   📊 Before test:")
        print(f"      Crawl logs: {initial_logs}")
        print(f"      Findings: {initial_findings}")
        
        # Trigger crawl
        from backend.crawler.tasks import crawl_target
        
        print(f"\n   🚀 Triggering crawl task...")
        result = crawl_target.delay(target_id)
        
        print(f"   ✅ Task queued: {result.id}")
        print(f"   ⏳ Waiting for completion (max 120s)...")
        
        # Wait for result
        start_time = time.time()
        while time.time() - start_time < 120:
            if result.ready():
                if result.successful():
                    print(f"\n   ✅ Task completed successfully!")
                    print(f"   📝 Result: {result.result}")
                    
                    # Check new data
                    db.expire_all()
                    final_logs = db.query(CrawlLog).filter(
                        CrawlLog.target_id == target_id
                    ).count()
                    
                    final_findings = db.query(Finding).filter(
                        Finding.target_id == target_id
                    ).count()
                    
                    print(f"\n   📊 After test:")
                    print(f"      Crawl logs: {final_logs} (+{final_logs - initial_logs})")
                    print(f"      Findings: {final_findings} (+{final_findings - initial_findings})")
                    
                    return True
                else:
                    print(f"\n   ❌ Task failed!")
                    print(f"   Error: {result.traceback}")
                    return False
            
            elapsed = int(time.time() - start_time)
            print(f"\r      Waiting... {elapsed}s", end='', flush=True)
            time.sleep(2)
        
        print(f"\n   ⏱️  Timeout - task still running")
        print(f"   💡 Check Flower UI for task status")
        return False
        
    except Exception as e:
        print(f"   ❌ Test error: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        db.close()

def main():
    """Run comprehensive tests"""
    print("\n")
    print("╔" + "=" * 78 + "╗")
    print("║" + " " * 20 + "COMPREHENSIVE SYSTEM TEST" + " " * 33 + "║")
    print("╚" + "=" * 78 + "╝")
    
    results = {}
    
    # Run all checks
    results['redis'] = check_redis()
    db_ok, active_targets = check_database()
    results['database'] = db_ok
    results['minio'] = check_minio()
    results['celery'] = check_celery_workers()
    results['flower'] = check_flower()
    results['storage'] = check_local_storage()
    
    # Summary
    print_header("COMPONENT STATUS SUMMARY")
    
    for component, status in results.items():
        icon = "✅" if status else "❌"
        print(f"   {icon} {component.upper()}: {'PASS' if status else 'FAIL'}")
    
    total = len(results)
    passed = sum(results.values())
    
    print(f"\n   📊 Overall: {passed}/{total} components operational")
    
    # Optionally run test crawl
    if all(results.values()) and active_targets:
        print_header("OPTIONAL: RUN TEST CRAWL?")
        print(f"\n   Available targets:")
        for target in active_targets[:5]:
            print(f"      • ID {target.id}: {target.name}")
        
        try:
            choice = input(f"\n   Enter target ID to test (or press Enter to skip): ").strip()
            if choice and choice.isdigit():
                results['test_crawl'] = run_test_crawl(int(choice))
        except KeyboardInterrupt:
            print(f"\n   ⏭️  Skipped test crawl")
    
    # Final verdict
    print_header("FINAL VERDICT")
    
    if passed == total:
        print(f"\n   🎉 ALL SYSTEMS OPERATIONAL!")
        print(f"   ✅ System is ready for production use")
    elif passed >= total * 0.7:
        print(f"\n   ⚠️  PARTIAL FUNCTIONALITY")
        print(f"   💡 Some components need attention")
    else:
        print(f"\n   ❌ CRITICAL ISSUES DETECTED")
        print(f"   🔧 System requires troubleshooting")
    
    print("\n")

if __name__ == "__main__":
    main()
