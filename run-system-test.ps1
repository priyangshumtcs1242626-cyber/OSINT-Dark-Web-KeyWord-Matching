# Run Comprehensive System Test
# This script ensures environment is set up correctly before running tests

$ErrorActionPreference = "Continue"

Write-Host "`n=== Dark Web Intelligence System - Test Runner ===" -ForegroundColor Cyan
Write-Host "Starting comprehensive system test...`n" -ForegroundColor Yellow

# 1. Activate venv
Write-Host "[1/4] Activating Python virtual environment..." -ForegroundColor Green
cd "d:\Dark Web"
& .\venv\Scripts\Activate.ps1

# 2. Set encryption key
Write-Host "[2/4] Setting URL_ENCRYPTION_KEY..." -ForegroundColor Green
$env:URL_ENCRYPTION_KEY = "uKksV-_PZRgN6ZQJ8s-_xpk65yzYPVBHZFiRojDS9PY="

# 3. Verify .env exists
Write-Host "[3/4] Verifying .env file..." -ForegroundColor Green
if (-Not (Test-Path ".env")) {
    Write-Host "❌ ERROR: .env file not found in D:\Dark Web\" -ForegroundColor Red
    Write-Host "   Please create .env file with required settings" -ForegroundColor Red
    exit 1
}
Write-Host "   ✓ .env file found" -ForegroundColor Gray

# 4. Run test script
Write-Host "[4/4] Running comprehensive test suite..." -ForegroundColor Green
Write-Host ""

& .\venv\Scripts\python.exe scripts\comprehensive_system_test.py

# Show exit code
$exitCode = $LASTEXITCODE
Write-Host ""
if ($exitCode -eq 0) {
    Write-Host "✅ Test script completed successfully!" -ForegroundColor Green
} else {
    Write-Host "⚠️  Test script completed with warnings/errors (exit code: $exitCode)" -ForegroundColor Yellow
}

Write-Host "`nPress any key to continue..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
