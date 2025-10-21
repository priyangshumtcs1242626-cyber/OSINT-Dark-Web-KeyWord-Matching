# Start NLP Worker with Unique Node Name
# Using solo pool for Windows compatibility

# Activate virtual environment
& ".\venv\Scripts\Activate.ps1"

# Generate unique node name to avoid conflicts
$nodeName = "nlp_worker_solo@$env:COMPUTERNAME"

Write-Host "Starting NLP Worker (Solo Pool) with node name: $nodeName" -ForegroundColor Green

# Start Celery NLP worker with solo pool (Windows-compatible)
celery -A backend.crawler.tasks worker `
    --pool=solo `
    --concurrency=3 `
    --queues=nlp `
    -n $nodeName `
    --loglevel=info `
    --pidfile="logs/worker_nlp_solo.pid" `
    --logfile="logs/worker_nlp_solo.log"
