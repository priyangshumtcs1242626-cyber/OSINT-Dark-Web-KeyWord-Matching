#!/usr/bin/env powershell
# Stop All Celery Workers Script
# Safely stops all Celery workers, beat scheduler, and Flower monitoring

Write-Host "=== Stopping All Celery/Python Processes ===" -ForegroundColor Cyan

# Find all Python processes
$pythonProcesses = Get-Process | Where-Object {$_.ProcessName -like '*python*'}

if ($pythonProcesses) {
    Write-Host "`nFound $($pythonProcesses.Count) Python process(es):" -ForegroundColor Yellow
    foreach ($proc in $pythonProcesses) {
        $cmdLine = (Get-CimInstance Win32_Process -Filter "ProcessId = $($proc.Id)" -ErrorAction SilentlyContinue).CommandLine
        if ($cmdLine) {
            $displayCmd = $cmdLine.Substring(0, [Math]::Min(100, $cmdLine.Length))
            Write-Host "  PID $($proc.Id): $displayCmd..." -ForegroundColor White
        } else {
            Write-Host "  PID $($proc.Id): (no command line info)" -ForegroundColor Gray
        }
    }

    # Ask for confirmation
    $confirmation = Read-Host "`nStop ALL these processes? (y/n)"
    if ($confirmation -eq 'y' -or $confirmation -eq 'Y') {
        foreach ($proc in $pythonProcesses) {
            try {
                Stop-Process -Id $proc.Id -Force -ErrorAction Stop
                Write-Host "  ✓ Stopped PID $($proc.Id)" -ForegroundColor Green
            } catch {
                Write-Host "  ✗ Failed to stop PID $($proc.Id): $($_.Exception.Message)" -ForegroundColor Red
            }
        }
    } else {
        Write-Host "Cancelled." -ForegroundColor Yellow
        exit
    }
} else {
    Write-Host "No Python processes found." -ForegroundColor Green
}

# Clean up PID files
Write-Host "`nCleaning up PID files..." -ForegroundColor Cyan
$pidFiles = @(
    "logs\worker_crawler.pid",
    "logs\worker_nlp.pid", 
    "logs\beat.pid"
)

foreach ($file in $pidFiles) {
    if (Test-Path $file) {
        try {
            Remove-Item $file -Force
            Write-Host "  ✓ Removed $file" -ForegroundColor Green
        } catch {
            Write-Host "  ✗ Failed to remove $file: $($_.Exception.Message)" -ForegroundColor Red
        }
    }
}

# Clean up Celery Beat schedule database
Write-Host "`nCleaning up Celery Beat schedule..." -ForegroundColor Cyan
$beatFiles = Get-ChildItem -Path "." -Filter "celerybeat-schedule*" -ErrorAction SilentlyContinue
foreach ($file in $beatFiles) {
    try {
        Remove-Item $file.FullName -Force
        Write-Host "  ✓ Removed $($file.Name)" -ForegroundColor Green
    } catch {
        Write-Host "  ✗ Failed to remove $($file.Name): $($_.Exception.Message)" -ForegroundColor Red
    }
}

Write-Host "`n=== All processes stopped and cleanup complete ===" -ForegroundColor Green
Write-Host "You can now restart workers with unique node names." -ForegroundColor Cyan
