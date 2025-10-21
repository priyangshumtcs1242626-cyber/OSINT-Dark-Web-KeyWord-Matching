# Start Crawler Worker with Unique Node Name
# Using solo pool for Windows compatibility

# Activate virtual environment
& ".\venv\Scripts\Activate.ps1"

# Generate unique node name to avoid conflicts
$nodeName = "crawler_worker_solo@$env:COMPUTERNAME"

Write-Host "Starting Crawler Worker (Solo Pool) with node name: $nodeName" -ForegroundColor Green

# Start Celery Crawler worker with solo pool (Windows-compatible)
celery -A backend.crawler.tasks worker `
    --pool=solo `
    --concurrency=5 `
    --queues=crawler `
    -n $nodeName `
    --loglevel=info `
    --pidfile="logs/worker_crawler_solo.pid" `
    --logfile="logs/worker_crawler_solo.log"
