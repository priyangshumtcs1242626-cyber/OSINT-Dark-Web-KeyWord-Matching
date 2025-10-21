# Installation Verification Script
# Tests all components and services

param(
    [switch]$Detailed,
    [switch]$FixIssues
)

$ErrorActionPreference = "Continue"

function Write-Check($Message) {
    Write-Host "  > $Message" -NoNewline
}

function Write-Pass {
    Write-Host " [OK]" -ForegroundColor Green
}

function Write-Fail($Details = "") {
    Write-Host " [FAIL]" -ForegroundColor Red
    if ($Details) {
        Write-Host "    $Details" -ForegroundColor Yellow
    }
}

function Write-Warn($Details = "") {
    Write-Host " [WARN]" -ForegroundColor Yellow
    if ($Details) {
        Write-Host "    $Details" -ForegroundColor Gray
    }
}

function Test-PythonPackage($PackageName) {
    try {
        python -c "import $PackageName" 2>$null
        return $?
    }
    catch {
        return $false
    }
}

# Helper: run a Python script safely by writing to a temp file and executing the venv/python
function Run-PythonScript([string]$script) {
    $venvPython = if (Test-Path ".\venv\Scripts\python.exe") { Join-Path -Path (Get-Location) -ChildPath "venv\Scripts\python.exe" } else { "python" }
    $tmp = [System.IO.Path]::Combine([System.IO.Path]::GetTempPath(), ([System.Guid]::NewGuid().ToString() + ".py"))
    $script | Out-File -FilePath $tmp -Encoding UTF8
    try {
        $res = & $venvPython $tmp 2>&1
    }
    catch {
        $res = $_ | Out-String
    }
    Remove-Item $tmp -ErrorAction SilentlyContinue
    return $res
}

$banner = @"
================================================================
   Installation Verification
================================================================
"@
Write-Host $banner -ForegroundColor Cyan

# Change to project directory
Set-Location "D:\Dark Web"

Write-Host "`n━━━ System Prerequisites ━━━" -ForegroundColor Magenta

# Python
Write-Check "Python 3.12+"
try {
    $version = python --version 2>&1
    if ($version -match "Python 3\.1[2-9]" -or $version -match "Python 3\.[2-9][0-9]") {
        Write-Pass
        if ($Detailed) { Write-Host "    Version: $version" -ForegroundColor Gray }
    }
    else {
        Write-Fail "Version too old: $version"
    }
}
catch {
    Write-Fail "Not found"
}

# PostgreSQL
Write-Check "PostgreSQL Service"
try {
    $pgService = Get-Service -Name "postgresql*" -ErrorAction Stop
    if ($pgService.Status -eq "Running") {
        Write-Pass
        if ($Detailed) { Write-Host "    Service: $($pgService.Name)" -ForegroundColor Gray }
    }
    else {
        Write-Fail "Not running"
        if ($FixIssues) {
            Write-Host "    Attempting to start..." -ForegroundColor Yellow
            Start-Service $pgService.Name
        }
    }
}
catch {
    Write-Fail "Not installed"
}

# PostgreSQL Port
Write-Check "PostgreSQL Port (5432)"
try {
    $tcpClient = New-Object System.Net.Sockets.TcpClient
    $tcpClient.Connect("localhost", 5432)
    $tcpClient.Close()
    Write-Pass
}
catch {
    Write-Fail "Port not accessible"
}

# Redis
Write-Check "Redis/Memurai Service"
try {
    $redisService = Get-Service -Name "Memurai" -ErrorAction SilentlyContinue
    if ($redisService -and $redisService.Status -eq "Running") {
        Write-Pass
        if ($Detailed) { Write-Host "    Service: Memurai" -ForegroundColor Gray }
    }
    else {
        # Try Redis port
        $tcpClient = New-Object System.Net.Sockets.TcpClient
        try {
            $tcpClient.Connect("localhost", 6379)
            $tcpClient.Close()
            Write-Pass
            if ($Detailed) { Write-Host "    Via Docker/WSL" -ForegroundColor Gray }
        }
        catch {
            Write-Fail "Not accessible"
        }
    }
}
catch {
    Write-Fail "Service not found"
}

# Tor
Write-Check "Tor Service"
try {
    $torService = Get-Service -Name "tor" -ErrorAction SilentlyContinue
    if ($torService -and $torService.Status -eq "Running") {
        Write-Pass
        if ($Detailed) {
            # Test Tor connection
            try {
                $response = curl.exe --socks5-hostname 127.0.0.1:9050 -s https://check.torproject.org/api/ip 2>$null
                $json = $response | ConvertFrom-Json
                if ($json.IsTor -eq $true) {
                    Write-Host "    Tor circuit working, IP: $($json.IP)" -ForegroundColor Gray
                }
            }
            catch { }
        }
    }
    else {
        Write-Warn "Not running (can use Tor Browser)"
    }
}
catch {
    Write-Warn "Not installed (optional)"
}

