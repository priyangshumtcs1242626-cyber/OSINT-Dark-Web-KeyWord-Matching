# Start Marketplace Mirror Management Services
# This script starts all required Celery services with unique node names

$ErrorActionPreference = "Stop"
$env:URL_ENCRYPTION_KEY = "uKksV-_PZRgN6ZQJ8s-_xpk65yzYPVBHZFiRojDS9PY="

Write-Host "`n=== Starting Marketplace Mirror Management Services ===" -ForegroundColor Cyan

# 1. Start Celery Beat (Scheduler)
Write-Host "`n[1/3] Starting Celery Beat scheduler..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-Command",
    "cd 'd:\Dark Web'; `$env:URL_ENCRYPTION_KEY='uKksV-_PZRgN6ZQJ8s-_xpk65yzYPVBHZFiRojDS9PY='; Write-Host 'Celery Beat - Task Scheduler' -ForegroundColor Green; & venv\Scripts\celery.exe -A backend.crawler.tasks beat -l info --pidfile=logs/beat.pid"
)
Start-Sleep -Seconds 3

# 2. Start Celery Worker (Crawler Queue)
Write-Host "[2/3] Starting Celery Worker (crawler)..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-Command",
    "cd 'd:\Dark Web'; `$env:URL_ENCRYPTION_KEY='uKksV-_PZRgN6ZQJ8s-_xpk65yzYPVBHZFiRojDS9PY='; Write-Host 'Celery Worker - Crawler & Marketplace Tasks' -ForegroundColor Green; & venv\Scripts\celery.exe -A backend.crawler.tasks worker -n crawler@%h --pool=solo --concurrency=5 --queues=crawler,celery -l info --pidfile=logs/worker_crawler.pid"
)
Start-Sleep -Seconds 3

# 3. Start Celery Worker (NLP Queue)
Write-Host "[3/3] Starting Celery Worker (nlp)..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-Command",
    "cd 'd:\Dark Web'; `$env:URL_ENCRYPTION_KEY='uKksV-_PZRgN6ZQJ8s-_xpk65yzYPVBHZFiRojDS9PY='; Write-Host 'Celery Worker - NLP Tasks' -ForegroundColor Green; & venv\Scripts\celery.exe -A backend.crawler.tasks worker -n nlp@%h --pool=solo --concurrency=3 --queues=nlp -l info --pidfile=logs/worker_nlp.pid"
)

Write-Host "`n=== All services started ===" -ForegroundColor Green
Write-Host "`nRunning services:" -ForegroundColor Cyan
Write-Host "  - Celery Beat (scheduler) - schedules marketplace health checks"
Write-Host "  - Celery Worker 'crawler@hostname' - executes crawler & marketplace tasks"
Write-Host "  - Celery Worker 'nlp@hostname' - executes NLP tasks"

Write-Host "`nTo start Flower monitoring UI:" -ForegroundColor Yellow
Write-Host "  celery -A backend.crawler.tasks flower --port=5555"

Write-Host "`nTo view status:" -ForegroundColor Yellow
Write-Host "  celery -A backend.crawler.tasks inspect active"
Write-Host "  celery -A backend.crawler.tasks inspect registered"

Write-Host "`nTo stop all services:" -ForegroundColor Yellow
Write-Host "  taskkill /F /IM celery.exe /T" -ForegroundColor Red
Write-Host ""
