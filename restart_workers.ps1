# Script to cleanly stop and restart Celery workers
# Run this script to restart both workers with clean state

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  CELERY WORKER RESTART SCRIPT" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Step 1: Kill any existing Celery processes
Write-Host "Step 1: Stopping all Celery workers..." -ForegroundColor Yellow
Write-Host ""

$celeryProcesses = Get-Process -Name "celery" -ErrorAction SilentlyContinue
if ($celeryProcesses) {
    Write-Host "  Found $($celeryProcesses.Count) Celery process(es)" -ForegroundColor White
    $celeryProcesses | Stop-Process -Force
    Start-Sleep -Seconds 2
    Write-Host "  ✓ All Celery processes stopped" -ForegroundColor Green
} else {
    Write-Host "  No Celery processes running" -ForegroundColor Gray
}

# Also check for Python processes running celery
Write-Host ""
Write-Host "  Checking for Python/Celery processes..." -ForegroundColor White
$pythonProcesses = Get-Process -Name "python*" -ErrorAction SilentlyContinue | Where-Object {
    $_.CommandLine -like "*celery*"
}

if ($pythonProcesses) {
    Write-Host "  Found $($pythonProcesses.Count) Python-Celery process(es)" -ForegroundColor White
    $pythonProcesses | Stop-Process -Force
    Start-Sleep -Seconds 2
    Write-Host "  ✓ Python-Celery processes stopped" -ForegroundColor Green
} else {
    Write-Host "  No Python-Celery processes found" -ForegroundColor Gray
}

Write-Host ""
Write-Host "Step 2: Clearing Redis queues (optional)..." -ForegroundColor Yellow
Write-Host "  Press 'Y' to clear Redis queues, or any other key to skip" -ForegroundColor Cyan
$clearRedis = Read-Host "  Clear queues? (Y/N)"

if ($clearRedis -eq 'Y' -or $clearRedis -eq 'y') {
    try {
        & .\venv\Scripts\Activate.ps1
        python -c "from redis import Redis; r = Redis(host='localhost', port=6379, db=1); r.delete('crawler', 'nlp_queue'); print('  ✓ Queues cleared')"
        Write-Host "  ✓ Redis queues cleared" -ForegroundColor Green
    } catch {
        Write-Host "  ⚠ Could not clear Redis queues (this is OK)" -ForegroundColor Yellow
    }
} else {
    Write-Host "  Skipped clearing queues" -ForegroundColor Gray
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Workers stopped successfully!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host ""
Write-Host "1. Start CRAWLER worker in a NEW terminal:" -ForegroundColor White
Write-Host "   cd 'D:\Dark Web'" -ForegroundColor Gray
Write-Host "   .\venv\Scripts\Activate.ps1" -ForegroundColor Gray
Write-Host "   celery -A backend.crawler.tasks worker --loglevel=info --pool=solo --concurrency=5 -Q crawler -n crawler@%COMPUTERNAME% -E" -ForegroundColor Cyan
Write-Host ""
Write-Host "2. Start NLP worker in ANOTHER NEW terminal:" -ForegroundColor White
Write-Host "   cd 'D:\Dark Web'" -ForegroundColor Gray
Write-Host "   .\venv\Scripts\Activate.ps1" -ForegroundColor Gray
Write-Host "   celery -A backend.nlp.tasks worker --loglevel=info --pool=solo --concurrency=3 -Q nlp_queue -n nlp@%COMPUTERNAME% -E" -ForegroundColor Cyan
Write-Host ""
Write-Host "3. Verify workers are running:" -ForegroundColor White
Write-Host "   celery -A backend.crawler.tasks inspect stats" -ForegroundColor Gray
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Press any key to exit..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
