"""
Comprehensive system diagnostics
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

def check_redis():
    """Check Redis connection"""
    print("\n" + "=" * 80)
    print("1. REDIS CONNECTION")
    print("=" * 80)
    
    try:
        from backend.utils.redis_client import redis_client
        
        # Test connection
        redis_client.ping()
        print("✅ Redis is connected and responding")
        
        # Check databases
        for db_num in [0, 1, 2]:
            try:
                import redis
                r = redis.Redis(host='localhost', port=6379, db=db_num)
                r.ping()
                keys = r.keys('*')
                print(f"   DB {db_num}: {len(keys)} keys")
            except Exception as e:
                print(f"   DB {db_num}: ❌ {e}")
        
        return True
        
    except Exception as e:
        print(f"❌ Redis connection failed: {e}")
        return False


def check_celery_broker():
    """Check Celery broker connection"""
    print("\n" + "=" * 80)
    print("2. CELERY BROKER")
    print("=" * 80)
    
    try:
        from backend.crawler.tasks import celery_app
        
        # Get connection
        with celery_app.connection() as conn:
            conn.connect()
            print("✅ Celery broker connected")
            print(f"   Broker: {celery_app.conf.broker_url}")
            print(f"   Backend: {celery_app.conf.result_backend}")
        
        return True
        
    except Exception as e:
        print(f"❌ Broker connection failed: {e}")
        return False


def check_workers():
    """Check active workers"""
    print("\n" + "=" * 80)
    print("3. CELERY WORKERS")
    print("=" * 80)
    
    try:
        from backend.crawler.tasks import celery_app
        
        inspect = celery_app.control.inspect()
        
        # Stats
        stats = inspect.stats()
        if stats:
            print(f"✅ {len(stats)} worker(s) active")
            for worker, stat in stats.items():
                print(f"\n   Worker: {worker}")
                print(f"   Pool: {stat.get('pool', {}).get('implementation', 'N/A')}")
                print(f"   Max concurrency: {stat.get('pool', {}).get('max-concurrency', 'N/A')}")
        else:
            print("❌ No workers found!")
            print("   Start worker: celery -A backend.crawler.tasks worker --loglevel=info")
            return False
        
        # Active tasks
        active = inspect.active()
        if active:
            for worker, tasks in active.items():
                print(f"\n   Active tasks on {worker}: {len(tasks)}")
        else:
            print("\n   No active tasks")
        
        # Registered tasks
        registered = inspect.registered()
        if registered:
            worker_name = list(registered.keys())[0]
            tasks = [t for t in registered[worker_name] if 'crawler' in t or 'health' in t]
            print(f"\n   Registered crawler tasks: {len(tasks)}")
            for task in tasks:
                print(f"      • {task}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error checking workers: {e}")
        import traceback
        traceback.print_exc()
        return False


def check_tor():
    """Check Tor connection"""
    print("\n" + "=" * 80)
    print("4. TOR CONNECTION")
    print("=" * 80)
    
    try:
        from backend.tor.controller import TorController
        
        tor = TorController()
        success = tor.connect()
        
        if success:
            print("✅ Tor controller connected")
            print(f"   Control Port: 9051")
            print(f"   SOCKS Port: 9050")
            
            # Test circuit
            if tor.renew_circuit():
                print("✅ Tor circuit is active")
            
            return True
        else:
            print("❌ Tor connection failed")
            return False
            
    except Exception as e:
        print(f"❌ Tor error: {e}")
        import traceback
        traceback.print_exc()
        return False


def check_database():
    """Check database connection"""
    print("\n" + "=" * 80)
    print("5. DATABASE")
    print("=" * 80)
    
    try:
        from backend.database import SessionLocal, engine
        from backend.models import MonitoringTarget, Watchlist, WatchlistPattern
        
        db = SessionLocal()
        
        try:
            # Test query
            targets = db.query(MonitoringTarget).count()
            watchlists = db.query(Watchlist).count()
            patterns = db.query(WatchlistPattern).count()
            
            print("✅ Database connected")
            print(f"   Targets: {targets}")
            print(f"   Watchlists: {watchlists}")
            print(f"   Patterns: {patterns}")
            
            return True
            
        finally:
            db.close()
            
    except Exception as e:
        print(f"❌ Database error: {e}")
        return False


def check_api():
    """Check if API is running"""
    print("\n" + "=" * 80)
    print("6. BACKEND API")
    print("=" * 80)
    
    try:
        import requests
        
        response = requests.get("http://localhost:8001/health", timeout=5)
        
        if response.status_code == 200:
            print("✅ Backend API is running")
            print(f"   URL: http://localhost:8001")
            data = response.json()
            print(f"   Status: {data.get('status', 'N/A')}")
            return True
        else:
            print(f"❌ API responded with status: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ API not accessible: {e}")
        print("   Start API: uvicorn backend.main:app --host 0.0.0.0 --port 8001")
        return False


def main():
    print("""
╔══════════════════════════════════════════════════════════════════════════════╗
║                       SYSTEM DIAGNOSTICS                                     ║
╚══════════════════════════════════════════════════════════════════════════════╝

Checking all system components...
""")
    
    results = {
        "Redis": check_redis(),
        "Celery Broker": check_celery_broker(),
        "Workers": check_workers(),
        "Tor": check_tor(),
        "Database": check_database(),
        "API": check_api()
    }
    
    # Summary
    print("\n" + "=" * 80)
    print("SUMMARY")
    print("=" * 80 + "\n")
    
    for component, status in results.items():
        icon = "✅" if status else "❌"
        print(f"   {icon} {component}")
    
    all_ok = all(results.values())
    
    if all_ok:
        print("\n🎉 ALL SYSTEMS OPERATIONAL!\n")
    else:
        print("\n⚠️  SOME COMPONENTS NEED ATTENTION\n")
        
        failed = [k for k, v in results.items() if not v]
        print("   Failed components:")
        for component in failed:
            print(f"   • {component}")
        
        print("\n   Please check the detailed output above for specific errors.")
    
    print("=" * 80 + "\n")


if __name__ == "__main__":
    main()
