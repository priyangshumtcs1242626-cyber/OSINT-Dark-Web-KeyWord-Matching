# Quick Install Script - Simplified Installation
# For users who already have some components installed

param(
    [switch]$DockerOnly,
    [switch]$PackagesOnly,
    [switch]$Help
)

$ErrorActionPreference = "Stop"

function Write-Step($Message) {
    Write-Host "`n> $Message" -ForegroundColor Cyan
}

function Write-OK($Message) {
    Write-Host "  [OK] $Message" -ForegroundColor Green
}

function Write-Fail($Message) {
    Write-Host "  [FAIL] $Message" -ForegroundColor Red
}

if ($Help) {
    $helpText = @'
Quick Install Script
===================

Usage:
  .\quick-install.ps1              Full quick setup
  .\quick-install.ps1 -DockerOnly  Only setup Docker services
  .\quick-install.ps1 -PackagesOnly Only install Python packages

This script assumes you have already installed:
  - Python 3.12+
  - PostgreSQL 15+
  - Redis/Memurai
  - Tor
  - Docker Desktop (for -DockerOnly)

'@
    Write-Host $helpText
    exit 0
}

$banner = @'
================================================================
   Dark Web Intelligence - Quick Install
================================================================
'@
Write-Host $banner -ForegroundColor Magenta

# Change to project directory
Set-Location "D:\Dark Web"

if ($DockerOnly) {
    Write-Step "Docker-only setup"
    
    # Check Docker
    try {
        docker --version | Out-Null
        Write-OK "Docker is installed"
    }
    catch {
        Write-Fail "Docker is not installed. Please install Docker Desktop first."
        exit 1
    }
    
    # Copy env file
    if (-not (Test-Path ".env")) {
        Write-Step "Creating .env file"
        Copy-Item ".env.example" ".env"
        Write-OK ".env file created"
        Write-Host "  ⚠ Please edit .env and configure your settings" -ForegroundColor Yellow
        Read-Host "Press Enter when done"
    }
    
    # Build and start
    Write-Step "Building Docker images"
    docker-compose build
    
    Write-Step "Starting all services"
    docker-compose up -d
    
    Write-Step "Waiting for services to start"
    Start-Sleep -Seconds 10
    
    Write-Step "Checking service status"
    docker-compose ps
    
    Write-Host "`n✓ Docker services are running!" -ForegroundColor Green
    Write-Host "`nAccess points:" -ForegroundColor Cyan
    Write-Host "  API Docs:  http://localhost:8000/docs" -ForegroundColor White
    Write-Host "  Health:    http://localhost:8000/health" -ForegroundColor White
    Write-Host "  Flower:    http://localhost:5555" -ForegroundColor White
    Write-Host "  MinIO:     http://localhost:9001" -ForegroundColor White
    
    exit 0
}

if ($PackagesOnly) {
    Write-Step "Python packages installation only"
    
    # Check Python
    try {
        python --version
        Write-OK "Python is installed"
    }
    catch {
        Write-Fail "Python is not installed"
        exit 1
    }
    
    # Create venv if not exists
    if (-not (Test-Path "venv")) {
        Write-Step "Creating virtual environment"
        python -m venv venv
        Write-OK "Virtual environment created"
    }
    
    # Activate venv
    Write-Step "Activating virtual environment"
    & ".\venv\Scripts\Activate.ps1"
    
    # Upgrade pip
    Write-Step "Upgrading pip"
    python -m pip install --upgrade pip setuptools wheel
    
    # Install requirements
    Write-Step "Installing Python packages (this may take 10-15 minutes)"
    pip install -r requirements.txt
    
    Write-OK "All packages installed"
    
    exit 0
}

# Full quick install
Write-Step "Starting quick installation"

# 1. Check prerequisites
Write-Step "Checking prerequisites"

$missing = @()

try { python --version | Out-Null } 
catch { $missing += "Python 3.12+" }

try { 
    $pgService = Get-Service "postgresql*" -ErrorAction Stop
    if ($pgService.Status -ne "Running") { $missing += "PostgreSQL (not running)" }
}
catch { $missing += "PostgreSQL" }

try { 
    $redisService = Get-Service "Memurai" -ErrorAction SilentlyContinue
    if (-not $redisService) {
        # Check if Redis port is accessible (Docker or WSL)
        $tcpClient = New-Object System.Net.Sockets.TcpClient
        try {
            $tcpClient.Connect("localhost", 6379)
            $tcpClient.Close()
        }
        catch {
            $missing += "Redis/Memurai"
        }
    }
}
catch { }

