# Start Celery Beat Scheduler
# Run this in a dedicated PowerShell terminal

# Activate virtual environment
& ".\venv\Scripts\Activate.ps1"

Write-Host "Starting Celery Beat Scheduler..." -ForegroundColor Green

# Start Celery Beat (scheduler for periodic tasks)
celery -A backend.crawler.tasks beat `
    --loglevel=info `
    --pidfile="logs/beat.pid" `
    --logfile="logs/beat.log" `
    --schedule="celerybeat-schedule"
