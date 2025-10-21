# Scripts Directory

Utility scripts for system setup and maintenance.

---

## Python Scripts

### `quickstart.py`
Automated setup and verification script.

**Usage:**
```powershell
python scripts\quickstart.py
```

**Features:**
- Checks Python version and dependencies
- Verifies database connection
- Tests Redis connectivity  
- Validates Tor setup
- Checks NLP models
- Creates admin user
- Provides guided setup

### `init_db.py`
Database initialization and setup.

**Usage:**
```powershell
python scripts\init_db.py
```

**What it does:**
- Creates all database tables from models
- Sets up indexes and relationships
- Creates admin user: `admin` / `Admin@123456`
- Enables PostgreSQL extensions (uuid-ossp, pg_trgm)

**Prerequisites:**
- PostgreSQL running
- DATABASE_URL configured in .env

### `download_models.py`
NLP model downloader and optimizer.

**Usage:**
```powershell
python scripts\download_models.py
```

**Features:**
- Downloads transformer models (~500MB)
- Supports BERT, RoBERTa, DistilBERT
- Saves to `models/cyberbert/`
- Optional ONNX export for 3-5x speedup

**Models:**
- cyberbert (default)
- roberta-base
- distilbert-base-uncased

---

## PowerShell Scripts

### `install.ps1` - Full Automated Installation
Complete installation of all prerequisites and system setup.

**Usage:**
```powershell
# Run as Administrator
.\install.ps1

# Show help
.\install.ps1 -Help

# Skip components
.\install.ps1 -SkipPython -SkipPostgres

# Quick mode (no prompts)
.\install.ps1 -QuickMode
```

**Installs:**
- ✓ Python 3.12+
- ✓ PostgreSQL 15+
- ✓ Redis/Memurai
- ✓ Tor Expert Bundle
- ✓ MinIO object storage
- ✓ Geckodriver & Firefox
- ✓ Docker Desktop
- ✓ All Python packages

**Features:**
- Windows service registration
- PATH updates
- Virtual environment setup
- Comprehensive logging
- Automatic verification

### `quick-install.ps1` - Simplified Setup
Quick setup for users with prerequisites already installed.

**Usage:**
```powershell
# Full quick setup
.\quick-install.ps1

# Docker setup only
.\quick-install.ps1 -DockerOnly

# Python packages only
.\quick-install.ps1 -PackagesOnly
```

**Does:**
- ✓ Verifies prerequisites
- ✓ Creates virtual environment
- ✓ Installs Python packages
- ✓ Generates secret keys
- ✓ Initializes database
- ✓ Downloads models
- ✓ Runs tests

### `verify-install.ps1` - Installation Verification
Comprehensive system verification and diagnostics.

**Usage:**
```powershell
# Basic check
.\verify-install.ps1

# Detailed output
.\verify-install.ps1 -Detailed

# Auto-fix issues
.\verify-install.ps1 -FixIssues
```

**Checks:**
- ✓ System prerequisites (Python, PostgreSQL, Redis, Tor)
- ✓ Python environment and all packages
- ✓ Configuration files (.env)
- ✓ Database connection and tables
- ✓ NLP models
- ✓ Service connectivity
- ✓ Port availability

**Output:**
- `[OK]` - Pass (green)
- `[FAIL]` - Fail (red)
- `[WARN]` - Warning (yellow)

---

## Quick Start Examples

### Complete Fresh Installation
```powershell
# 1. Full automated install (as Admin)
.\install.ps1

# 2. Edit configuration
notepad .env

# 3. Verify everything
.\verify-install.ps1 -Detailed

# 4. Start services
docker-compose up -d
```

### Existing Prerequisites
```powershell
# 1. Quick install
.\quick-install.ps1

# 2. Verify
.\verify-install.ps1

# 3. Start
uvicorn backend.main:app --reload
```

### Docker-Only Deployment
```powershell
# Setup Docker environment
.\quick-install.ps1 -DockerOnly

# Check status
docker-compose ps
docker-compose logs -f backend
```

---

## Troubleshooting

### View Logs
```powershell
# Installation log
Get-Content installation_log_*.txt -Tail 100

# Application logs
Get-Content logs\darkweb_intel.log -Tail 50 -Wait

# Service logs
Get-EventLog -LogName Application -Source Memurai -Newest 10
```

### Re-run Components
```powershell
# Re-initialize database
python scripts\init_db.py

# Re-download models
python scripts\download_models.py

# Fix installation issues
.\verify-install.ps1 -FixIssues
```

### Service Management
```powershell
# Check all services
Get-Service postgresql*, Memurai, tor, MinIO

# Restart specific service
Restart-Service postgresql-x64-15

# Start all Docker services
docker-compose up -d
```

---

## Future Additions

Planned maintenance scripts:

- `cleanup_evidence.py` - Remove old evidence based on retention policy
- `export_findings.py` - Export findings to CSV/JSON for analysis
- `backup_db.py` - Database backup with compression
- `migrate_db.py` - Run Alembic database migrations
- `health_check.ps1` - Continuous service monitoring
- `update_dependencies.ps1` - Update and security check packages

---

## Requirements

**Python Scripts:**
- Python 3.12+
- Virtual environment activated
- .env configured
- Services running (database, Redis)

**PowerShell Scripts:**
- Windows 10/11
- PowerShell 5.1+
- Administrator privileges (install.ps1)
- Execution policy: `Set-ExecutionPolicy RemoteSigned -Scope CurrentUser`

---

## Documentation

For detailed guides, see:
- **INSTALLATION_GUIDE.md** - Complete installation instructions
- **DEPLOYMENT_CHECKLIST.md** - Production deployment steps
- **TROUBLESHOOTING.md** - Common issues and solutions
- **USAGE_GUIDE.md** - System usage and API examples
- `backup_db.py` - Database backup automation

## Placeholder

Scripts are ready to use.
