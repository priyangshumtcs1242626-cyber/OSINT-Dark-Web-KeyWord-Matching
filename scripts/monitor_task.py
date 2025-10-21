"""Monitor a specific Celery task"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import time
from celery.result import AsyncResult
from backend.crawler.tasks import celery_app

task_id = 'a52a7ca0-c8c0-4564-a103-679f2819285a'

print(f"Monitoring task: {task_id}\n")

result = AsyncResult(task_id, app=celery_app)

for i in range(60):  # Monitor for up to 2 minutes
    time.sleep(2)
    status = result.status
    
    print(f"[{i*2:3d}s] Status: {status}")
    
    if result.ready():
        print(f"\n{'='*80}")
        print("TASK COMPLETED")
        print(f"{'='*80}")
        print(f"Success: {result.successful()}")
        
        if result.successful():
            print(f"\n✅ Result:")
            print(result.result)
        else:
            print(f"\n❌ Error:")
            print(result.traceback)
        break
else:
    print(f"\n⏱️  Still running after {i*2}s")
    print(f"This is normal for Tor .onion sites")
    print(f"Check the crawler worker terminal for detailed logs")
