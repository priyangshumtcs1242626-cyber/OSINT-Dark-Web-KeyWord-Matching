# Monitor Dark Web services and restart if needed
# This script checks the health of Celery Beat and workers
# Can be run as a scheduled task or manually

param(
    [string]$WorkspacePath = "D:\Dark Web",
    [int]$CheckIntervalSeconds = 60,
    [switch]$RunOnce,
    [switch]$RestartIfUnhealthy,
    [switch]$Verbose
)

$ErrorActionPreference = "Continue"

# Activate virtual environment
$venvActivate = Join-Path $WorkspacePath "venv\Scripts\Activate.ps1"
if (Test-Path $venvActivate) {
    & $venvActivate
}

Set-Location $WorkspacePath

function Write-Log {
    param([string]$Message, [string]$Level = "INFO")
    
    $timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    $color = switch ($Level) {
        "ERROR" { "Red" }
        "WARN" { "Yellow" }
        "SUCCESS" { "Green" }
        default { "White" }
    }
    
    $logMessage = "[$timestamp] [$Level] $Message"
    Write-Host $logMessage -ForegroundColor $color
    
    # Also write to log file
    $logFile = Join-Path $WorkspacePath "logs\service_monitor.log"
    Add-Content -Path $logFile -Value $logMessage
}

function Test-ServiceHealth {
    param([string]$ServiceName)
    
    try {
        $service = Get-Service -Name $ServiceName -ErrorAction SilentlyContinue
        
        if (-not $service) {
            Write-Log "Service $ServiceName not found" "ERROR"
            return $false
        }
        
        if ($service.Status -ne "Running") {
            Write-Log "Service $ServiceName is $($service.Status)" "WARN"
            return $false
        }
        
        if ($Verbose) {
            Write-Log "Service $ServiceName is running" "SUCCESS"
        }
        return $true
    }
    catch {
        Write-Log "Error checking service $ServiceName: $_" "ERROR"
        return $false
    }
}

function Test-CeleryWorkers {
    try {
        # Set PYTHONPATH for import resolution
        $env:PYTHONPATH = $WorkspacePath
        
        # Check if workers are responding
        $output = & python -m celery -A backend.crawler.tasks inspect ping 2>&1 | Out-String
        
        if ($LASTEXITCODE -eq 0 -and $output -match "pong") {
            if ($Verbose) {
                Write-Log "Celery workers are responding to ping" "SUCCESS"
            }
            return $true
        }
        else {
            Write-Log "Celery workers not responding to ping" "WARN"
            if ($Verbose) {
                Write-Log "Output: $output" "INFO"
            }
            return $false
        }
    }
    catch {
        Write-Log "Error checking Celery workers: $_" "ERROR"
        return $false
    }
}

function Test-CeleryBeat {
    try {
        # Check beat log for recent activity (last 5 minutes)
        $beatLog = Join-Path $WorkspacePath "logs\beat.log"
        
        if (-not (Test-Path $beatLog)) {
            Write-Log "Beat log file not found: $beatLog" "WARN"
            return $false
        }
        
        $recentLines = Get-Content $beatLog -Tail 20
        $now = Get-Date
        
        # Look for recent scheduler activity
        foreach ($line in $recentLines) {
            if ($line -match "Scheduler: Sending due task") {
                # Extract timestamp if possible (format: [2025-10-16 13:50:01,085])
                if ($line -match "\[(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})") {
                    $logTime = [DateTime]::ParseExact($matches[1], "yyyy-MM-dd HH:mm:ss", $null)
                    $timeDiff = ($now - $logTime).TotalMinutes
                    
                    if ($timeDiff -lt 10) {
                        if ($Verbose) {
                            Write-Log "Beat scheduler active (last activity $([Math]::Round($timeDiff, 1)) minutes ago)" "SUCCESS"
                        }
                        return $true
                    }
                }
            }
        }
        
        Write-Log "No recent Beat scheduler activity in last 10 minutes" "WARN"
        return $false
    }
    catch {
        Write-Log "Error checking Celery Beat: $_" "ERROR"
        return $false
    }
}

