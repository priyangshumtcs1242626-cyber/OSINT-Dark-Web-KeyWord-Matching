# Start Crawler Worker
# Run this in a dedicated terminal window

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  STARTING CRAWLER WORKER" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Activate virtual environment
Write-Host "Activating virtual environment..." -ForegroundColor Yellow
& .\venv\Scripts\Activate.ps1

Write-Host ""
Write-Host "Starting crawler worker..." -ForegroundColor Yellow
Write-Host "Queue: crawler" -ForegroundColor White
Write-Host "Node: crawler@$env:COMPUTERNAME" -ForegroundColor White
Write-Host "Concurrency: 5" -ForegroundColor White
Write-Host "Events: ENABLED (-E flag)" -ForegroundColor White
Write-Host ""
Write-Host "Press Ctrl+C to stop the worker" -ForegroundColor Gray
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Start crawler worker
celery -A backend.crawler.tasks worker --loglevel=info --pool=solo --concurrency=5 -Q crawler -n crawler@$env:COMPUTERNAME -E
