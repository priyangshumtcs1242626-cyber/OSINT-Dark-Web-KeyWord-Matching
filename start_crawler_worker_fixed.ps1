# Start Celery Crawler Worker with unique node name
# Run this in a dedicated PowerShell terminal

# Activate virtual environment
& ".\venv\Scripts\Activate.ps1"

# Generate unique node name with timestamp to avoid conflicts
$nodeName = "crawler_worker@$env:COMPUTERNAME"

Write-Host "Starting Crawler Worker with node name: $nodeName" -ForegroundColor Green

# Start Celery crawler worker
celery -A backend.crawler.tasks worker `
    --loglevel=info `
    --concurrency=5 `
    -Q crawler `
    -n $nodeName `
    --pidfile="logs/worker_crawler.pid" `
    --logfile="logs/worker_crawler.log"