if ($missing.Count -gt 0) {
    Write-Fail "Missing prerequisites:"
    $missing | ForEach-Object { Write-Host "    - $_" -ForegroundColor Yellow }
    Write-Host "`nPlease run: .\install.ps1 for full installation" -ForegroundColor Yellow
    exit 1
}

Write-OK "All prerequisites found"

# 2. Setup virtual environment
if (-not (Test-Path "venv")) {
    Write-Step "Creating virtual environment"
    python -m venv venv
    Write-OK "Virtual environment created"
}

Write-Step "Activating virtual environment"
& ".\venv\Scripts\Activate.ps1"

# 3. Install Python packages
Write-Step "Installing Python packages"
python -m pip install --upgrade pip setuptools wheel --quiet
pip install -r requirements.txt --quiet

if ($LASTEXITCODE -eq 0) {
    Write-OK "Python packages installed"
}
else {
    Write-Fail "Some packages failed to install"
    Write-Host "Try manually: pip install -r requirements.txt" -ForegroundColor Yellow
}

# 4. Setup environment file
if (-not (Test-Path ".env")) {
    Write-Step "Creating .env file"
    Copy-Item ".env.example" ".env"
    
    # Generate keys
    $secret = python -c "import secrets; print(secrets.token_urlsafe(32))"
    $jwt = python -c "import secrets; print(secrets.token_urlsafe(32))"
    $enc = python -c "import secrets; print(secrets.token_urlsafe(32))"
    
    Write-OK ".env file created"
    Write-Host "`n  Generated keys (add to .env):" -ForegroundColor Yellow
    Write-Host "  SECRET_KEY=$secret" -ForegroundColor Cyan
    Write-Host "  JWT_SECRET_KEY=$jwt" -ForegroundColor Cyan
    Write-Host "  DATA_ENCRYPTION_KEY=$enc" -ForegroundColor Cyan
    
    Write-Host "`n  ⚠ Press Enter after configuring .env file..." -ForegroundColor Yellow
    Read-Host
}

# 5. Create directories
Write-Step "Creating directories"
@("logs", "models", "evidence") | ForEach-Object {
    New-Item -ItemType Directory -Path $_ -Force | Out-Null
}
Write-OK "Directories created"

# 6. Initialize database
Write-Step "Initializing database"
try {
    python scripts\init_db.py
    Write-OK "Database initialized (admin/Admin@123456)"
}
catch {
    Write-Fail "Database initialization failed"
    Write-Host "  Check your .env DATABASE_URL setting" -ForegroundColor Yellow
}

# 7. Download models
Write-Step "Downloading NLP models (~500MB, may take 5-10 min)"
try {
    python scripts\download_models.py
    Write-OK "Models downloaded"
}
catch {
    Write-Fail "Model download failed"
    Write-Host "  You can download later: python scripts\download_models.py" -ForegroundColor Yellow
}

# 8. Test services
Write-Step "Testing services"

# Test database
try {
    $dbTest = @'
from backend.database import SessionLocal
db = SessionLocal()
result = db.execute('SELECT COUNT(*) FROM users').fetchone()
print(f'Database OK: {result[0]} users')
db.close()
'@
    python -c $dbTest
    Write-OK "Database connection successful"
}
catch {
    Write-Fail "Database connection failed"
}

# Test Redis
try {
    $redisTest = @'
from backend.utils.redis_client import RedisClient
redis = RedisClient()
redis.ping()
print('Redis OK')
'@
    python -c $redisTest
    Write-OK "Redis connection successful"
}
catch {
    Write-Fail "Redis connection failed"
}

# Summary
$summary = @'

================================================================
   Installation Complete!
================================================================

Next steps:

1. Start the application:

   Option A - Docker Compose (recommended):
     docker-compose up -d
     docker-compose logs -f backend

   Option B - Manual start:
     Terminal 1: uvicorn backend.main:app --reload
     Terminal 2: celery -A backend.crawler.tasks worker -Q crawler_queue --pool=solo
     Terminal 3: celery -A backend.nlp.tasks worker -Q nlp_queue --pool=solo
     Terminal 4: celery -A backend.crawler.tasks beat

2. Access the application:
   - API Docs:    http://localhost:8000/docs
   - Health:      http://localhost:8000/health
   - Flower:      http://localhost:5555

3. Default login:
   - Username: admin
   - Password: Admin@123456
   WARNING: CHANGE THIS PASSWORD IMMEDIATELY!

4. Read the guides:
   - USAGE_GUIDE.md - How to use the system
   - DEPLOYMENT_CHECKLIST.md - Production setup
   - TROUBLESHOOTING.md - Common issues

================================================================

'@
Write-Host $summary -ForegroundColor Green
