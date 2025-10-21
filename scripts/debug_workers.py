"""Debug why tasks aren't being processed"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.crawler.tasks import celery_app
import requests

print("=" * 80)
print("CELERY WORKER DEBUG")
print("=" * 80)

# Check inspect
inspect = celery_app.control.inspect()

print("\n1. WORKER STATS:")
stats = inspect.stats()
if stats:
    for worker, info in stats.items():
        print(f"\n   Worker: {worker}")
        print(f"   Pool: {info.get('pool', {})}")
        print(f"   Total tasks: {info.get('total', {})}")
else:
    print("   ❌ No stats available")

print("\n2. ACTIVE QUEUES:")
queues = inspect.active_queues()
if queues:
    for worker, worker_queues in queues.items():
        print(f"\n   Worker: {worker}")
        for q in worker_queues:
            print(f"      • {q['name']} (routing_key: {q['routing_key']})")
else:
    print("   ❌ No queues")

print("\n3. REGISTERED TASKS:")
registered = inspect.registered()
if registered:
    for worker, tasks in registered.items():
        print(f"\n   Worker: {worker}")
        crawler_tasks = [t for t in tasks if 'crawler' in t or 'nlp' in t]
        for task in sorted(crawler_tasks):
            print(f"      • {task}")
else:
    print("   ❌ No tasks")

print("\n4. ACTIVE TASKS:")
active = inspect.active()
if active:
    for worker, tasks in active.items():
        print(f"\n   Worker: {worker}")
        if tasks:
            for task in tasks:
                print(f"      • {task['name']} (ID: {task['id'][:8]}...)")
        else:
            print("      (no active tasks)")
else:
    print("   ❌ No active tasks")

print("\n5. RESERVED TASKS (Queued):")
reserved = inspect.reserved()
if reserved:
    for worker, tasks in reserved.items():
        print(f"\n   Worker: {worker}")
        if tasks:
            for task in tasks:
                print(f"      • {task['name']} (ID: {task['id'][:8]}...)")
        else:
            print("      (no reserved tasks)")
else:
    print("   ❌ No reserved tasks")

print("\n6. FLOWER API CHECK:")
try:
    response = requests.get("http://localhost:5555/api/tasks", timeout=3)
    if response.status_code == 200:
        tasks = response.json()
        print(f"   ✅ Flower API accessible")
        print(f"   Total tasks tracked: {len(tasks)}")
        
        # Show recent tasks
        recent = sorted(tasks.items(), key=lambda x: x[1].get('timestamp', 0), reverse=True)[:5]
        if recent:
            print(f"\n   Recent tasks:")
            for task_id, task_info in recent:
                print(f"      • {task_info.get('name', 'unknown')} - {task_info.get('state', 'unknown')}")
    else:
        print(f"   ⚠️  Flower API returned {response.status_code}")
        print(f"   (This is OK - might need authentication)")
except Exception as e:
    print(f"   ⚠️  Flower API error: {e}")

print("\n" + "=" * 80)
print("QUEUE STATUS")
print("=" * 80)

# Check Redis queue
try:
    from redis import Redis
    from backend.config import settings
    
    redis_url = settings.CELERY_BROKER_URL.replace('redis://', '')
    host_port = redis_url.split('/')[0]
    db = redis_url.split('/')[-1] if '/' in redis_url else '0'
    
    host = host_port.split(':')[0] if ':' in host_port else 'localhost'
    port = int(host_port.split(':')[1]) if ':' in host_port else 6379
    
    redis_client = Redis(host=host, port=port, db=int(db), decode_responses=True)
    
    # Check queue length
    queue_length = redis_client.llen('crawler')
    print(f"\n📊 Redis queue 'crawler': {queue_length} tasks")
    
    if queue_length > 0:
        print(f"\n   ⚠️  Tasks are queued but not being processed!")
        print(f"   Possible issues:")
        print(f"   1. Worker not consuming from 'crawler' queue")
        print(f"   2. Worker crashed or stuck")
        print(f"   3. Routing issue")
        
    # Check all celery keys
    celery_keys = redis_client.keys('celery*')
    print(f"\n📊 Total Celery keys in Redis: {len(celery_keys)}")
    
except Exception as e:
    print(f"\n❌ Redis check error: {e}")

print("\n" + "=" * 80)
