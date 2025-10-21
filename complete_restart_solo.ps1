# Complete System Restart with Solo Pool Workers
# Optimized for Windows - uses solo pool instead of prefork

Write-Host "`n=== DARK WEB MONITORING - COMPLETE RESTART (SOLO POOL) ===" -ForegroundColor Cyan

# Stop all Python processes
Write-Host "[1/4] Stopping all Python processes..." -ForegroundColor Yellow
Get-Process -Name "python*" -ErrorAction SilentlyContinue | ForEach-Object {
    Write-Host "  Stopping PID $($_.Id)" -ForegroundColor Gray
    Stop-Process -Id $_.Id -Force -ErrorAction SilentlyContinue
}

# Clean up PID and schedule files
Write-Host "[2/4] Cleaning up files..." -ForegroundColor Yellow
Remove-Item "logs\*.pid" -Force -ErrorAction SilentlyContinue
Remove-Item "celerybeat-schedule*" -Force -ErrorAction SilentlyContinue
Write-Host "  Cleanup complete" -ForegroundColor Green

# Wait
Write-Host "[3/4] Waiting..." -ForegroundColor Yellow
Start-Sleep -Seconds 3

# Start services
Write-Host "[4/4] Starting services..." -ForegroundColor Yellow

Write-Host "  Starting Backend API..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd 'D:\Dark Web BackUp'; & '.\venv\Scripts\Activate.ps1'; python -m uvicorn backend.main:app --host 0.0.0.0 --port 8001 --reload"
Start-Sleep -Seconds 2

Write-Host "  Starting Crawler Worker (Solo Pool)..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd 'D:\Dark Web BackUp'; .\start_crawler_worker_solo.ps1"
Start-Sleep -Seconds 2

Write-Host "  Starting NLP Worker (Solo Pool)..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd 'D:\Dark Web BackUp'; .\start_nlp_worker_solo.ps1"
Start-Sleep -Seconds 2

Write-Host "  Starting Beat Scheduler..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd 'D:\Dark Web BackUp'; .\start_beat_scheduler.ps1"
Start-Sleep -Seconds 2

Write-Host "  Starting Flower..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd 'D:\Dark Web BackUp'; .\start_flower_monitoring.ps1"

Write-Host "`n=== ALL SERVICES STARTED ===" -ForegroundColor Green
Write-Host "Backend API: http://localhost:8001/docs" -ForegroundColor White
Write-Host "Flower:      http://localhost:5555" -ForegroundColor White
Write-Host "`nAll workers use SOLO POOL (Windows optimized)" -ForegroundColor Cyan
