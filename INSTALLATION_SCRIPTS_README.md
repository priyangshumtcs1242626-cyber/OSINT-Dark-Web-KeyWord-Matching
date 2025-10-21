# Installation Scripts - Complete Guide

This directory contains automated installation and verification scripts for the Dark Web Intelligence & Monitoring System.

---

## 📋 Overview

Three main PowerShell scripts automate the entire installation process:

1. **`install.ps1`** - Full automated installation (all prerequisites)
2. **`quick-install.ps1`** - Fast setup (prerequisites already installed)
3. **`verify-install.ps1`** - Comprehensive verification and diagnostics

Plus Python scripts for specific tasks:
- **`scripts/quickstart.py`** - System verification and guidance
- **`scripts/init_db.py`** - Database initialization
- **`scripts/download_models.py`** - NLP model download

---

## 🚀 Quick Start

### Complete New Installation

```powershell
# 1. Run full installer (as Administrator)
.\install.ps1

# 2. Configure environment
notepad .env

# 3. Verify installation
.\verify-install.ps1 -Detailed

# 4. Start system
docker-compose up -d
```

### Fast Setup (Prerequisites Ready)

```powershell
# If you already have Python, PostgreSQL, Redis installed:
.\quick-install.ps1

# Verify
.\verify-install.ps1

# Start
docker-compose up -d
```

---

## 📖 Detailed Script Documentation

### `install.ps1` - Full Automated Installation

**Purpose:** Complete system installation from scratch, including all prerequisites.

**Requirements:**
- Windows 10/11
- Administrator privileges
- Internet connection
- 50GB+ free disk space

**What it Installs:**

| Component | Version | Description |
|-----------|---------|-------------|
| Python | 3.12+ | Core language |
| PostgreSQL | 15+ | Database |
| Memurai | Latest | Redis for Windows |
| Tor | Latest | Anonymity network |
| MinIO | Latest | Object storage |
| Geckodriver | Latest | Browser automation |
| Firefox | Latest | Web browser |
| Docker Desktop | Latest | Containerization |
| Python Packages | See requirements.txt | 60+ packages |

**Usage:**

```powershell
# Basic usage (prompts for confirmation)
.\install.ps1

# Skip specific components
.\install.ps1 -SkipPython -SkipPostgres

# Quick mode (no prompts, use defaults)
.\install.ps1 -QuickMode

# Skip everything except packages
.\install.ps1 -SkipPython -SkipPostgres -SkipRedis -SkipTor -SkipMinIO -SkipGeckodriver -SkipDocker

# Show help
.\install.ps1 -Help
```

**Process Flow:**

```
1. Check Administrator privileges ✓
2. Install Winget (if needed) ✓
3. Install Python 3.12+ ✓
4. Install PostgreSQL 15+ ✓
5. Install Memurai (Redis) ✓
6. Install Tor Expert Bundle ✓
7. Install MinIO ✓
8. Install Geckodriver & Firefox ✓
9. Install Docker Desktop ✓
10. Create virtual environment ✓
11. Install Python packages ✓
12. Generate secret keys ✓
13. Initialize database ✓
14. Download NLP models ✓
15. Run verification tests ✓
```

**Output:**
- Installation log: `installation_log_YYYYMMDD_HHMMSS.txt`
- Screen output with color-coded status
- Summary of next steps

**Example Output:**

```
✓ Python installed: Python 3.12.0
✓ PostgreSQL service running
✓ Memurai installed and running
✓ Tor service started
✓ MinIO service started
✓ Geckodriver installed
✓ Virtual environment created
✓ Python packages installed (60 packages)
✓ Database initialized (admin user created)
✓ NLP models downloaded (500MB)

Installation Summary
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
All components installed successfully!

Next Steps:
1. Edit .env file with your configuration
2. Start the application: docker-compose up -d
3. Access API: http://localhost:8000/docs
```

---

### `quick-install.ps1` - Simplified Installation

**Purpose:** Fast setup for systems with prerequisites already installed.

**Requirements:**
- Python 3.12+
- PostgreSQL 15+
- Redis/Memurai (or Docker)
- Internet connection

**What it Does:**
1. ✓ Verifies prerequisites
2. ✓ Creates virtual environment
3. ✓ Installs Python packages
4. ✓ Creates .env from template
5. ✓ Generates secret keys
6. ✓ Initializes database
7. ✓ Downloads NLP models
8. ✓ Tests connections

**Usage:**

```powershell
# Full quick setup
.\quick-install.ps1

# Docker services only
.\quick-install.ps1 -DockerOnly

# Python packages only
.\quick-install.ps1 -PackagesOnly

# Show help
.\quick-install.ps1 -Help
```

**Modes:**

**Standard Mode:**
```powershell
.\quick-install.ps1
```
- Creates venv
- Installs packages
- Sets up .env
- Initializes database
- Downloads models

**Docker-Only Mode:**
```powershell
.\quick-install.ps1 -DockerOnly
```
- Verifies Docker installed
- Creates .env
- Builds images
- Starts containers
- Shows service status

**Packages-Only Mode:**
```powershell
.\quick-install.ps1 -PackagesOnly
```
- Creates venv (if needed)
- Upgrades pip
- Installs requirements.txt

