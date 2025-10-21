"""
Trigger a crawl and monitor it in real-time
This will show you the task ID so you can match it in the worker terminal
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.crawler.tasks import crawl_target
import time

print("\n" + "="*80)
print("TRIGGERING CRAWL - WATCH YOUR WORKER TERMINALS!")
print("="*80)

target_id = 5  # Tor66
print(f"\nTarget: Tor66 (Search Engine)")
print(f"Target ID: {target_id}")

print(f"\n{'='*80}")
print("TRIGGERING IN 3 SECONDS...")
print(f"{'='*80}")
print("\n👀 GET READY TO LOOK AT YOUR CRAWLER WORKER TERMINAL (RIGHT SIDE)")
print("   Look for these lines:")
print("   - Task crawler.crawl_target[XXXXX...] received")
print("   - Starting crawl of target: Tor66...")
print("   - Tor controller connected")
print("   - Navigating to...")
print("   - Screenshot captured")
print("   - Task succeeded")

for i in range(3, 0, -1):
    print(f"\n{i}...")
    time.sleep(1)

print("\n🚀 TRIGGERING NOW!")
result = crawl_target.delay(target_id)

print(f"\n{'='*80}")
print(f"✅ TASK QUEUED!")
print(f"{'='*80}")
print(f"\nTask ID: {result.id}")
print(f"\n👀 NOW LOOK AT YOUR CRAWLER WORKER TERMINAL!")
print(f"   Search for this ID in the logs: {result.id[:16]}...")
print(f"\n{'='*80}")

# Monitor for 30 seconds
print(f"\nMonitoring task status for 30 seconds...")
print(f"(Task typically completes in 30-60 seconds for Tor sites)\n")

for i in range(30):
    time.sleep(1)
    status = result.status
    print(f"  [{i+1}s] Status: {status}")
    
    if result.ready():
        print(f"\n{'='*80}")
        print(f"✅ TASK COMPLETED!")
        print(f"{'='*80}")
        if result.successful():
            print(f"\nResult: {result.result}")
        else:
            print(f"\nError: {result.traceback}")
        break

if not result.ready():
    print(f"\n⏱️  Task still running after 30s")
    print(f"   (This is normal for .onion sites)")
    print(f"   Check your crawler worker terminal for progress")

print(f"\n{'='*80}")