function Test-RedisConnection {
    try {
        # Simple test - check if we can connect to Redis
        $pythonScript = @"
import redis
import sys
try:
    r = redis.Redis(host='localhost', port=6379, db=1)
    r.ping()
    sys.exit(0)
except Exception as e:
    print(f'Redis error: {e}')
    sys.exit(1)
"@
        
        $tempFile = [System.IO.Path]::GetTempFileName() + ".py"
        Set-Content -Path $tempFile -Value $pythonScript
        
        & python $tempFile 2>&1 | Out-Null
        Remove-Item $tempFile -Force
        
        if ($LASTEXITCODE -eq 0) {
            if ($Verbose) {
                Write-Log "Redis connection OK" "SUCCESS"
            }
            return $true
        }
        else {
            Write-Log "Redis connection failed" "ERROR"
            return $false
        }
    }
    catch {
        Write-Log "Error testing Redis: $_" "ERROR"
        return $false
    }
}

function Restart-ServiceIfNeeded {
    param([string]$ServiceName)
    
    if (-not $RestartIfUnhealthy) {
        Write-Log "Restart disabled. Use -RestartIfUnhealthy to enable automatic restarts" "WARN"
        return
    }
    
    try {
        Write-Log "Attempting to restart service: $ServiceName" "WARN"
        
        # Stop service
        nssm stop $ServiceName
        Start-Sleep -Seconds 5
        
        # Start service
        nssm start $ServiceName
        Start-Sleep -Seconds 5
        
        # Verify it's running
        $service = Get-Service -Name $ServiceName
        if ($service.Status -eq "Running") {
            Write-Log "Successfully restarted $ServiceName" "SUCCESS"
        }
        else {
            Write-Log "Failed to restart $ServiceName - status: $($service.Status)" "ERROR"
        }
    }
    catch {
        Write-Log "Error restarting service $ServiceName: $_" "ERROR"
    }
}

function Invoke-HealthCheck {
    Write-Log "Starting health check..." "INFO"
    
    $allHealthy = $true
    
    # Check Redis
    Write-Log "Checking Redis connection..." "INFO"
    if (-not (Test-RedisConnection)) {
        $allHealthy = $false
        Write-Log "❌ Redis is not accessible" "ERROR"
    }
    else {
        Write-Log "✓ Redis OK" "SUCCESS"
    }
    
    # Check services
    $services = @("DarkWebBeat", "DarkWebCrawler", "DarkWebNLP")
    
    foreach ($serviceName in $services) {
        Write-Log "Checking service: $serviceName..." "INFO"
        
        if (-not (Test-ServiceHealth -ServiceName $serviceName)) {
            $allHealthy = $false
            Write-Log "❌ $serviceName is unhealthy" "ERROR"
            Restart-ServiceIfNeeded -ServiceName $serviceName
        }
        else {
            Write-Log "✓ $serviceName OK" "SUCCESS"
        }
    }
    
    # Check Celery workers
    Write-Log "Checking Celery workers..." "INFO"
    if (-not (Test-CeleryWorkers)) {
        $allHealthy = $false
        Write-Log "❌ Celery workers not responding" "ERROR"
    }
    else {
        Write-Log "✓ Celery workers OK" "SUCCESS"
    }
    
    # Check Beat scheduler
    Write-Log "Checking Beat scheduler..." "INFO"
    if (-not (Test-CeleryBeat)) {
        $allHealthy = $false
        Write-Log "❌ Beat scheduler not active" "ERROR"
        Restart-ServiceIfNeeded -ServiceName "DarkWebBeat"
    }
    else {
        Write-Log "✓ Beat scheduler OK" "SUCCESS"
    }
    
    Write-Log "----------------------------------------" "INFO"
    if ($allHealthy) {
        Write-Log "All components healthy ✓" "SUCCESS"
    }
    else {
        Write-Log "Some components are unhealthy - see above" "WARN"
    }
    Write-Log "----------------------------------------" "INFO"
    
    return $allHealthy
}

# Main execution
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Dark Web Monitor - Service Health Check" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

if ($RunOnce) {
    Invoke-HealthCheck
    Write-Host ""
    Write-Host "Health check complete." -ForegroundColor Cyan
}
else {
    Write-Log "Starting continuous monitoring (check interval: $CheckIntervalSeconds seconds)" "INFO"
    Write-Log "Press Ctrl+C to stop" "INFO"
    Write-Log "" "INFO"
    
    while ($true) {
        try {
            Invoke-HealthCheck
            Write-Host ""
            Write-Host "Next check in $CheckIntervalSeconds seconds..." -ForegroundColor Gray
            Start-Sleep -Seconds $CheckIntervalSeconds
        }
        catch {
            Write-Log "Monitoring error: $_" "ERROR"
            Start-Sleep -Seconds $CheckIntervalSeconds
        }
    }
}
