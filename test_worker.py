from backend.crawler.tasks import health_check
import time

print("Testing health check task...")
result = health_check.apply_async()
print(f"Task ID: {result.id}")
print(f"Initial status: {result.status}")

print("\nWaiting 10 seconds...")
time.sleep(10)

print(f"Final status: {result.status}")
if result.ready():
    print(f"Result: {result.result}")
else:
    print("⚠️  Task still not completed - WORKER MAY NOT BE RUNNING")
