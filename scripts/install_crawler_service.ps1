# Install Celery Crawler Worker as a Windows Service using NSSM
# Run this script as Administrator

param(
    [string]$ServiceName = "DarkWebCrawler",
    [string]$WorkspacePath = "D:\Dark Web",
    [string]$VenvPath = "D:\Dark Web\venv",
    [string]$LogPath = "D:\Dark Web\logs",
    [int]$Concurrency = 5
)

$ErrorActionPreference = "Stop"

Write-Host "Installing Celery Crawler Worker as Windows Service: $ServiceName" -ForegroundColor Cyan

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
$logFile = Join-Path $LogPath "crawler.log"
$errorLogFile = Join-Path $LogPath "crawler_error.log"
$nodeName = "crawler@$env:COMPUTERNAME"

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
$appParams = "-A backend.crawler.tasks worker -Q crawler -n `"$nodeName`" -E --loglevel=info --concurrency=$Concurrency --pool=solo"
nssm set $ServiceName AppParameters $appParams
nssm set $ServiceName AppDirectory $WorkspacePath
nssm set $ServiceName DisplayName "Dark Web Monitor - Crawler Worker"
nssm set $ServiceName Description "Processes crawl tasks for dark web monitoring"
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
nssm set $ServiceName AppThrottle 15000  # 15 seconds minimum runtime

# Set dependencies (ensure Redis and PostgreSQL are running first)
# Uncomment if you have Redis/PostgreSQL as Windows services
# nssm set $ServiceName DependOnService Redis PostgreSQL

Write-Host "Service installed successfully!" -ForegroundColor Green
Write-Host ""
Write-Host "Service Details:" -ForegroundColor Cyan
Write-Host "  Name: $ServiceName"
Write-Host "  Display: Dark Web Monitor - Crawler Worker"
Write-Host "  Executable: $celeryExe"
Write-Host "  Queue: crawler"
Write-Host "  Node: $nodeName"
Write-Host "  Concurrency: $Concurrency"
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
