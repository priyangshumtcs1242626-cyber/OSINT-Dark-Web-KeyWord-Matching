# Install All Dark Web Intelligence Services
# Run as Administrator

param(
    [switch]$Force
)

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Dark Web Intelligence - Service Installer" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if running as administrator
$currentPrincipal = New-Object Security.Principal.WindowsPrincipal([Security.Principal.WindowsIdentity]::GetCurrent())
$isAdmin = $currentPrincipal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)

if (-not $isAdmin) {
    Write-Host "ERROR: This script must be run as Administrator!" -ForegroundColor Red
    Write-Host "Right-click PowerShell and select 'Run as Administrator'" -ForegroundColor Yellow
    exit 1
}

# Check if NSSM is installed
$nssm = Get-Command nssm -ErrorAction SilentlyContinue
if (-not $nssm) {
    Write-Host "ERROR: NSSM is not installed!" -ForegroundColor Red
    Write-Host "Install NSSM first: choco install nssm" -ForegroundColor Yellow
    exit 1
}

# Change to workspace directory
$workspaceDir = Split-Path -Parent $PSScriptRoot
Set-Location $workspaceDir

Write-Host "Installing all services..." -ForegroundColor Green
Write-Host ""

# Define services to install
$services = @(
    @{Name="DarkWebBeat"; Script=".\scripts\install_beat_service.ps1"; Description="Celery Beat Scheduler"},
    @{Name="DarkWebCrawler"; Script=".\scripts\install_crawler_service.ps1"; Description="Crawler Worker"},
    @{Name="DarkWebNLP"; Script=".\scripts\install_nlp_service.ps1"; Description="NLP Worker"}
)

# Install each service
$successCount = 0
$failCount = 0

foreach ($service in $services) {
    Write-Host "Installing $($service.Name)..." -ForegroundColor Yellow
    
    try {
        if ($Force) {
            & $service.Script -Force
        } else {
            & $service.Script
        }
        
        if ($LASTEXITCODE -eq 0 -or $?) {
            Write-Host "✓ $($service.Name) installed successfully" -ForegroundColor Green
            $successCount++
        } else {
            Write-Host "✗ $($service.Name) installation failed" -ForegroundColor Red
            $failCount++
        }
    }
    catch {
        Write-Host "✗ $($service.Name) installation failed: $_" -ForegroundColor Red
        $failCount++
    }
    
    Write-Host ""
}

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Installation Summary" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Successful: $successCount" -ForegroundColor Green
Write-Host "Failed: $failCount" -ForegroundColor $(if ($failCount -eq 0) { "Green" } else { "Red" })
Write-Host ""

# Check all services
$allServices = Get-Service -Name "DarkWeb*" -ErrorAction SilentlyContinue
if ($allServices) {
    Write-Host "Service Status:" -ForegroundColor Cyan
    foreach ($svc in $allServices) {
        $status = $svc.Status
        $color = if ($status -eq "Running") { "Green" } else { "Yellow" }
        Write-Host "$($svc.Name): $status" -ForegroundColor $color
    }
} else {
    Write-Host "No services found" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Next Steps:" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "1. Verify services are running:" -ForegroundColor White
Write-Host "   Get-Service DarkWeb*" -ForegroundColor Gray
Write-Host ""
Write-Host "2. Check logs:" -ForegroundColor White
Write-Host "   Get-Content 'D:\Dark Web\logs\beat.log' -Tail 50 -Wait" -ForegroundColor Gray
Write-Host "   Get-Content 'D:\Dark Web\logs\crawler.log' -Tail 50 -Wait" -ForegroundColor Gray
Write-Host "   Get-Content 'D:\Dark Web\logs\nlp.log' -Tail 50 -Wait" -ForegroundColor Gray
Write-Host ""
Write-Host "3. Monitor with Flower (optional):" -ForegroundColor White
Write-Host "   http://localhost:5555" -ForegroundColor Gray
Write-Host ""
Write-Host "4. Manage services:" -ForegroundColor White
Write-Host "   nssm start/stop/restart DarkWebBeat" -ForegroundColor Gray
Write-Host "   nssm start/stop/restart DarkWebCrawler" -ForegroundColor Gray
Write-Host "   nssm start/stop/restart DarkWebNLP" -ForegroundColor Gray
Write-Host ""
