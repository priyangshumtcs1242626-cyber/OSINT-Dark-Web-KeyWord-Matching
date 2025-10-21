# Installation Overview - START HERE

Welcome! This document helps you choose the right installation method for your needs.

---

## 🎯 Choose Your Installation Method

### Method 1: Fully Automated (Recommended for Beginners)
**Best for:** First-time users, clean Windows installation

```powershell
# Run as Administrator
.\install.ps1
```

**What it does:**
- Installs ALL prerequisites (Python, PostgreSQL, Redis, Tor, MinIO, etc.)
- Configures all services
- Sets up the application
- Takes 30-60 minutes

**Read:** `INSTALLATION_SCRIPTS_README.md`

---

### Method 2: Quick Setup (For Experienced Users)
**Best for:** Users who already have Python, PostgreSQL, Redis installed

```powershell
.\quick-install.ps1
```

**What it does:**
- Verifies prerequisites exist
- Sets up Python environment
- Initializes database
- Downloads models
- Takes 10-20 minutes

**Read:** `INSTALLATION_SCRIPTS_README.md` → Quick Install section

---

### Method 3: Docker Only (For Docker Users)
**Best for:** Users comfortable with Docker

```powershell
.\quick-install.ps1 -DockerOnly
docker-compose up -d
```

**What it does:**
- Sets up Docker environment
- Starts all services in containers
- Takes 10-15 minutes

**Read:** `INSTALLATION_SCRIPTS_README.md` → Docker Mode

---

### Method 4: Manual Installation (For Full Control)
**Best for:** Advanced users, custom environments

Follow detailed step-by-step instructions in **INSTALLATION_GUIDE.md**

**What it provides:**
- Complete control over each component
- Detailed explanations
- Troubleshooting for each step
- Platform-specific instructions

**Read:** `INSTALLATION_GUIDE.md`

---

## 📋 Before You Start

### System Requirements
- Windows 10/11 (build 1903+)
- 8GB RAM minimum (16GB recommended)
- 50GB free disk space
- Internet connection
- Administrator access

### Time Estimate
- **Automated:** 30-60 minutes (mostly waiting for downloads)
- **Quick Setup:** 10-20 minutes
- **Docker Only:** 10-15 minutes
- **Manual:** 1-3 hours (reading + installing)

---

## 🚀 Quick Start (TL;DR)

**Absolute fastest path to running system:**

```powershell
# Option A: Full automation (if nothing installed)
.\install.ps1 -QuickMode

# Option B: Quick setup (if you have prerequisites)
.\quick-install.ps1

# Option C: Docker (if you have Docker Desktop)
.\quick-install.ps1 -DockerOnly
```

Then:
```powershell
# Edit configuration
notepad .env

# Verify installation
.\verify-install.ps1

# Start system
docker-compose up -d

# Access API
Start-Process "http://localhost:8000/docs"
```

---

## 📚 Documentation Files Explained

### Installation Documentation

| File | Purpose | When to Read |
|------|---------|--------------|
| **THIS FILE** (START_HERE.md) | Choose installation method | Read first |
| **INSTALLATION_SCRIPTS_README.md** | Automated installation guide | Using scripts |
| **INSTALLATION_GUIDE.md** | Manual installation steps | Manual install |
| **DEPLOYMENT_CHECKLIST.md** | Production deployment | Production use |
| **QUICK_REFERENCE.md** | Commands cheat sheet | Daily operations |

### Usage Documentation

| File | Purpose | When to Read |
|------|---------|--------------|
| **USAGE_GUIDE.md** | How to use the system | After installation |
| **TROUBLESHOOTING.md** | Fix common issues | When errors occur |
| **README.md** | Project overview | Understanding project |

### Technical Documentation

| File | Purpose | When to Read |
|------|---------|--------------|
| **PROJECT_STRUCTURE.md** | Code architecture | Development |
| **IMPLEMENTATION_SUMMARY.md** | Technical details | Understanding system |
| **LEGAL_NOTICE.md** | Legal requirements | **BEFORE using!** |

### Complete Index
See **DOCUMENTATION_INDEX.md** for all documentation files.

---

## 🔧 Installation Scripts

Three main PowerShell scripts handle installation:

### `install.ps1` - Full Installation
```powershell
# Basic usage
.\install.ps1

# Skip already installed components
.\install.ps1 -SkipPython -SkipPostgres

# No prompts, use defaults
.\install.ps1 -QuickMode

# Help
.\install.ps1 -Help
```

**Installs:**
- Python 3.12+
- PostgreSQL 15+
- Redis/Memurai
- Tor
- MinIO
- Geckodriver & Firefox
- Docker Desktop
- Python packages

**Output:** `installation_log_YYYYMMDD_HHMMSS.txt`

---

### `quick-install.ps1` - Fast Setup
```powershell
# Full quick setup
.\quick-install.ps1

# Docker services only
.\quick-install.ps1 -DockerOnly

# Python packages only
.\quick-install.ps1 -PackagesOnly
```

**Requires:**
- Python, PostgreSQL, Redis already installed

**Does:**
- Creates virtual environment
- Installs packages
- Initializes database
- Downloads models

---

### `verify-install.ps1` - Verification
```powershell
# Basic check
.\verify-install.ps1

# Detailed output
.\verify-install.ps1 -Detailed

# Auto-fix issues
.\verify-install.ps1 -FixIssues
```

**Checks:**
- All prerequisites
- Python environment
- Database connection
- Services running
- Configuration files