# MinIO
Write-Check "MinIO Service"
try {
    $minioService = Get-Service -Name "MinIO" -ErrorAction SilentlyContinue
    if ($minioService -and $minioService.Status -eq "Running") {
        Write-Pass
    }
    else {
        # Try MinIO port
        try {
            $response = Invoke-WebRequest -Uri "http://localhost:9000/minio/health/live" -TimeoutSec 2 -ErrorAction Stop
            Write-Pass
            if ($Detailed) { Write-Host "    Via Docker" -ForegroundColor Gray }
        }
        catch {
            Write-Warn "Not running (can use Docker)"
        }
    }
}
catch {
    Write-Warn "Not installed (optional)"
}

# Geckodriver
Write-Check "Geckodriver"
try {
    $version = geckodriver --version 2>&1 | Select-Object -First 1
    Write-Pass
    if ($Detailed) { Write-Host "    $version" -ForegroundColor Gray }
}
catch {
    Write-Fail "Not found in PATH"
}

# Firefox
Write-Check "Firefox Browser"
try {
    $version = firefox --version 2>&1
    Write-Pass
    if ($Detailed) { Write-Host "    $version" -ForegroundColor Gray }
}
catch {
    Write-Fail "Not installed"
}

# Docker
Write-Check "Docker Engine"
try {
    $version = docker --version 2>&1
    Write-Pass
    if ($Detailed) { Write-Host "    $version" -ForegroundColor Gray }
}
catch {
    Write-Warn "Not installed (optional)"
}

Write-Host "`n━━━ Python Environment ━━━" -ForegroundColor Magenta

# Virtual Environment
Write-Check "Virtual Environment"
if (Test-Path "venv\Scripts\python.exe") {
    Write-Pass
    if ($Detailed) {
        $venvPython = & ".\venv\Scripts\python.exe" --version 2>&1
        Write-Host "    $venvPython" -ForegroundColor Gray
    }
}
else {
    Write-Fail "Not created"
    if ($FixIssues) {
        Write-Host "    Creating virtual environment..." -ForegroundColor Yellow
        python -m venv venv
    }
}

# Critical Python packages
$criticalPackages = @(
    @{Name="fastapi"; Display="FastAPI"},
    @{Name="uvicorn"; Display="Uvicorn"},
    @{Name="celery"; Display="Celery"},
    @{Name="sqlalchemy"; Display="SQLAlchemy"},
    @{Name="selenium"; Display="Selenium"},
    @{Name="transformers"; Display="Transformers"},
    @{Name="stem"; Display="Stem (Tor)"},
    @{Name="pyahocorasick"; Display="Aho-Corasick"},
    @{Name="redis"; Display="Redis"},
    @{Name="psycopg2"; Display="PostgreSQL Driver"}
)

foreach ($pkg in $criticalPackages) {
    Write-Check "$($pkg.Display)"
    if (Test-Path "venv\Scripts\python.exe") {
        try {
            & ".\venv\Scripts\python.exe" -c "import $($pkg.Name)" 2>$null
            if ($?) {
                Write-Pass
                if ($Detailed) {
                    $ver = & ".\venv\Scripts\pip.exe" show $($pkg.Name) 2>$null | Select-String "Version:"
                    if ($ver) {
                        Write-Host "    $ver" -ForegroundColor Gray
                    }
                }
            }
            else {
                Write-Fail "Import failed"
            }
        }
        catch {
            Write-Fail "Not installed"
        }
    }
    else {
        Write-Fail "No venv"
    }
}

Write-Host ""
Write-Host "━━━ Project Configuration ━━━" -ForegroundColor Magenta

# .env file
Write-Check ".env Configuration"
if (Test-Path ".env") {
    Write-Pass
    if ($Detailed) {
        $envContent = Get-Content ".env" -Raw
        
        # Check critical variables
        $critical = @("SECRET_KEY", "JWT_SECRET_KEY", "DATABASE_URL")
        foreach ($var in $critical) {
            if ($envContent -match "$var=.+") {
                Write-Host "    ✓ $var set" -ForegroundColor Gray
            }
            else {
                Write-Host "    ✗ $var missing" -ForegroundColor Yellow
            }
        }
    }
}
else {
    Write-Fail "Not found"
    if ($FixIssues) {
        Write-Host "    Creating from template..." -ForegroundColor Yellow
        Copy-Item ".env.example" ".env"
    }
}

# Required directories
$dirs = @("logs", "models", "evidence")
foreach ($dir in $dirs) {
    Write-Check "Directory: $dir"
    if (Test-Path $dir) {
        Write-Pass
    }
    else {
        Write-Fail "Missing"
        if ($FixIssues) {
            New-Item -ItemType Directory -Path $dir -Force | Out-Null
            Write-Host "    Created" -ForegroundColor Green
        }
    }
}

Write-Host "`n━━━ Database ━━━" -ForegroundColor Magenta

# Database connection
Write-Check "Database Connection"
if (Test-Path "venv\Scripts\python.exe") {
    try {
    $testScript = @"
from backend.database import SessionLocal
db = SessionLocal()
result = db.execute('SELECT 1').fetchone()
db.close()
print('OK')
"@
    $result = Run-PythonScript $testScript
        if ($result -match "OK") {
            Write-Pass
        }
        else {
            Write-Fail "Connection failed"
            if ($Detailed) { Write-Host "    $result" -ForegroundColor Gray }
        }
    }
    catch {
        Write-Fail "Error: $_"
    }
}
else {
    Write-Fail "No venv"
}