**Example Output:**

```
▶ Checking prerequisites
  ✓ Python is installed
  ✓ PostgreSQL service running
  ✓ Redis/Memurai accessible

▶ Creating virtual environment
  ✓ Virtual environment created

▶ Installing Python packages
  ✓ Python packages installed

▶ Creating .env file
  Generated keys (add to .env):
  SECRET_KEY=abc123...
  JWT_SECRET_KEY=def456...
  DATA_ENCRYPTION_KEY=ghi789...

▶ Initializing database
  ✓ Database initialized (admin/Admin@123456)

▶ Downloading NLP models (~500MB, may take 5-10 min)
  ✓ Models downloaded

✓ Installation Complete!
```

---

### `verify-install.ps1` - Installation Verification

**Purpose:** Comprehensive system verification and diagnostics.

**Requirements:**
- PowerShell 5.1+
- Project files in D:\Dark Web

**What it Checks:**

**System Prerequisites:**
- ✓ Python 3.12+ version and accessibility
- ✓ PostgreSQL service status and port
- ✓ Redis/Memurai service and connectivity
- ✓ Tor service and circuit functionality
- ✓ MinIO service and API endpoint
- ✓ Geckodriver in PATH
- ✓ Firefox browser
- ✓ Docker engine

**Python Environment:**
- ✓ Virtual environment exists
- ✓ Critical packages installed (FastAPI, Celery, Selenium, etc.)
- ✓ Package versions

**Project Configuration:**
- ✓ .env file exists and has required variables
- ✓ Required directories (logs, models, evidence)

**Database:**
- ✓ Database connection successful
- ✓ Tables created
- ✓ Admin user exists

**NLP Models:**
- ✓ Model files present
- ✓ File count and size

**Service Connectivity:**
- ✓ Redis connection and ping
- ✓ Tor connection and circuit
- ✓ MinIO/S3 connection

**Usage:**

```powershell
# Basic verification
.\verify-install.ps1

# Detailed output (shows versions, file counts, etc.)
.\verify-install.ps1 -Detailed

# Auto-fix common issues
.\verify-install.ps1 -FixIssues
```

**Example Output:**

```
━━━ System Prerequisites ━━━
  ▶ Python 3.12+ [OK]
    Version: Python 3.12.0
  ▶ PostgreSQL Service [OK]
    Service: postgresql-x64-15
  ▶ PostgreSQL Port (5432) [OK]
  ▶ Redis/Memurai Service [OK]
    Service: Memurai
  ▶ Tor Service [OK]
    Tor circuit working, IP: 185.220.xxx.xxx
  ▶ MinIO Service [OK]
  ▶ Geckodriver [OK]
    geckodriver 0.34.0
  ▶ Firefox Browser [OK]
    Mozilla Firefox 120.0
  ▶ Docker Engine [OK]
    Docker version 24.0.6

━━━ Python Environment ━━━
  ▶ Virtual Environment [OK]
    Python 3.12.0
  ▶ FastAPI [OK]
    Version: 0.109.0
  ▶ Celery [OK]
    Version: 5.3.6
  ... (more packages)

━━━ Project Configuration ━━━
  ▶ .env Configuration [OK]
    ✓ SECRET_KEY set
    ✓ JWT_SECRET_KEY set
    ✓ DATABASE_URL set
  ▶ Directory: logs [OK]
  ▶ Directory: models [OK]
  ▶ Directory: evidence [OK]

━━━ Database ━━━
  ▶ Database Connection [OK]
  ▶ Database Tables [OK]
    10 tables
  ▶ Admin User [OK]

━━━ NLP Models ━━━
  ▶ Model Files [OK]
    15 files
    Total size: 438.5 MB

━━━ Service Connectivity ━━━
  ▶ Redis Connection [OK]
  ▶ Tor Connection [OK]
  ▶ MinIO/S3 Connection [OK]

━━━ Summary ━━━
Verification complete!
```

---

## 🔧 Common Scenarios

### Scenario 1: First-Time Installation on Clean Windows Machine

```powershell
# Step 1: Run full installer as Admin
.\install.ps1

# Step 2: Edit .env with your settings
notepad .env

# Step 3: Verify everything works
.\verify-install.ps1 -Detailed

# Step 4: Start the system
docker-compose up -d
```

### Scenario 2: Development Machine with Some Prerequisites

```powershell
# You have Python, PostgreSQL, but need setup
.\quick-install.ps1

# Verify
.\verify-install.ps1
```

### Scenario 3: Docker-Based Deployment

```powershell
# Just setup Docker environment
.\quick-install.ps1 -DockerOnly

# Check containers
docker-compose ps
```

### Scenario 4: Troubleshooting Failed Installation

```powershell
# Run verification to identify issues
.\verify-install.ps1 -Detailed

# Try auto-fixing
.\verify-install.ps1 -FixIssues

# Re-verify
.\verify-install.ps1 -Detailed
```

### Scenario 5: Reinstalling Python Packages Only

```powershell
# Remove and reinstall packages
.\quick-install.ps1 -PackagesOnly
```

