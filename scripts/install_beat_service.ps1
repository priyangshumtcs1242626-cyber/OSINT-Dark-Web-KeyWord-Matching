# Install Celery Beat as a Windows Service using NSSM
# Run this script as Administrator

param(
    [string]$ServiceName = "DarkWebBeat",
    [string]$WorkspacePath = "D:\Dark Web",
    [string]$VenvPath = "D:\Dark Web\venv",
    [string]$LogPath = "D:\Dark Web\logs"
)

$ErrorActionPreference = "Stop"

Write-Host "Installing Celery Beat as Windows Service: $ServiceName" -ForegroundColor Cyan

# Check if running as admin
$currentPrincipal = New-Object Security.Principal.WindowsPrincipal([Security.Principal.WindowsIdentity]::GetCurrent())
if (-not $currentPrincipal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    Write-Host "ERROR: This script must be run as Administrator" -ForegroundColor Red
    exit 1
}

# Check if NSSM is installed
$nssmPath = Get-Command nssm.exe -ErrorAction SilentlyContinue
if (-not $nssmPath) {
    Write-Host "ERROR: NSSM not found. Install with: choco install nssm" -ForegroundColor Red
    Write-Host "Or download from: https://nssm.cc/download" -ForegroundColor Yellow
    exit 1
}

# Check if service already exists
$existingService = Get-Service -Name $ServiceName -ErrorAction SilentlyContinue
if ($existingService) {
    Write-Host "Service $ServiceName already exists. Stopping and removing..." -ForegroundColor Yellow
    nssm stop $ServiceName
    Start-Sleep -Seconds 2
    nssm remove $ServiceName confirm
    Start-Sleep -Seconds 2
}

# Ensure log directory exists
if (-not (Test-Path $LogPath)) {
    New-Item -ItemType Directory -Path $LogPath -Force | Out-Null
}

# Paths
$pythonExe = Join-Path $VenvPath "Scripts\python.exe"
$celeryExe = Join-Path $VenvPath "Scripts\celery.exe"
$logFile = Join-Path $LogPath "beat.log"
$errorLogFile = Join-Path $LogPath "beat_error.log"

# Verify paths exist
if (-not (Test-Path $pythonExe)) {
    Write-Host "ERROR: Python executable not found at: $pythonExe" -ForegroundColor Red
    exit 1
}

if (-not (Test-Path $celeryExe)) {
    Write-Host "ERROR: Celery executable not found at: $celeryExe" -ForegroundColor Red
    exit 1
}

Write-Host "Creating service with NSSM..." -ForegroundColor Green

# Install service
nssm install $ServiceName $celeryExe

# Configure service parameters
nssm set $ServiceName AppParameters "-A backend.crawler.tasks beat --loglevel=info"
nssm set $ServiceName AppDirectory $WorkspacePath
nssm set $ServiceName DisplayName "Dark Web Monitor - Celery Beat Scheduler"
nssm set $ServiceName Description "Schedules periodic crawls for dark web monitoring targets"
nssm set $ServiceName Start SERVICE_AUTO_START

# Logging
nssm set $ServiceName AppStdout $logFile
nssm set $ServiceName AppStderr $errorLogFile
nssm set $ServiceName AppStdoutCreationDisposition 4  # Append
nssm set $ServiceName AppStderrCreationDisposition 4  # Append
nssm set $ServiceName AppRotateFiles 1
nssm set $ServiceName AppRotateOnline 1
nssm set $ServiceName AppRotateBytes 10485760  # 10MB

# Recovery/restart settings
nssm set $ServiceName AppExit Default Restart
nssm set $ServiceName AppRestartDelay 5000  # 5 seconds
nssm set $ServiceName AppThrottle 10000  # 10 seconds minimum runtime before considering it started successfully

# Environment (if needed, can add PATH or other vars)
# nssm set $ServiceName AppEnvironmentExtra "PYTHONUNBUFFERED=1"

Write-Host "Service installed successfully!" -ForegroundColor Green
Write-Host ""
Write-Host "Service Details:" -ForegroundColor Cyan
Write-Host "  Name: $ServiceName"
Write-Host "  Display: Dark Web Monitor - Celery Beat Scheduler"
Write-Host "  Executable: $celeryExe"
Write-Host "  Working Directory: $WorkspacePath"
Write-Host "  Log File: $logFile"
Write-Host "  Error Log: $errorLogFile"
Write-Host ""
Write-Host "Starting service..." -ForegroundColor Green
nssm start $ServiceName

Start-Sleep -Seconds 3

# Check status
$service = Get-Service -Name $ServiceName
if ($service.Status -eq "Running") {
    Write-Host "✓ Service is running!" -ForegroundColor Green
} else {
    Write-Host "⚠ Service status: $($service.Status)" -ForegroundColor Yellow
    Write-Host "Check logs at: $errorLogFile" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "Useful commands:" -ForegroundColor Cyan
Write-Host "  Start:   nssm start $ServiceName"
Write-Host "  Stop:    nssm stop $ServiceName"
Write-Host "  Restart: nssm restart $ServiceName"
Write-Host "  Status:  nssm status $ServiceName"
Write-Host "  Remove:  nssm remove $ServiceName confirm"
Write-Host "  Logs:    Get-Content '$logFile' -Tail 50 -Wait"
