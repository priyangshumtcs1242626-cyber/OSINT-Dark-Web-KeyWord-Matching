# Complete Installation Guide
## Dark Web Intelligence & Monitoring System

This guide provides step-by-step instructions for installing every requirement on Windows 10/11.

---

## Table of Contents

1. [System Requirements](#system-requirements)
2. [Python Installation](#python-installation)
3. [PostgreSQL Installation](#postgresql-installation)
4. [Redis Installation](#redis-installation)
5. [Tor Installation](#tor-installation)
6. [MinIO Installation](#minio-installation)
7. [Geckodriver Installation](#geckodriver-installation)
8. [Docker Desktop Installation](#docker-desktop-installation)
9. [Python Package Installation](#python-package-installation)
10. [Project Setup](#project-setup)
11. [Verification](#verification)
12. [Troubleshooting](#troubleshooting)

---

## System Requirements

### Hardware
- **CPU**: 4+ cores (8+ recommended)
- **RAM**: 8GB minimum (16GB+ recommended)
- **Storage**: 50GB free space (SSD recommended)
- **Network**: Stable internet connection

### Software
- **OS**: Windows 10 (build 1903+) or Windows 11
- **PowerShell**: 5.1+ (comes with Windows)
- **Administrator Access**: Required for installations

### Ports Required
- 8000 - FastAPI backend
- 5432 - PostgreSQL
- 6379 - Redis
- 9000 - MinIO API
- 9001 - MinIO Console
- 9050 - Tor SOCKS proxy
- 9051 - Tor control port
- 5555 - Flower (Celery monitor)

---

## 1. Python Installation

### Download Python 3.12

1. Visit: https://www.python.org/downloads/
2. Download: **Python 3.12.x** (latest stable)
3. Run installer: `python-3.12.x-amd64.exe`

### Installation Steps

```powershell
# 1. Run installer as Administrator
# 2. CHECK these boxes:
#    ✓ Add python.exe to PATH
#    ✓ Install for all users
# 3. Click "Customize installation"
# 4. Optional Features - check all:
#    ✓ Documentation
#    ✓ pip
#    ✓ tcl/tk and IDLE
#    ✓ Python test suite
#    ✓ py launcher for all users
# 5. Advanced Options:
#    ✓ Install for all users
#    ✓ Associate files with Python
#    ✓ Create shortcuts for installed applications
#    ✓ Add Python to environment variables
#    ✓ Precompile standard library
#    Install Location: C:\Program Files\Python312
# 6. Click "Install"
```

### Verify Installation

```powershell
# Open new PowerShell window (to refresh PATH)
python --version
# Expected: Python 3.12.x

pip --version
# Expected: pip 24.x from C:\Program Files\Python312\...

# Upgrade pip
python -m pip install --upgrade pip
```

### Install Visual C++ Build Tools (Required for some packages)

1. Download: https://visualstudio.microsoft.com/visual-cpp-build-tools/
2. Run: `vs_BuildTools.exe`
3. Select: "Desktop development with C++"
4. Install (requires ~6GB)

**Alternative (lighter):**
```powershell
# Install using winget
winget install Microsoft.VisualStudio.2022.BuildTools
```

---

## 2. PostgreSQL Installation

### Download PostgreSQL 15

1. Visit: https://www.postgresql.org/download/windows/
2. Download: **PostgreSQL 15.x** installer from EDB
3. Run: `postgresql-15.x-windows-x64.exe`

### Installation Steps

```powershell
# 1. Run installer as Administrator
# 2. Installation Directory: C:\Program Files\PostgreSQL\15
# 3. Select Components:
#    ✓ PostgreSQL Server
#    ✓ pgAdmin 4 (GUI tool)
#    ✓ Stack Builder (optional)
#    ✓ Command Line Tools
# 4. Data Directory: C:\Program Files\PostgreSQL\15\data
# 5. Password: Enter a STRONG password (remember this!)
#    Example: Postgres@123456
# 6. Port: 5432 (default)
# 7. Locale: Default (English, United States)
# 8. Click "Next" and "Finish"
```

### Configure PostgreSQL

```powershell
# Add PostgreSQL to PATH
$env:Path += ";C:\Program Files\PostgreSQL\15\bin"
[Environment]::SetEnvironmentVariable("Path", $env:Path, [EnvironmentVariableTarget]::Machine)

# Test connection
psql --version
# Expected: psql (PostgreSQL) 15.x
```

### Create Database and User

```powershell
# Open psql as postgres user
psql -U postgres

# Inside psql prompt:
```

```sql
-- Create user
CREATE USER darkweb_user WITH PASSWORD 'YourSecurePassword123!';

-- Create database
CREATE DATABASE darkweb_intel OWNER darkweb_user;

-- Grant privileges
GRANT ALL PRIVILEGES ON DATABASE darkweb_intel TO darkweb_user;

-- Enable extensions (connect to database first)
\c darkweb_intel

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

-- Exit
\q
```

### Test Database Connection

```powershell
# Test connection with new user
psql -U darkweb_user -d darkweb_intel -h localhost

# Should connect successfully
# Exit with: \q
```

### Configure pg_hba.conf for Local Access

```powershell
# Edit: C:\Program Files\PostgreSQL\15\data\pg_hba.conf
notepad "C:\Program Files\PostgreSQL\15\data\pg_hba.conf"

# Find the line:
# IPv4 local connections:
# host    all             all             127.0.0.1/32            scram-sha-256

# Should already be set correctly for local access
# Save and close

# Restart PostgreSQL service
Restart-Service postgresql-x64-15
```

---

## 3. Redis Installation

### Option 1: Memurai (Recommended for Windows)

Memurai is a Redis-compatible server optimized for Windows.

```powershell
# Download from: https://www.memurai.com/get-memurai
# Or use winget:
winget install Memurai.Memurai

# Memurai installs as a Windows service and starts automatically
```

### Verify Memurai Installation

```powershell
# Check service status
Get-Service Memurai

# Should show: Running

# Test connection (requires redis-cli)
# Download redis-cli.exe from: https://github.com/microsoftarchive/redis/releases
# Or use Memurai CLI:
& "C:\Program Files\Memurai\memurai-cli.exe" ping
# Expected: PONG
```

### Option 2: Redis via WSL2

If you prefer official Redis:

```powershell
# Install WSL2
wsl --install

# Restart computer

# Install Ubuntu
wsl --install -d Ubuntu-22.04

# Inside WSL2 terminal:
sudo apt update
sudo apt install redis-server -y

# Start Redis
sudo service redis-server start

# Test
redis-cli ping
# Expected: PONG
```

### Option 3: Redis via Docker

```powershell
# Requires Docker Desktop (see section 8)
docker run -d --name redis -p 6379:6379 redis:7-alpine

# Test
docker exec redis redis-cli ping
# Expected: PONG
```

---

## 4. Tor Installation

### Download Tor Expert Bundle

1. Visit: https://www.torproject.org/download/tor/
2. Download: **Expert Bundle for Windows (x86_64)**
3. Extract to: `C:\Tor\`

### Installation Steps

```powershell
# Create Tor directory
New-Item -ItemType Directory -Path "C:\Tor" -Force

# Extract downloaded zip to C:\Tor\
# You should have: C:\Tor\tor.exe

# Create data directory
New-Item -ItemType Directory -Path "C:\Tor\Data" -Force

# Create configuration file
$torrcContent = @"
SocksPort 9050
ControlPort 9051
CookieAuthentication 1
DataDirectory C:\Tor\Data
Log notice file C:\Tor\Data\tor.log
"@

$torrcContent | Out-File -FilePath "C:\Tor\torrc" -Encoding ASCII
```

### Install Tor as Windows Service

```powershell
# Install service
& "C:\Tor\tor.exe" --service install -options -f "C:\Tor\torrc"

# Start service
Start-Service tor

# Verify service is running
Get-Service tor
# Should show: Running
```

### Test Tor Connection

```powershell
# Test via curl (requires curl, comes with Windows 10+)
curl --socks5-hostname 127.0.0.1:9050 https://check.torproject.org/api/ip

# Expected: JSON response with "IsTor": true
```

### Alternative: Tor Browser Bundle

If you prefer a simpler installation:

1. Download: https://www.torproject.org/download/
2. Install Tor Browser
3. Tor runs when browser is open
4. SOCKS proxy: 127.0.0.1:9150 (different port!)
5. Update `.env`: `TOR_SOCKS_PORT=9150`

---

## 5. MinIO Installation

### Download MinIO

```powershell
# Create MinIO directory
New-Item -ItemType Directory -Path "C:\MinIO" -Force
cd C:\MinIO

# Download MinIO server (Windows)
Invoke-WebRequest -Uri "https://dl.min.io/server/minio/release/windows-amd64/minio.exe" -OutFile "minio.exe"

# Create data directory
New-Item -ItemType Directory -Path "C:\MinIO\data" -Force
```

### Configure MinIO

```powershell
# Set environment variables for MinIO
$env:MINIO_ROOT_USER = "minioadmin"
$env:MINIO_ROOT_PASSWORD = "minioadmin123"

# Save to system environment (permanent)
[Environment]::SetEnvironmentVariable("MINIO_ROOT_USER", "minioadmin", [EnvironmentVariableTarget]::Machine)
[Environment]::SetEnvironmentVariable("MINIO_ROOT_PASSWORD", "minioadmin123", [EnvironmentVariableTarget]::Machine)
```

### Install MinIO as Windows Service

Create service script: `C:\MinIO\start-minio.bat`

```batch
@echo off
set MINIO_ROOT_USER=minioadmin
set MINIO_ROOT_PASSWORD=minioadmin123
C:\MinIO\minio.exe server C:\MinIO\data --console-address ":9001"
```

```powershell
# Using NSSM (Non-Sucking Service Manager) to create service
# Download NSSM from: https://nssm.cc/download
# Extract nssm.exe to C:\MinIO\

& "C:\MinIO\nssm.exe" install MinIO "C:\MinIO\start-minio.bat"
& "C:\MinIO\nssm.exe" set MinIO AppDirectory "C:\MinIO"

# Start service
Start-Service MinIO
```

### Test MinIO

```powershell
# Access MinIO Console
# Open browser: http://localhost:9001
# Login: minioadmin / minioadmin123

# Test API endpoint
Invoke-WebRequest -Uri "http://localhost:9000/minio/health/live"
# Expected: Status 200 OK
```

### Alternative: MinIO via Docker

```powershell
docker run -d `
  -p 9000:9000 `
  -p 9001:9001 `
  --name minio `
  -e "MINIO_ROOT_USER=minioadmin" `
  -e "MINIO_ROOT_PASSWORD=minioadmin123" `
  -v minio-data:/data `
  minio/minio server /data --console-address ":9001"
```

---

## 6. Geckodriver Installation

Geckodriver is required for Selenium to control Firefox.

### Download Geckodriver

```powershell
# Create directory for drivers
New-Item -ItemType Directory -Path "C:\WebDrivers" -Force

# Download latest geckodriver
# Visit: https://github.com/mozilla/geckodriver/releases
# Download: geckodriver-vX.XX.X-win64.zip

# Manual download or use PowerShell:
$geckodriverUrl = "https://github.com/mozilla/geckodriver/releases/download/v0.34.0/geckodriver-v0.34.0-win64.zip"
$zipPath = "$env:TEMP\geckodriver.zip"

Invoke-WebRequest -Uri $geckodriverUrl -OutFile $zipPath

# Extract
Expand-Archive -Path $zipPath -DestinationPath "C:\WebDrivers" -Force

# Clean up
Remove-Item $zipPath
```

### Add to PATH

```powershell
# Add to system PATH
$currentPath = [Environment]::GetEnvironmentVariable("Path", [EnvironmentVariableTarget]::Machine)
if ($currentPath -notlike "*C:\WebDrivers*") {
    $newPath = $currentPath + ";C:\WebDrivers"
    [Environment]::SetEnvironmentVariable("Path", $newPath, [EnvironmentVariableTarget]::Machine)
}

# Refresh PATH in current session
$env:Path += ";C:\WebDrivers"
```

### Install Firefox (if not installed)

```powershell
# Using winget
winget install Mozilla.Firefox

# Or download from: https://www.mozilla.org/firefox/
```

### Verify Installation

```powershell
# Check geckodriver
geckodriver --version
# Expected: geckodriver 0.34.0

# Check Firefox
firefox --version
# Expected: Mozilla Firefox 120.x
```

---

## 7. Docker Desktop Installation

### Download Docker Desktop

1. Visit: https://www.docker.com/products/docker-desktop
2. Download: **Docker Desktop for Windows**
3. Run: `Docker Desktop Installer.exe`

### Installation Steps

```powershell
# 1. Run installer as Administrator
# 2. Configuration:
#    ✓ Use WSL 2 instead of Hyper-V (recommended)
#    ✓ Add shortcut to desktop
# 3. Click "Ok" and wait for installation
# 4. Restart computer when prompted
```

### Post-Installation Setup

```powershell
# Start Docker Desktop from Start menu
# Wait for Docker Engine to start (whale icon in system tray)

# Verify installation
docker --version
# Expected: Docker version 24.x

docker-compose --version
# Expected: Docker Compose version v2.x

# Test Docker
docker run hello-world
# Expected: "Hello from Docker!" message
```

### Configure Docker Resources

1. Right-click Docker Desktop icon (system tray)
2. Settings → Resources
3. Configure:
   - **CPUs**: 4+ (50% of available)
   - **Memory**: 8GB+ (50% of available)
   - **Swap**: 2GB
   - **Disk image size**: 100GB+
4. Click "Apply & Restart"

---

## 8. Python Package Installation

### Create Virtual Environment (Recommended)

```powershell
# Navigate to project directory
cd "D:\Dark Web"

# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# If you get execution policy error:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
# Then try activating again
```

### Install Core Dependencies

```powershell
# Upgrade pip, setuptools, wheel
python -m pip install --upgrade pip setuptools wheel

# Install requirements
pip install -r requirements.txt

# This will take 10-15 minutes and install 60+ packages
```

### Common Installation Issues

#### Issue 1: Microsoft Visual C++ Required

```powershell
# Error: "error: Microsoft Visual C++ 14.0 or greater is required"

# Solution: Install Visual Studio Build Tools (see section 1)
```

#### Issue 2: Long Path Names

```powershell
# Error: "OSError: [Errno 22] Invalid argument"

# Solution: Enable long paths in Windows
# Run as Administrator:
New-ItemProperty -Path "HKLM:\SYSTEM\CurrentControlSet\Control\FileSystem" `
  -Name "LongPathsEnabled" -Value 1 -PropertyType DWORD -Force

# Or via Group Policy:
# gpedit.msc → Computer Configuration → Administrative Templates → 
# System → Filesystem → Enable Win32 long paths
```

#### Issue 3: SSL Certificate Errors

```powershell
# Error: "SSL: CERTIFICATE_VERIFY_FAILED"

# Solution: Update pip certificates
pip install --upgrade pip certifi

# Or use trusted host (not recommended for production):
pip install --trusted-host pypi.org --trusted-host files.pythonhosted.org -r requirements.txt
```

#### Issue 4: Specific Package Failures

**torch (PyTorch):**
```powershell
# If torch fails, install separately
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

**pyahocorasick:**
```powershell
# Requires C++ compiler
# Install Visual Studio Build Tools first
pip install pyahocorasick
```

**psycopg2:**
```powershell
# If psycopg2 fails, use binary version
pip uninstall psycopg2
pip install psycopg2-binary
```

### Verify Package Installation

```powershell
# Check installed packages
pip list

# Verify critical packages:
pip show fastapi celery selenium transformers stem pyahocorasick

# Test imports
python -c "import fastapi; print('FastAPI:', fastapi.__version__)"
python -c "import celery; print('Celery:', celery.__version__)"
python -c "import selenium; print('Selenium:', selenium.__version__)"
python -c "import transformers; print('Transformers:', transformers.__version__)"
python -c "import stem; print('Stem:', stem.__version__)"
```

---

## 9. Project Setup

### Configure Environment Variables

```powershell
# Copy example environment file
Copy-Item .env.example .env

# Edit .env file
notepad .env

# Update these critical values:
# - SECRET_KEY (generate random key)
# - JWT_SECRET_KEY (generate random key)
# - DATABASE_URL (use credentials from PostgreSQL setup)
# - REDIS_URL (default: redis://localhost:6379/0)
# - MINIO_ROOT_USER (default: minioadmin)
# - MINIO_ROOT_PASSWORD (default: minioadmin123)
```

### Generate Secret Keys

```powershell
# Generate random secret keys
python -c "import secrets; print('SECRET_KEY=' + secrets.token_urlsafe(32))"
python -c "import secrets; print('JWT_SECRET_KEY=' + secrets.token_urlsafe(32))"
python -c "import secrets; print('DATA_ENCRYPTION_KEY=' + secrets.token_urlsafe(32))"

# Copy these to .env file
```

### Initialize Database

```powershell
# Run database initialization script
python scripts\init_db.py

# Expected output:
# ✓ Database tables created successfully
# ✓ Admin user created: admin / Admin@123456
# ✓ PostgreSQL extensions enabled
```

### Download NLP Models

```powershell
# Download transformer models (~500MB)
python scripts\download_models.py

# This will download to: models\cyberbert\
# Wait for completion (5-10 minutes depending on connection)
```

### Create Required Directories

```powershell
# Create directories for logs and evidence
New-Item -ItemType Directory -Path "logs" -Force
New-Item -ItemType Directory -Path "models" -Force
New-Item -ItemType Directory -Path "evidence" -Force
```

---

## 10. Verification

### Check All Services

```powershell
# PostgreSQL
Get-Service postgresql-x64-15
# Status: Running

# Redis/Memurai
Get-Service Memurai  # or redis if using WSL
# Status: Running

# Tor
Get-Service tor
# Status: Running

# MinIO
Get-Service MinIO
# Status: Running
```

### Test Database Connection

```powershell
python -c @"
from backend.database import SessionLocal
db = SessionLocal()
result = db.execute('SELECT COUNT(*) FROM users').fetchone()
print(f'Users in database: {result[0]}')
db.close()
"@

# Expected: Users in database: 1
```

### Test Redis Connection

```powershell
python -c @"
from backend.utils.redis_client import RedisClient
redis = RedisClient()
redis.set('test', 'hello')
value = redis.get('test')
print(f'Redis test: {value}')
"@

# Expected: Redis test: hello
```

### Test Tor Connection

```powershell
python -c @"
from backend.tor.controller import get_tor_controller
controller = get_tor_controller()
is_connected = controller.check_tor_connection()
print(f'Tor connected: {is_connected}')
"@

# Expected: Tor connected: True
```

### Test MinIO Connection

```powershell
python -c @"
from backend.storage.object_store import get_storage
storage = get_storage()
storage.initialize()
print('MinIO connection successful')
"@

# Expected: MinIO connection successful
```

### Start Application

```powershell
# Start FastAPI server
uvicorn backend.main:app --reload

# In browser, open: http://localhost:8000/docs
# You should see Swagger API documentation
```

### Health Check

```powershell
# In another PowerShell window:
Invoke-WebRequest -Uri "http://localhost:8000/health" | Select-Object -ExpandProperty Content

# Expected JSON:
# {"status":"healthy","components":{"database":"healthy","redis":"healthy"}}
```

---

## 11. Starting All Services

### Option 1: Docker Compose (Recommended)

```powershell
# Build images
docker-compose build

# Start all services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f backend

# Stop all services
docker-compose down
```

### Option 2: Manual Start

**Terminal 1 - API Server:**
```powershell
cd "D:\Dark Web"
.\venv\Scripts\Activate.ps1
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

**Terminal 2 - Crawler Worker:**
```powershell
cd "D:\Dark Web"
.\venv\Scripts\Activate.ps1
celery -A backend.crawler.tasks worker --loglevel=info -Q crawler_queue --pool=solo --concurrency=5
```

**Terminal 3 - NLP Worker:**
```powershell
cd "D:\Dark Web"
.\venv\Scripts\Activate.ps1
celery -A backend.nlp.tasks worker --loglevel=info -Q nlp_queue --pool=solo --concurrency=3
```

**Terminal 4 - Celery Beat (Scheduler):**
```powershell
cd "D:\Dark Web"
.\venv\Scripts\Activate.ps1
celery -A backend.crawler.tasks beat --loglevel=info
```

**Terminal 5 - Flower (Optional Monitoring):**
```powershell
cd "D:\Dark Web"
.\venv\Scripts\Activate.ps1
celery -A backend.crawler.tasks flower --port=5555
```

---

## 12. Troubleshooting

### PostgreSQL Won't Start

```powershell
# Check logs
Get-Content "C:\Program Files\PostgreSQL\15\data\log\*" -Tail 50

# Common fix: Port conflict
netstat -ano | findstr :5432

# If port is in use, kill process or change PostgreSQL port
```

### Redis/Memurai Won't Start

```powershell
# Check logs
Get-EventLog -LogName Application -Source Memurai -Newest 10

# Restart service
Restart-Service Memurai
```

### Tor Won't Connect

```powershell
# Check Tor logs
Get-Content "C:\Tor\Data\tor.log" -Tail 50

# Restart Tor
Restart-Service tor

# Test manually
& "C:\Tor\tor.exe" -f "C:\Tor\torrc"
```

### MinIO Won't Start

```powershell
# Check if port 9000 is in use
netstat -ano | findstr :9000

# Restart MinIO
Restart-Service MinIO

# Or run manually to see errors
cd C:\MinIO
.\minio.exe server .\data --console-address ":9001"
```

### Python Package Import Errors

```powershell
# Verify virtual environment is activated
# You should see (venv) in prompt

# Reinstall problematic package
pip uninstall package_name
pip install package_name --no-cache-dir

# Check Python path
python -c "import sys; print('\n'.join(sys.path))"
```

### Geckodriver/Firefox Issues

```powershell
# Verify Firefox is installed
firefox --version

# Verify geckodriver in PATH
geckodriver --version

# If not found, add to PATH manually
$env:Path += ";C:\WebDrivers"
```

### Firewall Blocking Connections

```powershell
# Add firewall rules (run as Administrator)
New-NetFirewallRule -DisplayName "Dark Web Intel - API" -Direction Inbound -LocalPort 8000 -Protocol TCP -Action Allow
New-NetFirewallRule -DisplayName "Dark Web Intel - PostgreSQL" -Direction Inbound -LocalPort 5432 -Protocol TCP -Action Allow
New-NetFirewallRule -DisplayName "Dark Web Intel - Redis" -Direction Inbound -LocalPort 6379 -Protocol TCP -Action Allow
New-NetFirewallRule -DisplayName "Dark Web Intel - MinIO" -Direction Inbound -LocalPort 9000,9001 -Protocol TCP -Action Allow
```

### Docker Issues

```powershell
# Reset Docker
# Docker Desktop → Troubleshoot → Reset to factory defaults

# Clean up
docker system prune -a --volumes

# Restart Docker Desktop
Restart-Service com.docker.service
```

---

## Quick Installation Summary

For experienced users, here's the condensed version:

```powershell
# 1. Install prerequisites
winget install Python.Python.3.12
winget install PostgreSQL.PostgreSQL.15
winget install Memurai.Memurai
winget install Mozilla.Firefox
winget install Docker.DockerDesktop

# 2. Download and setup Tor, MinIO, Geckodriver manually

# 3. Create database
psql -U postgres -c "CREATE USER darkweb_user WITH PASSWORD 'YourPassword';"
psql -U postgres -c "CREATE DATABASE darkweb_intel OWNER darkweb_user;"

# 4. Setup project
cd "D:\Dark Web"
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 5. Configure and initialize
Copy-Item .env.example .env
# Edit .env with your settings
python scripts\init_db.py
python scripts\download_models.py

# 6. Start services
docker-compose up -d
```

---

## Next Steps

After successful installation:

1. **Read USAGE_GUIDE.md** - Learn how to use the system
2. **Read LEGAL_NOTICE.md** - Understand legal requirements
3. **Follow DEPLOYMENT_CHECKLIST.md** - Production deployment
4. **Access API docs** - http://localhost:8000/docs

---

## Support

For issues not covered here:

- Check **TROUBLESHOOTING.md**
- Review logs in `logs/` directory
- Check service logs (Event Viewer on Windows)
- Verify all environment variables in `.env`

---

**Installation Guide Version**: 1.0.0  
**Last Updated**: October 2025  
**Tested On**: Windows 10 (22H2), Windows 11 (23H2)