### Scenario 6: Installing on Multiple Machines

```powershell
# Machine 1 (Database server)
.\install.ps1 -SkipPython -SkipDocker -SkipGeckodriver -SkipMinIO -SkipTor

# Machine 2 (Application server)
.\install.ps1 -SkipPostgres -SkipRedis

# Edit .env to point to remote database
```

---

## 📊 Comparison Matrix

| Feature | install.ps1 | quick-install.ps1 | verify-install.ps1 |
|---------|-------------|-------------------|--------------------|
| **Purpose** | Full installation | Fast setup | Verification |
| **Installs Prerequisites** | ✅ Yes | ❌ No | ❌ No |
| **Installs Python Packages** | ✅ Yes | ✅ Yes | ❌ No |
| **Creates Virtual Env** | ✅ Yes | ✅ Yes | ❌ No |
| **Initializes Database** | ✅ Yes | ✅ Yes | ❌ No |
| **Downloads Models** | ✅ Yes | ✅ Yes | ❌ No |
| **Tests Installation** | ✅ Yes | ✅ Yes | ✅ Yes |
| **Auto-Fix Issues** | ❌ No | ❌ No | ✅ Yes (with -FixIssues) |
| **Requires Admin** | ✅ Yes | ❌ No | ❌ No |
| **Duration** | 30-60 min | 10-20 min | 2-5 min |

---

## ⚠️ Troubleshooting

### Script Won't Run

```powershell
# Error: "cannot be loaded because running scripts is disabled"
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Then try again
.\install.ps1
```

### Installation Fails Midway

```powershell
# Check installation log
Get-Content installation_log_*.txt -Tail 100

# Skip already installed components
.\install.ps1 -SkipPython -SkipPostgres  # etc.
```

### Verification Shows Failures

```powershell
# Run with detailed output to see specifics
.\verify-install.ps1 -Detailed

# Try auto-fix
.\verify-install.ps1 -FixIssues

# Check specific service
Get-Service postgresql*
Start-Service postgresql-x64-15
```

### Python Packages Won't Install

```powershell
# Use packages-only mode
.\quick-install.ps1 -PackagesOnly

# Or manually with verbose output
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt -v
```

### Database Connection Failed

```powershell
# Check PostgreSQL is running
Get-Service postgresql*

# Verify .env DATABASE_URL
notepad .env

# Test connection manually
psql -U darkweb_user -d darkweb_intel -h localhost
```

---

## 📝 Script Parameters Reference

### install.ps1

| Parameter | Type | Description |
|-----------|------|-------------|
| `-SkipPython` | Switch | Skip Python installation |
| `-SkipPostgres` | Switch | Skip PostgreSQL installation |
| `-SkipRedis` | Switch | Skip Redis/Memurai installation |
| `-SkipTor` | Switch | Skip Tor installation |
| `-SkipMinIO` | Switch | Skip MinIO installation |
| `-SkipGeckodriver` | Switch | Skip Geckodriver installation |
| `-SkipDocker` | Switch | Skip Docker Desktop installation |
| `-SkipPackages` | Switch | Skip Python packages installation |
| `-QuickMode` | Switch | No confirmations, use defaults |
| `-Help` | Switch | Show help message |

### quick-install.ps1

| Parameter | Type | Description |
|-----------|------|-------------|
| `-DockerOnly` | Switch | Only setup Docker services |
| `-PackagesOnly` | Switch | Only install Python packages |
| `-Help` | Switch | Show help message |

### verify-install.ps1

| Parameter | Type | Description |
|-----------|------|-------------|
| `-Detailed` | Switch | Show detailed information |
| `-FixIssues` | Switch | Automatically fix common issues |

---

## 🎯 Best Practices

1. **Always run as Administrator** for install.ps1
2. **Review logs** after installation: `installation_log_*.txt`
3. **Verify installation** before starting services: `.\verify-install.ps1`
4. **Edit .env immediately** after installation
5. **Change default passwords** (admin, MinIO, PostgreSQL)
6. **Test each component** individually if issues arise
7. **Use Docker** for easier deployment and management
8. **Keep backups** of .env and database

---

## 📚 Additional Resources

- **INSTALLATION_GUIDE.md** - Manual installation steps
- **DEPLOYMENT_CHECKLIST.md** - Production deployment
- **TROUBLESHOOTING.md** - Common issues and solutions
- **QUICK_REFERENCE.md** - Command cheat sheet
- **scripts/README.md** - Python scripts documentation

---

## 🔄 Update and Maintenance

### Updating the System

```powershell
# 1. Backup database
pg_dump -U darkweb_user darkweb_intel > backup.sql

# 2. Update code (git pull or download new version)

# 3. Update packages
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt --upgrade

# 4. Run migrations (if any)
# alembic upgrade head

# 5. Restart services
docker-compose restart
```

### Re-running Installation Scripts

Scripts are idempotent and can be run multiple times safely. They will:
- Skip already installed components
- Update existing configurations
- Report current status

---

**For the most up-to-date information, always check the main documentation files.**

**Support:** If you encounter issues not covered here, check TROUBLESHOOTING.md or review the installation logs.
