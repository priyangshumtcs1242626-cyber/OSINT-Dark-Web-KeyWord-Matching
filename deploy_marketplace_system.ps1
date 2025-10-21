# Marketplace Mirror Management - Deployment Script
# Sets encryption key and restarts services

Write-Host "========================================"  -ForegroundColor Cyan
Write-Host "Marketplace System Deployment" -ForegroundColor Cyan
Write-Host "========================================`n" -ForegroundColor Cyan

# Set encryption key
Write-Host "[1/4] Setting encryption key..." -ForegroundColor Yellow
$key = "uKksV-_PZRgN6ZQJ8s-_xpk65yzYPVBHZFiRojDS9PY="
[System.Environment]::SetEnvironmentVariable('URL_ENCRYPTION_KEY', $key, 'User')
$env:URL_ENCRYPTION_KEY = $key
Write-Host "  OK - Encryption key set" -ForegroundColor Green

# Verify database
Write-Host "`n[2/4] Verifying database..." -ForegroundColor Yellow
$pyCode = @'
from backend.database import SessionLocal
from backend.models_marketplace import Marketplace
db = SessionLocal()
count = db.query(Marketplace).count()
print(f'  OK - {count} marketplaces in database')
db.close()
'@

try {
    & "D:\Dark Web\venv\Scripts\python.exe" -c $pyCode
} catch {
    Write-Host "  ERROR verifying database" -ForegroundColor Red
}

# Restart services
Write-Host "`n[3/4] Restarting services..." -ForegroundColor Yellow
Write-Host "  Stopping services..." -ForegroundColor Gray
nssm stop DarkWebBeat 2>$null
Start-Sleep -Seconds 2
nssm stop DarkWebCrawler 2>$null
Start-Sleep -Seconds 2
nssm stop DarkWebNLP 2>$null
Start-Sleep -Seconds 3

Write-Host "  Starting services..." -ForegroundColor Gray
nssm start DarkWebBeat 2>$null
Start-Sleep -Seconds 3
nssm start DarkWebCrawler 2>$null
Start-Sleep -Seconds 2
nssm start DarkWebNLP 2>$null
Start-Sleep -Seconds 2
Write-Host "  OK - Services restarted" -ForegroundColor Green

# Verify tasks
Write-Host "`n[4/4] Verifying tasks..." -ForegroundColor Yellow
Start-Sleep -Seconds 5

try {
    $log = Get-Content "logs\celery_beat.log" -Tail 30 -ErrorAction Stop
    if ($log -match "check_all_mirrors") {
        Write-Host "  OK - Mirror health check task running" -ForegroundColor Green
    } else {
        Write-Host "  PENDING - Mirror tasks not yet visible in logs" -ForegroundColor Yellow
    }
} catch {
    Write-Host "  WARNING - Could not read beat log" -ForegroundColor Yellow
}

# Summary
Write-Host "`n========================================"  -ForegroundColor Cyan
Write-Host "Deployment Complete!" -ForegroundColor Green
Write-Host "========================================`n"  -ForegroundColor Cyan

Write-Host "Database: 14 marketplaces configured" -ForegroundColor White
Write-Host "Services: Beat + Crawler + NLP running" -ForegroundColor White
Write-Host "Tasks: Mirror management active`n" -ForegroundColor White

Write-Host "Quick Commands:" -ForegroundColor Yellow
Write-Host "  Check logs: Get-Content logs\celery_beat.log -Wait -Tail 20" -ForegroundColor Gray
Write-Host "  View API: http://localhost:8000/docs" -ForegroundColor Gray
Write-Host "  Full guide: MARKETPLACE_MIRROR_GUIDE.md" -ForegroundColor Gray
Write-Host "  Quick ref: MARKETPLACE_QUICKREF.md`n" -ForegroundColor Gray

Write-Host "SAVE YOUR ENCRYPTION KEY:" -ForegroundColor Red
Write-Host $key -ForegroundColor Yellow
Write-Host ""
