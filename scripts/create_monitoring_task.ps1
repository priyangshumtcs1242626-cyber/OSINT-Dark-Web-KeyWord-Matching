# Create a Windows Scheduled Task for service monitoring
# Run this script as Administrator

param(
    [string]$TaskName = "DarkWebMonitor-HealthCheck",
    [string]$WorkspacePath = "D:\Dark Web",
    [int]$IntervalMinutes = 5
)

$ErrorActionPreference = "Stop"

Write-Host "Creating scheduled task for service monitoring..." -ForegroundColor Cyan

# Check if running as admin
$currentPrincipal = New-Object Security.Principal.WindowsPrincipal([Security.Principal.WindowsIdentity]::GetCurrent())
if (-not $currentPrincipal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    Write-Host "ERROR: This script must be run as Administrator" -ForegroundColor Red
    exit 1
}

# Remove existing task if it exists
$existingTask = Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
if ($existingTask) {
    Write-Host "Removing existing task..." -ForegroundColor Yellow
    Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false
}

# Script to run
$monitorScript = Join-Path $WorkspacePath "scripts\monitor_services.ps1"

if (-not (Test-Path $monitorScript)) {
    Write-Host "ERROR: Monitor script not found at: $monitorScript" -ForegroundColor Red
    exit 1
}

# Create task action
$action = New-ScheduledTaskAction -Execute "PowerShell.exe" `
    -Argument "-NoProfile -ExecutionPolicy Bypass -File `"$monitorScript`" -RunOnce -RestartIfUnhealthy -Verbose"

# Create trigger (repeat every X minutes)
$trigger = New-ScheduledTaskTrigger -Once -At (Get-Date) -RepetitionInterval (New-TimeSpan -Minutes $IntervalMinutes)

# Task settings
$settings = New-ScheduledTaskSettingsSet `
    -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries `
    -StartWhenAvailable `
    -RunOnlyIfNetworkAvailable `
    -ExecutionTimeLimit (New-TimeSpan -Minutes 2)

# Principal (run as SYSTEM or current user)
$principal = New-ScheduledTaskPrincipal -UserId "SYSTEM" -LogonType ServiceAccount -RunLevel Highest

# Register the task
Register-ScheduledTask `
    -TaskName $TaskName `
    -Action $action `
    -Trigger $trigger `
    -Settings $settings `
    -Principal $principal `
    -Description "Monitors Dark Web Monitor services and restarts them if unhealthy"

Write-Host "✓ Scheduled task created successfully!" -ForegroundColor Green
Write-Host ""
Write-Host "Task Details:" -ForegroundColor Cyan
Write-Host "  Name: $TaskName"
Write-Host "  Interval: Every $IntervalMinutes minutes"
Write-Host "  Script: $monitorScript"
Write-Host "  Action: Check health and restart if needed"
Write-Host ""
Write-Host "Manage the task:" -ForegroundColor Cyan
Write-Host "  View:   Get-ScheduledTask -TaskName '$TaskName'"
Write-Host "  Run:    Start-ScheduledTask -TaskName '$TaskName'"
Write-Host "  Stop:   Stop-ScheduledTask -TaskName '$TaskName'"
Write-Host "  Remove: Unregister-ScheduledTask -TaskName '$TaskName'"
Write-Host ""
Write-Host "View task history in Task Scheduler (taskschd.msc)" -ForegroundColor Yellow
