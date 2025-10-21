"""
Simple health check to verify Celery is working
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.crawler.tasks import health_check, crawl_target

def test_health_check():
    """Test the health check task"""
    print("\n" + "=" * 80)
    print("TESTING HEALTH CHECK TASK")
    print("=" * 80)
    
    print("\n⏳ Sending health check task...")
    result = health_check.delay()
    
    print(f"   Task ID: {result.id}")
    print(f"   Initial Status: {result.status}")
    
    # Wait for result
    print("\n   Waiting for result (timeout: 10s)...")
    try:
        response = result.get(timeout=10)
        print(f"\n✅ SUCCESS!")
        print(f"   Response: {response}")
        return True
    except Exception as e:
        print(f"\n❌ FAILED: {e}")
        return False


def test_crawl_task(target_id=1):
    """Test the crawl task"""
    print("\n" + "=" * 80)
    print(f"TESTING CRAWL TASK (Target ID: {target_id})")
    print("=" * 80)
    
    print("\n⏳ Sending crawl task...")
    result = crawl_target.delay(target_id)
    
    print(f"   Task ID: {result.id}")
    print(f"   Initial Status: {result.status}")
    
    print("\n   Task sent! Monitor progress:")
    print(f"   • Flower: http://localhost:5555/task/{result.id}")
    print(f"   • Status check: python scripts/check_system.py {result.id}")
    
    return result.id


def main():
    print("""
╔══════════════════════════════════════════════════════════════════════════════╗
║                       QUICK CELERY TEST                                      ║
╚══════════════════════════════════════════════════════════════════════════════╝

This will verify that Celery workers are processing tasks correctly.
""")
    
    # First test health check (fast)
    health_ok = test_health_check()
    
    if health_ok:
        print("\n✅ Celery is working correctly!")
        
        # Ask about crawl test
        print("\n" + "=" * 80)
        test_crawl = input("Do you want to test a real crawl? (yes/no): ").strip().lower()
        
        if test_crawl == 'yes':
            target_id = input("Enter target ID (1-13, default=1): ").strip() or "1"
            try:
                target_id = int(target_id)
                task_id = test_crawl_task(target_id)
                
                print("\n" + "=" * 80)
                print("⏳ Crawl task is running in background")
                print("   This may take several minutes for Tor sites")
                print("=" * 80 + "\n")
                
            except ValueError:
                print("❌ Invalid target ID")
    else:
        print("\n❌ Celery workers are not responding!")
        print("   Please check:")
        print("   1. Is the worker running? (celery -A backend.crawler.tasks worker)")
        print("   2. Is Redis running? (redis-server)")
        print("   3. Check worker terminal for errors")


if __name__ == "__main__":
    main()
