# Dark Web Intelligence System - Project Sharing Guide

**Version:** 1.0.0  
**Date:** October 21, 2025  
**Purpose:** Essential files to share when distributing this project

---

## 📊 Project Size Analysis

### Total Project Size: **~6.2 GB**

### Size Breakdown:
- **venv folder**: 3.45 GB (Python virtual environment - DO NOT SHARE)
- **Postgresql folder**: 2.07 GB (PostgreSQL installation - DO NOT SHARE)
- **models folder**: 418 MB (CyberBERT AI model - ESSENTIAL)
- **.venv folder**: 263 MB (Alternate virtual environment - DO NOT SHARE)
- **Backend + Frontend + Scripts**: ~1 MB (ESSENTIAL)
- **Documentation**: ~70 KB (ESSENTIAL)

### What NOT to Share:
❌ **venv/** - Virtual environment (recipient must create their own)
❌ **Postgresql/** - PostgreSQL installation (recipient must install separately)
❌ **.venv/** - Alternate virtual environment
❌ **logs/** - Runtime logs (auto-generated)
❌ **html_archives/** - Crawl archives (evidence data)
❌ **screenshots/** - Evidence screenshots
❌ **__pycache__/** - Python cache files

---

## 📦 ESSENTIAL FILES TO SHARE (Core Package)

### 1. **Documentation** (MUST INCLUDE)
```
important_files/
├── OPERATIONS_MANUAL.md          # Complete operations guide
├── TECHNICAL_ARCHITECTURE.md     # Technical documentation
└── PROJECT_SHARING_GUIDE.md      # This file
```

### 2. **Root Configuration Files**
```
requirements.txt                  # Python dependencies
docker-compose.yml               # Docker orchestration
.env.example                     # Environment variables template
README.md                        # Project overview
START_HERE.md                    # Getting started guide
INSTALLATION_GUIDE.md            # Installation instructions
```

### 3. **Backend Source Code** (Complete directory)
```
backend/
├── __init__.py
├── main.py                      # FastAPI application
├── config.py                    # Configuration management
├── database.py                  # Database connection
├── models.py                    # Database models (general)
├── models_marketplace.py        # Marketplace-specific models
├── tasks_marketplace.py         # Marketplace tasks
├── Dockerfile                   # Docker container definition
│
├── crawler/
│   ├── __init__.py
│   ├── engine.py                # Main crawler engine
│   ├── tasks.py                 # Celery crawler tasks
│   ├── pattern_matcher.py       # Pattern matching logic
│   └── browser.py               # Browser automation
│
├── nlp/
│   ├── __init__.py
│   ├── analyzer.py              # NLP analysis engine
│   ├── tasks.py                 # Celery NLP tasks
│   └── models.py                # NLP model loaders
│
├── tor/
│   ├── __init__.py
│   ├── controller.py            # Tor circuit management
│   └── proxy.py                 # SOCKS proxy configuration
│
├── storage/
│   ├── __init__.py
│   ├── object_store.py          # MinIO integration
│   └── file_manager.py          # File operations
│
├── notifications/
│   ├── __init__.py
│   ├── alert_system.py          # Alert management
│   ├── email_handler.py         # Email notifications
│   └── webhook_handler.py       # Webhook notifications
│
├── routers/
│   ├── __init__.py
│   ├── targets.py               # Target management API
│   ├── findings.py              # Findings API
│   ├── auth.py                  # Authentication API
│   └── monitoring.py            # System monitoring API
│
├── utils/
│   ├── __init__.py
│   ├── logger.py                # Logging configuration
│   └── helpers.py               # Utility functions
│
└── middleware/
    ├── __init__.py
    ├── auth.py                  # Authentication middleware
    └── cors.py                  # CORS configuration
```

### 4. **Frontend Source Code**
```
frontend/
├── index.html                   # Main HTML page
├── app.js                       # JavaScript application
└── style.css                    # Stylesheets
```

### 5. **PowerShell Scripts** (Windows Automation)
```
auto-install.ps1                 # Automated installation
complete_restart_solo.ps1        # Full system restart
complete_restart.ps1             # Full system restart (multi-worker)
deploy_marketplace_system.ps1    # Marketplace deployment
install.ps1                      # Installation script
quick-install.ps1                # Quick setup
quick_stop.ps1                   # Quick shutdown
restart_workers.ps1              # Restart Celery workers
run-system-test.ps1              # System testing
start_beat_scheduler.ps1         # Start Celery Beat
start_crawler_worker_solo.ps1    # Start crawler (single worker)
start_crawler_worker.ps1         # Start crawler (multi-worker)
start_flower_monitoring.ps1      # Start Flower UI
start_nlp_worker_solo.ps1        # Start NLP worker (single)
start_nlp_worker.ps1             # Start NLP worker (multi)
start-marketplace-services.ps1   # Start all services
stop_all_workers.ps1             # Stop all workers
verify-install.ps1               # Verify installation
```

### 6. **Python Utility Scripts**
```
trigger_test_crawl.py            # Interactive test crawling
diagnose_scheduler.py            # Scheduler diagnostics
analyze_target_health.py         # Target health analysis
trigger_both_sites.py            # Trigger all active crawls
view_crawl_results.py            # View crawl results
find_screenshots.py              # Locate screenshots
test_worker.py                   # Worker testing
trigger_test_crawl.py            # Manual crawl trigger
check_datetime.py                # DateTime utilities
```

### 7. **Scripts Directory**
```
scripts/
└── (any additional utility scripts)
```

### 8. **Database Configuration**
```
data/
└── pg_hba.conf                  # PostgreSQL access configuration
```

### 9. **Empty Data Directories** (Structure only)
```
logs/
├── README.md                    # Log directory documentation
html_archives/                   # (empty - for crawl archives)
screenshots/                     # (empty - for screenshots)
evidence/                        # (empty - for evidence files)
```

---

## 🎯 OPTIONAL FILES (Large - Share Separately if Needed)

### AI/NLP Models (418 MB)
```
models/
├── README.md
└── cyberbert/
    ├── config.json
    ├── model.safetensors          # 418 MB - CyberBERT model weights
    ├── tokenizer.json
    ├── tokenizer_config.json
    ├── special_tokens_map.json
    └── vocab.txt
```

**Note:** If file size is an issue, provide download instructions instead:
- GitHub Release attachment
- Google Drive link
- Hugging Face model hub link
- Cloud storage (Dropbox, OneDrive, etc.)

---

## 📋 ADDITIONAL DOCUMENTATION FILES

### Project Documentation (All in root)
```
AUTOMATIC_MONITORING_STATUS.md
DEPLOYMENT_CHECKLIST.md
DOCUMENTATION_INDEX.md
HOW_IT_IS_WORKING.md
IMPLEMENTATION_SUMMARY.md
INSTALLATION_SCRIPTS_README.md
LEGAL_NOTICE.md
MAKE_IT_AUTOMATIC.md
MARKETPLACE_DEPLOYMENT_SUCCESS.md
MARKETPLACE_MIRROR_GUIDE.md
MARKETPLACE_QUICKREF.md
MARKETPLACE_SYSTEM_READY.md
MINIO_SETUP_GUIDE.md
MTECH_README.md
OPERATION_GUIDE.md
PRODUCTION_SETUP.md
PROJECT_STRUCTURE.md
QUICK_REFERENCE.md
SERVICE_COMMANDS.md
SERVICE_INSTALLATION_SUMMARY.md
SERVICE_MANAGEMENT_QUICKREF.md
SYSTEM_TEST_RESULTS.md
TROUBLESHOOTING.md
USAGE_GUIDE.md
WINDOWS_SERVICE_SETUP.md
WORKER_START_SCRIPTS_SUMMARY.md
```

---

## 📤 RECOMMENDED SHARING METHODS

### Option 1: **GitHub Repository** (RECOMMENDED)
```bash
# Initialize git repository
git init

# Create .gitignore
cat > .gitignore << EOF
# Virtual environments
venv/
.venv/
env/

# PostgreSQL installation
Postgresql/

# Runtime data
logs/*.log
logs/*.pid
logs/*.db.*
html_archives/*
screenshots/*
evidence/*
__pycache__/
*.pyc
*.pyo

# Environment variables (share .env.example instead)
.env

# OS files
.DS_Store
Thumbs.db
desktop.ini

# IDE files
.vscode/
.idea/
*.swp
*.swo

# Large model files (share separately or via Git LFS)
models/cyberbert/*.safetensors
EOF

# Add files
git add .
git commit -m "Initial commit: Dark Web Intelligence System"

# Push to GitHub (private repository recommended)
git remote add origin https://github.com/yourusername/darkweb-intel.git
git push -u origin main
```

### Option 2: **Compressed Archive** (Without Large Files)
```powershell
# Create archive excluding large directories
$exclude = @('venv', '.venv', 'Postgresql', 'logs', 'html_archives', 'screenshots', 'evidence')
$files = Get-ChildItem -Path "d:\Dark Web BackUp" -Recurse | 
         Where-Object { $exclude -notcontains $_.Name -and $_.PSIsContainer -eq $false }

# Compress (use 7-Zip for better compression)
Compress-Archive -Path $files -DestinationPath "DarkWeb_Intel_Source.zip"
```

**Compressed Size:** Approximately **50-100 MB** (without models) or **500-550 MB** (with models)

### Option 3: **Docker Image** (Advanced)
```bash
# Build Docker image with all dependencies
docker build -t darkweb-intel:latest .

# Save image to file
docker save darkweb-intel:latest | gzip > darkweb-intel.tar.gz

# Share the image file
# Recipient can load with: docker load < darkweb-intel.tar.gz
```

### Option 4: **Split Archive** (For Email/File Size Limits)
```powershell
# Split into 25 MB chunks (suitable for most email providers)
7z a -v25m DarkWeb_Intel_Source.7z "d:\Dark Web BackUp\*" `
  -xr!venv -xr!.venv -xr!Postgresql -xr!logs -xr!__pycache__

# Creates: DarkWeb_Intel_Source.7z.001, .002, .003, etc.
# Recipient combines with: 7z x DarkWeb_Intel_Source.7z.001
```

---

## 🔐 SENSITIVE FILES TO REVIEW BEFORE SHARING

### NEVER SHARE:
```
.env                             # Contains passwords and API keys
URL_ENCRYPTION_KEY.txt           # Encryption key
logs/                            # May contain sensitive data
html_archives/                   # Actual crawled content
screenshots/                     # Evidence screenshots
celerybeat-schedule.*            # Runtime data
```

### CREATE SANITIZED VERSIONS:
```
.env.example                     # Template without real credentials
README.md                        # Sanitize any internal URLs/IPs
```

### Example .env.example:
```env
# Database Configuration
DATABASE_URL=postgresql://username:password@localhost:5432/darkweb_intel

# Redis Configuration
REDIS_URL=redis://localhost:6379/0
CELERY_BROKER_URL=redis://localhost:6379/1
CELERY_RESULT_BACKEND=redis://localhost:6379/2

# Tor Configuration
TOR_SOCKS_HOST=127.0.0.1
TOR_SOCKS_PORT=9050
TOR_CONTROL_PORT=9051
TOR_CONTROL_PASSWORD=your_password_here

# MinIO Configuration
MINIO_ENDPOINT=localhost:9000
MINIO_ACCESS_KEY=minioadmin
MINIO_SECRET_KEY=minioadmin
MINIO_BUCKET_SCREENSHOTS=screenshots
MINIO_BUCKET_HTML=html-archives

# Security
SECRET_KEY=your-secret-key-here-min-32-chars
JWT_SECRET_KEY=your-jwt-secret-key-here

# API Keys (Optional)
SENDGRID_API_KEY=your_sendgrid_key_here
TWILIO_ACCOUNT_SID=your_twilio_sid_here
TWILIO_AUTH_TOKEN=your_twilio_token_here

# Monitoring
FLOWER_BASIC_AUTH=username:password
```

---

## 📧 EMAIL SHARING CHECKLIST

### Before Emailing:
- [ ] Remove all `.env` files
- [ ] Clear logs directory
- [ ] Remove __pycache__ directories
- [ ] Delete any crawled content (html_archives, screenshots)
- [ ] Sanitize any internal IPs/credentials in documentation
- [ ] Verify compressed archive size
- [ ] Test archive extraction
- [ ] Include setup instructions

### Recommended Email Structure:
```
Subject: Dark Web Intelligence System - Source Code Package

Attachment 1: DarkWeb_Intel_Source.zip (50-100 MB)
Attachment 2: CyberBERT_Model.zip (418 MB) - Optional, or provide download link

Email Body:
---
Hi [Recipient],

Please find attached the Dark Web Intelligence System source code.

Package Contents:
- Complete source code (backend + frontend)
- PowerShell automation scripts
- Comprehensive documentation
- Docker configuration
- Installation guides

Missing (Recipient Must Provide):
- Python 3.12+ environment
- PostgreSQL 15+ installation
- Redis server
- MinIO object storage
- Tor Browser/Service
- AI Model (download separately from: [link])

Setup Instructions:
1. Extract the archive
2. Read: START_HERE.md
3. Follow: INSTALLATION_GUIDE.md
4. Review: important_files/OPERATIONS_MANUAL.md

Note: This project is for research/law enforcement purposes only.
Ensure compliance with local laws before deployment.

Best regards,
[Your Name]
---
```

---

## 🗂️ MINIMUM VIABLE PACKAGE (Ultra-Compact)

### If size is extremely critical (~10 MB):

**Include Only:**
```
backend/                         # All source code
frontend/                        # All source code
important_files/                 # Essential documentation
requirements.txt
docker-compose.yml
.env.example
README.md
START_HERE.md
INSTALLATION_GUIDE.md
```

**Provide Download Links For:**
- PowerShell scripts (GitHub Gist)
- CyberBERT model (Hugging Face or Google Drive)
- Additional documentation (Google Drive folder)

---

## 🔗 MODEL SHARING ALTERNATIVES

### For the 418 MB CyberBERT Model:

**Option 1: Hugging Face Hub**
```python
# Upload to Hugging Face
from transformers import AutoModel, AutoTokenizer

model = AutoModel.from_pretrained("./models/cyberbert")
tokenizer = AutoTokenizer.from_pretrained("./models/cyberbert")

model.push_to_hub("your-username/cyberbert-darkweb")
tokenizer.push_to_hub("your-username/cyberbert-darkweb")

# Recipient downloads:
model = AutoModel.from_pretrained("your-username/cyberbert-darkweb")
```

**Option 2: Cloud Storage**
- Google Drive: Share link with view access
- Dropbox: Generate public link
- OneDrive: Create shareable link
- AWS S3: Pre-signed URL (24-hour access)

**Option 3: Git LFS** (Large File Storage)
```bash
# Install Git LFS
git lfs install

# Track large files
git lfs track "models/cyberbert/*.safetensors"

# Commit and push
git add .gitattributes
git add models/
git commit -m "Add CyberBERT model"
git push
```

---

## 📊 FINAL PACKAGE SIZE ESTIMATES

### Minimal Package (No Models):
- **Size:** ~50 MB compressed
- **Contents:** Source code + docs + scripts
- **Suitable for:** Email, GitHub

### Standard Package (With Models):
- **Size:** ~500-550 MB compressed
- **Contents:** Everything including AI models
- **Suitable for:** Cloud storage links, file transfer services

### Complete Package (Everything):
- **Size:** ~6.2 GB uncompressed
- **Contents:** Including venv, PostgreSQL, logs, etc.
- **Suitable for:** Direct disk transfer, enterprise file servers
- **NOT RECOMMENDED** - Recipient should rebuild environment

---

## ✅ PRE-SHARING QUALITY CHECKLIST

Before sharing, verify:

- [ ] All source code files included
- [ ] All documentation files included
- [ ] requirements.txt is complete
- [ ] docker-compose.yml is configured
- [ ] .env.example created (without real credentials)
- [ ] No sensitive data in files
- [ ] No large unnecessary files (venv, logs)
- [ ] Archive extracts without errors
- [ ] README.md has clear setup instructions
- [ ] License file included (if applicable)
- [ ] Contact information provided
- [ ] Legal notice included

---

## 📝 LEGAL NOTICE TO INCLUDE

```markdown
# LEGAL NOTICE

This Dark Web Intelligence System is designed for:
- Law enforcement investigations
- Cybersecurity research
- Academic purposes
- Authorized threat intelligence gathering

PROHIBITED USES:
- Illegal surveillance
- Unauthorized data collection
- Hacking or unauthorized access
- Any activity violating local laws

DISCLAIMER:
This software is provided "as-is" without warranties.
Users are responsible for compliance with all applicable laws.
Accessing dark web content may be illegal in some jurisdictions.

By using this software, you agree to:
1. Comply with all local, state, and federal laws
2. Use only for authorized purposes
3. Handle any collected data responsibly
4. Implement appropriate security measures

Contact: [Your Email]
Version: 1.0.0
Date: October 21, 2025
```

---

## 📚 RECOMMENDED SHARING WORKFLOW

### Step-by-Step Process:

1. **Prepare Files**
   ```powershell
   # Navigate to project
   cd "d:\Dark Web BackUp"
   
   # Create export directory
   New-Item -ItemType Directory -Path ".\export" -Force
   
   # Copy essential files
   Copy-Item -Path "backend" -Destination ".\export\backend" -Recurse
   Copy-Item -Path "frontend" -Destination ".\export\frontend" -Recurse
   Copy-Item -Path "important_files" -Destination ".\export\important_files" -Recurse
   Copy-Item -Path "scripts" -Destination ".\export\scripts" -Recurse
   Copy-Item -Path "*.ps1" -Destination ".\export\"
   Copy-Item -Path "*.py" -Destination ".\export\"
   Copy-Item -Path "requirements.txt" -Destination ".\export\"
   Copy-Item -Path "docker-compose.yml" -Destination ".\export\"
   Copy-Item -Path "README.md" -Destination ".\export\"
   Copy-Item -Path "START_HERE.md" -Destination ".\export\"
   ```

2. **Create .env.example**
   ```powershell
   # Sanitize environment variables
   Copy-Item -Path ".env" -Destination ".\export\.env.example"
   # Edit to remove real credentials
   ```

3. **Optional: Copy Models**
   ```powershell
   Copy-Item -Path "models" -Destination ".\export\models" -Recurse
   ```

4. **Create Archive**
   ```powershell
   Compress-Archive -Path ".\export\*" -DestinationPath ".\DarkWeb_Intel_Source.zip"
   ```

5. **Upload to Cloud**
   - GitHub (recommended for code)
   - Google Drive (for complete package)
   - Corporate file server
   - Secure file transfer service

6. **Share Access**
   - Send download link
   - Include setup instructions
   - Provide support contact

---

## 🎯 CONCLUSION

**RECOMMENDED APPROACH:**
1. Share source code via **GitHub** (private repository)
2. Share CyberBERT model via **Google Drive** or **Hugging Face**
3. Provide clear **setup instructions** in README
4. Include **OPERATIONS_MANUAL.md** and **TECHNICAL_ARCHITECTURE.md**

**FINAL PACKAGE SIZE:**
- Without models: **~50 MB**
- With models: **~550 MB**

This approach balances completeness with practicality for sharing.

---

**End of Project Sharing Guide**

*For questions about file inclusion, contact project maintainer.*
*Last Updated: October 21, 2025*
