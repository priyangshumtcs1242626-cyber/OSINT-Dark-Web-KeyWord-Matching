# Start Celery Beat scheduler manually
# Keep this terminal window open while running

Write-Host "Starting Celery Beat Scheduler..." -ForegroundColor Cyan
Write-Host "This will schedule crawls every 5 minutes" -ForegroundColor Yellow
Write-Host "Keep this window open!" -ForegroundColor Yellow
Write-Host ""

cd "D:\Dark Web"
& .\venv\Scripts\Activate.ps1

# Set environment
$env:PYTHONPATH = "D:\Dark Web"

# Start beat
Write-Host "Starting beat..." -ForegroundColor Green
celery -A backend.crawler.tasks beat --loglevel=info
