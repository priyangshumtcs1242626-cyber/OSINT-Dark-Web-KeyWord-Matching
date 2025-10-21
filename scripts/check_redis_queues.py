"""Check Redis queue status"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from redis import Redis

try:
    r = Redis(host='localhost', port=6379, db=1, decode_responses=True)
    
    print("\n" + "="*60)
    print("REDIS QUEUE STATUS")
    print("="*60)
    
    crawler_queue = r.llen('crawler')
    nlp_queue = r.llen('nlp_queue')
    
    print(f"\nQueue lengths:")
    print(f"  crawler queue: {crawler_queue}")
    print(f"  nlp_queue: {nlp_queue}")
    
    # Check task metadata
    task_keys = r.keys('celery-task-meta-*')
    print(f"\nTask result keys in Redis: {len(task_keys)}")
    
    # Check if there are pending items
    if crawler_queue > 0:
        print(f"\n⚠️  WARNING: {crawler_queue} tasks stuck in crawler queue!")
        print("   Tasks are not being processed by the worker.")
    
    if nlp_queue > 0:
        print(f"\n⚠️  WARNING: {nlp_queue} tasks stuck in NLP queue!")
    
    # Show recent task results
    if task_keys:
        print(f"\nRecent task results (last 5):")
        for key in task_keys[-5:]:
            task_id = key.replace('celery-task-meta-', '')
            result = r.get(key)
            print(f"  {task_id[:16]}... = {result[:100] if result else 'None'}...")
    
    print("\n" + "="*60)
    
except Exception as e:
    print(f"Error connecting to Redis: {e}")