# Database tables
Write-Check "Database Tables"
if (Test-Path "venv\Scripts\python.exe") {
    try {
    $testScript = @"
from backend.database import SessionLocal, engine
from sqlalchemy import inspect
db = SessionLocal()
inspector = inspect(engine)
tables = inspector.get_table_names()
print(f'{len(tables)} tables')
db.close()
"@
    $result = Run-PythonScript $testScript
        if ($result -match "\d+ tables") {
            Write-Pass
            if ($Detailed) { Write-Host "    $result" -ForegroundColor Gray }
        }
        else {
            Write-Fail "No tables found"
            Write-Host "    Run: python scripts\init_db.py" -ForegroundColor Yellow
        }
    }
    catch {
        Write-Fail "Error"
    }
}

# Admin user
Write-Check "Admin User"
if (Test-Path "venv\Scripts\python.exe") {
    try {
        $testScript = @"
from backend.database import SessionLocal
from backend.models import User
db = SessionLocal()
admin = db.query(User).filter(User.username == 'admin').first()
if admin:
    print('EXISTS')
else:
    print('NOT_FOUND')
db.close()
"@
    $result = Run-PythonScript $testScript
        if ($result -match "EXISTS") {
            Write-Pass
        }
        else {
            Write-Fail "Not found"
            Write-Host "    Run: python scripts\init_db.py" -ForegroundColor Yellow
        }
    }
    catch {
        Write-Fail "Error"
    }
}

Write-Host ""
Write-Host "━━━ NLP Models ━━━" -ForegroundColor Magenta

# Models directory
Write-Check "Model Files"
if (Test-Path "models\cyberbert") {
    $files = Get-ChildItem "models\cyberbert" -Recurse -File
    if ($files.Count -gt 0) {
        Write-Pass
        if ($Detailed) {
            Write-Host "    $($files.Count) files" -ForegroundColor Gray
            $totalSize = ($files | Measure-Object -Property Length -Sum).Sum / 1MB
            Write-Host "    Total size: $([math]::Round($totalSize, 2)) MB" -ForegroundColor Gray
        }
    }
    else {
        Write-Fail "Directory empty"
        Write-Host "    Run: python scripts\download_models.py" -ForegroundColor Yellow
    }
}
else {
    Write-Fail "Not found"
    Write-Host "    Run: python scripts\download_models.py" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "━━━ Service Connectivity ━━━" -ForegroundColor Magenta

# Redis connectivity
Write-Check "Redis Connection"
if (Test-Path "venv\Scripts\python.exe") {
    try {
    $testScript = @"
from backend.utils.redis_client import RedisClient
redis = RedisClient()
redis.ping()
print('OK')
"@
    $result = Run-PythonScript $testScript
        if ($result -match "OK") {
            Write-Pass
        }
        else {
            Write-Fail "Connection failed"
        }
    }
    catch {
        Write-Fail "Error"
    }
}

# Tor connectivity
Write-Check "Tor Connection"
if (Test-Path "venv\Scripts\python.exe") {
    try {
    $testScript = @"
from backend.tor.controller import get_tor_controller
controller = get_tor_controller()
result = controller.check_tor_connection()
print('OK' if result else 'FAIL')
"@
    $result = Run-PythonScript $testScript
        if ($result -match "OK") {
            Write-Pass
        }
        else {
            Write-Warn "Not connected (check Tor service)"
        }
    }
    catch {
        Write-Warn "Error"
    }
}

# MinIO connectivity
Write-Check "MinIO/S3 Connection"
if (Test-Path "venv\Scripts\python.exe") {
    try {
    $testScript = @"
from backend.storage.object_store import get_storage
storage = get_storage()
storage.initialize()
print('OK')
"@
    $result = Run-PythonScript $testScript
        if ($result -match "OK") {
            Write-Pass
        }
        else {
            Write-Warn "Connection failed (optional)"
        }
    }
    catch {
        Write-Warn "Error (optional)"
    }
}

Write-Host ""
Write-Host "━━━ Summary ━━━" -ForegroundColor Magenta

Write-Host ""
Write-Host "Verification complete!" -ForegroundColor Green
Write-Host ""

Write-Host "Quick commands:" -ForegroundColor Cyan
Write-Host "  Test API:     Invoke-WebRequest http://localhost:8000/health" -ForegroundColor Gray
Write-Host "  Start app:    uvicorn backend.main:app --reload" -ForegroundColor Gray
Write-Host "  Start Docker: docker-compose up -d" -ForegroundColor Gray
Write-Host "  View logs:    Get-Content logs\darkweb_intel.log -Tail 50" -ForegroundColor Gray
Write-Host ""

if ($FixIssues) {
    Write-Host "Issues were automatically fixed where possible." -ForegroundColor Yellow
    Write-Host "Re-run verification to confirm: .\verify-install.ps1" -ForegroundColor Yellow
}
