# Start Celery NLP Worker with unique node name
# Run this in a dedicated PowerShell terminal

# Activate virtual environment
& ".\venv\Scripts\Activate.ps1"

# Generate unique node name to avoid conflicts
$nodeName = "nlp_worker@$env:COMPUTERNAME"

Write-Host "Starting NLP Worker with node name: $nodeName" -ForegroundColor Green

# Start Celery NLP worker
celery -A backend.nlp.tasks worker `
    --loglevel=info `
    --concurrency=2 `
    -Q nlp `
    -n $nodeName `
    --pidfile="logs/worker_nlp.pid" `
    --logfile="logs/worker_nlp.log"
