# Install all Dark Web Monitor services (Beat + Crawler + NLP)
# Run this script as Administrator

param(
    [string]$WorkspacePath = "D:\Dark Web"
)

$ErrorActionPreference = "Stop"

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Dark Web Monitor - Service Installation" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if running as admin
$currentPrincipal = New-Object Security.Principal.WindowsPrincipal([Security.Principal.WindowsIdentity]::GetCurrent())
if (-not $currentPrincipal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    Write-Host "ERROR: This script must be run as Administrator" -ForegroundColor Red
    Write-Host "Right-click PowerShell and select 'Run as Administrator'" -ForegroundColor Yellow
    exit 1
}

# Check if NSSM is installed
$nssmPath = Get-Command nssm.exe -ErrorAction SilentlyContinue
if (-not $nssmPath) {
    Write-Host "ERROR: NSSM not found." -ForegroundColor Red
    Write-Host ""
    Write-Host "Install NSSM using one of these methods:" -ForegroundColor Yellow
    Write-Host "  1. Using Chocolatey: choco install nssm" -ForegroundColor Cyan
    Write-Host "  2. Download from: https://nssm.cc/download" -ForegroundColor Cyan
    Write-Host "     Extract and add to PATH" -ForegroundColor Cyan
    exit 1
}

Write-Host "âœ“ NSSM found at: $($nssmPath.Source)" -ForegroundColor Green
Write-Host ""

# Set location
Set-Location $WorkspacePath

# Install services in order
$services = @(
    @{Name="DarkWebBeat"; Script=".\scripts\install_beat_service.ps1"; Description="Celery Beat Scheduler"}
    @{Name="DarkWebCrawler"; Script=".\scripts\install_crawler_service.ps1"; Description="Crawler Worker"}
    @{Name="DarkWebNLP"; Script=".\scripts\install_nlp_service.ps1"; Description="NLP Worker"}
)

foreach ($service in $services) {
    Write-Host "Installing $($service.Description)..." -ForegroundColor Cyan
    Write-Host "----------------------------------------" -ForegroundColor Gray
    
    try {
        & $service.Script
        Write-Host ""
        Write-Host "âœ“ $($service.Name) installed successfully" -ForegroundColor Green
        Write-Host ""
    }
    catch {
        Write-Host "âœ— Failed to install $($service.Name): $_" -ForegroundColor Red
        Write-Host ""
    }
    
    Start-Sleep -Seconds 2
}

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Installation Summary" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check all services
$allServices = Get-Service -Name "DarkWeb*" -ErrorAction SilentlyContinue
if ($allServices) {
    foreach ($svc in $allServices) {
        $status = $svc.Status
        $color = if ($status -eq "Running") { "Green" } else { "Yellow" }
        Write-Host "$($svc.Name): $status" -ForegroundColor $color
    }
}
else {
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

