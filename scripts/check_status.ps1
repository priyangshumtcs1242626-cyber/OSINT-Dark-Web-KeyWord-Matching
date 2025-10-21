# Check what's currently running and show next crawl status
# Run this to see if automatic crawling is active

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "DARK WEB MONITOR - CURRENT STATUS" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check Celery processes
Write-Host "Celery Processes Running:" -ForegroundColor Yellow
$celeryProcs = Get-Process -Name "celery" -ErrorAction SilentlyContinue
if ($celeryProcs) {
    $celeryProcs | ForEach-Object {
        $runtime = (Get-Date) - $_.StartTime
        Write-Host "  PID: $($_.Id) | Started: $($_.StartTime.ToString('HH:mm:ss')) | Runtime: $([Math]::Floor($runtime.TotalMinutes)) min" -ForegroundColor Green
    }
    Write-Host "  Total Celery processes: $($celeryProcs.Count)" -ForegroundColor Green
} else {
    Write-Host "  ❌ NO CELERY PROCESSES RUNNING" -ForegroundColor Red
    Write-Host "  You need to start Beat + workers for automatic crawling!" -ForegroundColor Yellow
}

Write-Host ""

# Check for Windows services
Write-Host "Windows Services:" -ForegroundColor Yellow
$services = Get-Service -Name "DarkWeb*" -ErrorAction SilentlyContinue
if ($services) {
    foreach ($svc in $services) {
        $status = $svc.Status
        $color = if ($status -eq "Running") { "Green" } else { "Red" }
        Write-Host "  $($svc.Name): $status" -ForegroundColor $color
    }
} else {
    Write-Host "  No Windows services installed" -ForegroundColor Gray
    Write-Host "  (Running in manual mode)" -ForegroundColor Gray
}

Write-Host ""
Write-Host "----------------------------------------" -ForegroundColor Gray

# Check next crawl schedule
Write-Host ""
Write-Host "Checking next crawl schedule..." -ForegroundColor Yellow
Write-Host ""

cd "D:\Dark Web"
$env:PYTHONPATH = "D:\Dark Web"
& .\venv\Scripts\python.exe scripts\check_next_crawl.py

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "WHAT'S HAPPENING:" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Determine what's running
if ($celeryProcs) {
    $beatRunning = $false
    $workerCount = 0
    
    # Check terminal titles or command lines (simplified check)
    foreach ($proc in $celeryProcs) {
        try {
            $cmdline = (Get-CimInstance Win32_Process -Filter "ProcessId = $($proc.Id)").CommandLine
            if ($cmdline -match "beat") {
                $beatRunning = $true
            }
            if ($cmdline -match "worker") {
                $workerCount++
            }
        } catch {
            # Can't determine exact type
        }
    }
    
    if ($beatRunning) {
        Write-Host "✅ Beat Scheduler: RUNNING" -ForegroundColor Green
        Write-Host "   - Schedules crawls every 5 minutes" -ForegroundColor Gray
        Write-Host "   - Next scheduling cycle within 5 minutes" -ForegroundColor Gray
    } else {
        Write-Host "⚠️ Beat Scheduler: NOT DETECTED" -ForegroundColor Yellow
        Write-Host "   - Automatic scheduling may not be working" -ForegroundColor Red
        Write-Host "   - Start Beat in a terminal: celery -A backend.crawler.tasks beat --loglevel=info" -ForegroundColor Gray
    }
    
    Write-Host ""
    
    if ($workerCount -gt 0) {
        Write-Host "✅ Workers: $workerCount RUNNING" -ForegroundColor Green
        Write-Host "   - Ready to process scheduled crawls" -ForegroundColor Gray
    } else {
        Write-Host "⚠️ Workers: NOT DETECTED" -ForegroundColor Yellow
        Write-Host "   - Tasks won't be processed without workers" -ForegroundColor Red
    }
    
    Write-Host ""
    
    if ($beatRunning -and $workerCount -gt 0) {
        Write-Host "✅ AUTOMATIC CRAWLING IS ACTIVE!" -ForegroundColor Green
        Write-Host ""
        Write-Host "Targets marked 'DUE NOW' will be crawled within the next 5 minutes." -ForegroundColor Cyan
        Write-Host "Check logs in real-time:" -ForegroundColor White
        Write-Host "  Get-Content 'logs\darkweb_intel.log' -Tail 50 -Wait" -ForegroundColor Gray
    } else {
        Write-Host "❌ AUTOMATIC CRAWLING NOT FULLY ACTIVE" -ForegroundColor Red
        Write-Host ""
        Write-Host "To start automatic crawling:" -ForegroundColor Yellow
        Write-Host "  1. Start Beat: .\scripts\start_beat.ps1" -ForegroundColor Gray
        Write-Host "  2. Start Workers: .\scripts\start_crawler_worker.ps1" -ForegroundColor Gray
        Write-Host "  3. Start NLP: .\scripts\start_nlp_worker.ps1" -ForegroundColor Gray
    }
} else {
    Write-Host "❌ NO CELERY PROCESSES RUNNING" -ForegroundColor Red
    Write-Host ""
    Write-Host "Automatic crawling is NOT active." -ForegroundColor Yellow
    Write-Host ""
    Write-Host "To start:" -ForegroundColor Cyan
    Write-Host "  Option A: Install as Windows services (recommended)" -ForegroundColor White
    Write-Host "    .\scripts\install_all_services.ps1" -ForegroundColor Gray
    Write-Host ""
    Write-Host "  Option B: Start manually in terminals" -ForegroundColor White
    Write-Host "    Terminal 1: .\scripts\start_beat.ps1" -ForegroundColor Gray
    Write-Host "    Terminal 2: .\scripts\start_crawler_worker.ps1" -ForegroundColor Gray
    Write-Host "    Terminal 3: .\scripts\start_nlp_worker.ps1" -ForegroundColor Gray
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
