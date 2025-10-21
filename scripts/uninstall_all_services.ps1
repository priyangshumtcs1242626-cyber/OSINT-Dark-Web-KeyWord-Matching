# Uninstall all Dark Web Monitor services
# Run this script as Administrator

param(
    [switch]$Confirm = $false
)

$ErrorActionPreference = "Stop"

Write-Host "========================================" -ForegroundColor Yellow
Write-Host "Dark Web Monitor - Service Uninstallation" -ForegroundColor Yellow
Write-Host "========================================" -ForegroundColor Yellow
Write-Host ""

# Check if running as admin
$currentPrincipal = New-Object Security.Principal.WindowsPrincipal([Security.Principal.WindowsIdentity]::GetCurrent())
if (-not $currentPrincipal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    Write-Host "ERROR: This script must be run as Administrator" -ForegroundColor Red
    exit 1
}

# Get all Dark Web services
$services = Get-Service -Name "DarkWeb*" -ErrorAction SilentlyContinue

if (-not $services) {
    Write-Host "No Dark Web Monitor services found." -ForegroundColor Green
    exit 0
}

Write-Host "Found the following services:" -ForegroundColor Cyan
foreach ($svc in $services) {
    Write-Host "  - $($svc.Name) ($($svc.Status))" -ForegroundColor White
}
Write-Host ""

if (-not $Confirm) {
    $response = Read-Host "Do you want to uninstall these services? (yes/no)"
    if ($response -ne "yes") {
        Write-Host "Uninstallation cancelled." -ForegroundColor Yellow
        exit 0
    }
}

Write-Host ""
Write-Host "Uninstalling services..." -ForegroundColor Yellow
Write-Host ""

foreach ($svc in $services) {
    try {
        Write-Host "Stopping $($svc.Name)..." -ForegroundColor Cyan
        nssm stop $svc.Name
        Start-Sleep -Seconds 2
        
        Write-Host "Removing $($svc.Name)..." -ForegroundColor Cyan
        nssm remove $svc.Name confirm
        Start-Sleep -Seconds 1
        
        Write-Host "✓ $($svc.Name) uninstalled" -ForegroundColor Green
        Write-Host ""
    }
    catch {
        Write-Host "✗ Failed to uninstall $($svc.Name): $_" -ForegroundColor Red
        Write-Host ""
    }
}

Write-Host "========================================" -ForegroundColor Green
Write-Host "Uninstallation complete" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "Note: Log files in D:\Dark Web\logs\ were not deleted." -ForegroundColor Yellow