**Output:** Color-coded status (✓ OK, ✗ FAIL, ⚠ WARN)

---

## 📖 Recommended Reading Order

### For First-Time Users:
1. **This file** (you're reading it!)
2. **LEGAL_NOTICE.md** ⚠️ IMPORTANT
3. **INSTALLATION_SCRIPTS_README.md**
4. Run installation script
5. **QUICK_REFERENCE.md**
6. **USAGE_GUIDE.md**

### For Experienced Users:
1. **This file**
2. **QUICK_REFERENCE.md**
3. Run quick install
4. **USAGE_GUIDE.md**

### For Production Deployment:
1. **This file**
2. **LEGAL_NOTICE.md**
3. **INSTALLATION_GUIDE.md**
4. **DEPLOYMENT_CHECKLIST.md**
5. Follow checklist step-by-step
6. **TROUBLESHOOTING.md**

---

## ✅ Post-Installation Steps

After installation completes:

1. **Edit Configuration**
   ```powershell
   notepad .env
   ```
   - Set SECRET_KEY, JWT_SECRET_KEY, DATA_ENCRYPTION_KEY
   - Configure database credentials
   - Set notification settings

2. **Verify Installation**
   ```powershell
   .\verify-install.ps1 -Detailed
   ```

3. **Change Default Passwords**
   - Admin user: admin / Admin@123456
   - MinIO: minioadmin / minioadmin123
   - PostgreSQL: postgres / <your-password>

4. **Start the System**
   ```powershell
   docker-compose up -d
   ```

5. **Access the Application**
   - API Docs: http://localhost:8000/docs
   - Health: http://localhost:8000/health
   - Flower: http://localhost:5555

6. **Read Usage Guide**
   - See **USAGE_GUIDE.md** for features

---

## ❓ Common Questions

### "Which installation method should I use?"

- **New to this?** → Use `install.ps1` (fully automated)
- **Have prerequisites?** → Use `quick-install.ps1`
- **Like Docker?** → Use `quick-install.ps1 -DockerOnly`
- **Want control?** → Follow **INSTALLATION_GUIDE.md**

### "How long will installation take?"

- **Automated:** 30-60 minutes (mostly downloads)
- **Quick:** 10-20 minutes
- **Docker:** 10-15 minutes
- **Manual:** 1-3 hours (reading included)

### "What if something goes wrong?"

1. Check `installation_log_*.txt`
2. Run `.\verify-install.ps1 -Detailed`
3. See **TROUBLESHOOTING.md**
4. Check logs in `logs/` directory

### "Can I run this on Linux/Mac?"

Currently optimized for Windows. For Linux/Mac:
- Use Docker Compose (cross-platform)
- Adapt manual installation steps
- Or use WSL2 on Windows

### "Do I need to install everything manually?"

No! The scripts do everything:
- `install.ps1` → Installs all prerequisites
- `quick-install.ps1` → Sets up application
- You only need to configure `.env`

### "What are the minimum requirements?"

- Windows 10/11
- 8GB RAM (16GB recommended)
- 50GB disk space
- Internet connection
- Admin access (for install.ps1)

---

## 🎓 Learning Path

### Week 1: Installation & Basic Usage
- Day 1: Read docs, run installation
- Day 2: Configure system, change passwords
- Day 3: Learn API (USAGE_GUIDE.md)
- Day 4: Create watchlists
- Day 5: Add monitoring targets
- Day 6: Review findings
- Day 7: Set up alerts

### Week 2: Advanced Features
- Learn alert customization
- Explore analytics
- Configure notifications
- Performance tuning
- Backup procedures

### Week 3: Production Deployment
- Review LEGAL_NOTICE.md
- Follow DEPLOYMENT_CHECKLIST.md
- Security hardening
- Monitoring setup
- Documentation

---

## 🔒 Important Security Note

⚠️ **BEFORE using this system:**

1. **Read LEGAL_NOTICE.md** - Understand legal requirements
2. **Obtain authorization** - Get written permission
3. **Review ethics** - Ensure responsible use
4. **Secure the system** - Follow security checklist
5. **Change passwords** - All default credentials

This is a powerful security tool. Use it responsibly and legally.

---

## 🆘 Need Help?

### Troubleshooting Steps:
1. Run: `.\verify-install.ps1 -Detailed`
2. Check: `installation_log_*.txt`
3. Read: **TROUBLESHOOTING.md**
4. Review: Logs in `logs/` directory
5. Test: `Invoke-WebRequest http://localhost:8000/health`

### Documentation:
- **All docs index:** DOCUMENTATION_INDEX.md
- **Quick commands:** QUICK_REFERENCE.md
- **Common issues:** TROUBLESHOOTING.md

---

## 🎯 Next Steps

**After reading this file:**

1. **Choose installation method** (see top of file)
2. **Read LEGAL_NOTICE.md** (mandatory!)
3. **Follow installation steps**
4. **Verify installation** (`verify-install.ps1`)
5. **Read QUICK_REFERENCE.md**
6. **Start using** (USAGE_GUIDE.md)

---

**Ready to install? Pick a method above and get started!**

**Questions? Check DOCUMENTATION_INDEX.md for the right guide.**

**Issues? See TROUBLESHOOTING.md or run verify-install.ps1**

---

**Version:** 1.0.0  
**Updated:** October 2025  
**Platform:** Windows 10/11  
**Author:** Dark Web Intelligence Team
