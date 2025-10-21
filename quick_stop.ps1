# Quick Stop All Services
# Immediately stops all Python processes and cleans up

Write-Host "Stopping all Python processes..." -ForegroundColor Yellow

Get-Process -Name "python*" -ErrorAction SilentlyContinue | ForEach-Object {
    Write-Host "  Stopped PID $($_.Id)" -ForegroundColor Gray
    Stop-Process -Id $_.Id -Force -ErrorAction SilentlyContinue
}

Write-Host "Cleaning up..." -ForegroundColor Yellow
Remove-Item "logs\*.pid" -Force -ErrorAction SilentlyContinue
Remove-Item "celerybeat-schedule*" -Force -ErrorAction SilentlyContinue

Write-Host "All services stopped!" -ForegroundColor Green
