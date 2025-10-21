# Dark Web Intelligence System - Operations Manual

**Version:** 1.0.0  
**Date:** October 20, 2025  
**System:** Dark Web Monitoring & Intelligence Platform

---

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Installation & Setup](#installation--setup)
3. [Starting the System](#starting-the-system)
4. [Managing Services](#managing-services)
5. [Managing Marketplaces](#managing-marketplaces)
6. [Manual Operations](#manual-operations)
7. [Monitoring & Debugging](#monitoring--debugging)
8. [Stopping the System](#stopping-the-system)
9. [Troubleshooting](#troubleshooting)
10. [Quick Reference](#quick-reference)

---

## Prerequisites

### Required Software
- **Python 3.12+** (3.12.10 tested)
- **PostgreSQL 15+** (local installation or Docker)
- **Redis 7+** (local installation or Docker)
- **MinIO** (object storage - Docker recommended)
- **Tor Browser/Service** (for .onion access)
- **Git** (for version control)

### System Requirements
- **OS:** Windows 10/11, Linux, or macOS
- **RAM:** Minimum 8GB, Recommended 16GB+
- **Disk:** 50GB+ free space (for screenshots, HTML archives)
- **Network:** Stable internet connection for Tor network

---

## Installation & Setup

### 1. Clone Repository & Navigate
```powershell
cd "D:\Dark Web BackUp"
```

### 2. Create Virtual Environment
```powershell
python -m venv .venv
```

### 3. Activate Virtual Environment
```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install Dependencies
```powershell
pip install -r requirements.txt
```

### 5. Install Additional Required Packages
```powershell
pip install pydantic-settings pillow structlog minio tenacity boto3 botocore selenium playwright stem PySocks
```

### 6. Configure Environment Variables
Create or edit `.env` file in project root:

```env
# Database
DATABASE_URL=postgresql://darkweb_user:secure_password@localhost:5432/darkweb_intel

# Redis
REDIS_URL=redis://localhost:6379/0
CELERY_BROKER_URL=redis://localhost:6379/1
CELERY_RESULT_BACKEND=redis://localhost:6379/2

# Tor Configuration
TOR_SOCKS_HOST=127.0.0.1
TOR_SOCKS_PORT=9050
TOR_CONTROL_PORT=9051
TOR_CONTROL_PASSWORD=your_tor_password

# MinIO Object Storage
MINIO_ENDPOINT=localhost:9000
MINIO_ACCESS_KEY=minioadmin
MINIO_SECRET_KEY=minioadmin
MINIO_SECURE=False

# Security
SECRET_KEY=your-secret-key-here-change-in-production

# NLP Models
NLP_MODEL_PATH=./models/cyberbert
```

### 7. Initialize Database
```powershell
# Using PostgreSQL command line
psql -U postgres
CREATE DATABASE darkweb_intel;
CREATE USER darkweb_user WITH PASSWORD 'secure_password';
GRANT ALL PRIVILEGES ON DATABASE darkweb_intel TO darkweb_user;
\q
```

Or use the initialization script:
```powershell
python scripts\init_database.py
```

### 8. Run Database Migrations
```powershell
alembic upgrade head
```

### 9. Start Tor Service
```powershell
# If installed as service
net start tor

# Or start Tor Browser (will provide SOCKS proxy)
# Tor Browser typically runs on 9150, adjust TOR_SOCKS_PORT accordingly
```

---

## Starting the System

### Method 1: Manual Start (Individual Components)

#### 1. Start Crawler Worker
```powershell
.\.venv\Scripts\python.exe -m celery -A backend.crawler.tasks worker --loglevel=info --concurrency=5 -Q crawler --pool=solo
```

**Alternative PowerShell Script:**
```powershell
.\start_crawler_worker_solo.ps1
```

#### 2. Start NLP Worker
```powershell
.\.venv\Scripts\python.exe -m celery -A backend.nlp.tasks worker --loglevel=info --concurrency=3 -Q nlp_queue --pool=solo
```

**Alternative PowerShell Script:**
```powershell
.\start_nlp_worker_solo.ps1
```

#### 3. Start Beat Scheduler (Automatic Crawling)
```powershell
.\.venv\Scripts\python.exe -m celery -A backend.crawler.tasks beat --loglevel=info
```

**Alternative PowerShell Script:**
```powershell
.\start_beat_scheduler.ps1
```

#### 4. Start Flower Monitoring (Optional but Recommended)
```powershell
.\.venv\Scripts\python.exe -m celery -A backend.crawler.tasks flower --port=5555
```

**Alternative PowerShell Script:**
```powershell
.\start_flower_monitoring.ps1
```

#### 5. Start FastAPI Backend
```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

### Method 2: Docker Compose (All Services)
```powershell
docker-compose up -d
```

**View logs:**
```powershell
docker-compose logs -f
```

**Stop all services:**
```powershell
docker-compose down
```

---

## Managing Services

### Check Service Status

#### PostgreSQL
```powershell
# Windows Service
sc query postgresql-x64-15

# Or using psql
psql -U darkweb_user -d darkweb_intel -c "SELECT version();"
```

#### Redis
```powershell
# Test connection
redis-cli ping
# Expected output: PONG
```

#### Tor
```powershell
# Check if SOCKS proxy is running
netstat -an | findstr "9050"

# Test Tor connection
curl --socks5-hostname 127.0.0.1:9050 https://check.torproject.org/
```

#### Celery Workers
```powershell
# Check if workers are running
.\.venv\Scripts\python.exe -m celery -A backend.crawler.tasks inspect active
```

### Restart Services

#### Restart Crawler Worker
```powershell
# Stop (Ctrl+C in terminal)
# Then restart
.\start_crawler_worker_solo.ps1
```

#### Restart All Workers
```powershell
.\restart_workers.ps1
```

#### Complete System Restart
```powershell
# Stop all workers (Ctrl+C in each terminal)
# Then run
.\complete_restart_solo.ps1
```

---

## Managing Marketplaces

### View Active Targets
```powershell
.\.venv\Scripts\python.exe diagnose_scheduler.py
```

### Enable All Marketplaces
```powershell
# Using Python shell
.\.venv\Scripts\python.exe

>>> from backend.database import SessionLocal
>>> from backend.models import MonitoringTarget
>>> db = SessionLocal()
>>> targets = db.query(MonitoringTarget).all()
>>> for target in targets:
...     target.is_active = True
>>> db.commit()
>>> print(f"Enabled {len(targets)} targets")
>>> db.close()
>>> exit()
```

**Or create a script:**
```powershell
.\.venv\Scripts\python.exe -c "from backend.database import SessionLocal; from backend.models import MonitoringTarget; db = SessionLocal(); targets = db.query(MonitoringTarget).update({'is_active': True}); db.commit(); print(f'Enabled {targets} targets'); db.close()"
```

### Disable Failing Marketplaces
```powershell
.\.venv\Scripts\python.exe analyze_target_health.py
# Follow prompts to disable failing sites
```

### Add New Marketplace
```powershell
.\.venv\Scripts\python.exe

>>> from backend.database import SessionLocal
>>> from backend.models import MonitoringTarget, TargetType
>>> db = SessionLocal()
>>> new_target = MonitoringTarget(
...     name="New Marketplace",
...     url="http://new-onion-address.onion",
...     target_type=TargetType.MARKETPLACE,
...     description="Description here",
...     is_active=True,
...     crawl_frequency=21600  # 6 hours in seconds
... )
>>> db.add(new_target)
>>> db.commit()
>>> print(f"Added target ID: {new_target.id}")
>>> db.close()
>>> exit()
```

### View All Configured Targets
```powershell
.\.venv\Scripts\python.exe

>>> from backend.database import SessionLocal
>>> from backend.models import MonitoringTarget
>>> db = SessionLocal()
>>> targets = db.query(MonitoringTarget).all()
>>> for t in targets:
...     status = "✅ Active" if t.is_active else "❌ Disabled"
...     print(f"{status} | {t.id} | {t.name} | {t.url}")
>>> db.close()
>>> exit()
```

---

## Manual Operations

### Trigger Manual Crawl (Both Active Sites)
```powershell
.\.venv\Scripts\python.exe trigger_both_sites.py
```

### Trigger Manual Crawl (Single Target)
```powershell
.\.venv\Scripts\python.exe trigger_manual_crawl.py
# Note: Script is hardcoded to specific target, edit target_id in script
```

### View Recent Crawl Results
```powershell
.\.venv\Scripts\python.exe view_crawl_results.py
```

### Check Test Crawl Results
```powershell
.\.venv\Scripts\python.exe quick_test_crawl.py
```

### Find Screenshots
```powershell
.\.venv\Scripts\python.exe find_screenshots.py
```

### Database Operations

#### Create Database Backup
```powershell
pg_dump -U darkweb_user -d darkweb_intel > backup_$(Get-Date -Format "yyyyMMdd_HHmmss").sql
```

#### Restore Database
```powershell
psql -U darkweb_user -d darkweb_intel < backup_20251020_120000.sql
```

#### Clear All Data (Dangerous!)
```powershell
.\.venv\Scripts\python.exe

>>> from backend.database import SessionLocal, engine
>>> from backend.models import Base
>>> Base.metadata.drop_all(bind=engine)
>>> Base.metadata.create_all(bind=engine)
>>> print("Database reset complete")
>>> exit()
```

---

## Monitoring & Debugging

### Access Monitoring Interfaces

#### Flower (Celery Task Monitor)
```
URL: http://localhost:5555
Features: Real-time task tracking, worker status, task history
```

#### FastAPI Backend (Swagger Docs)
```
URL: http://localhost:8000/docs
Features: API documentation, endpoint testing
```

#### MinIO Console (Object Storage)
```
URL: http://localhost:9001
Username: minioadmin
Password: minioadmin
Features: Browse screenshots, HTML archives
```

#### Grafana (Optional - if configured)
```
URL: http://localhost:3001
Username: admin
Password: admin
Features: System metrics, performance dashboards
```

### View Logs

#### Real-time Worker Logs
Check the terminal where workers are running.

#### Flower Task Details
Navigate to: `http://localhost:5555/task/{task-id}`

#### Database Query for Recent Logs
```powershell
.\.venv\Scripts\python.exe

>>> from backend.database import SessionLocal
>>> from backend.models import CrawlLog
>>> from datetime import datetime, timedelta
>>> db = SessionLocal()
>>> recent = db.query(CrawlLog).filter(
...     CrawlLog.started_at >= datetime.utcnow() - timedelta(hours=24)
... ).order_by(CrawlLog.started_at.desc()).limit(10).all()
>>> for log in recent:
...     print(f"{log.status} | {log.target.name} | {log.started_at}")
>>> db.close()
>>> exit()
```

### Health Checks

#### System Health Check
```powershell
.\.venv\Scripts\python.exe

>>> from backend.crawler.tasks import health_check
>>> result = health_check.delay()
>>> print(result.get(timeout=10))
>>> exit()
```

#### Target Health Analysis
```powershell
.\.venv\Scripts\python.exe analyze_target_health.py
```

#### Scheduler Diagnostic
```powershell
.\.venv\Scripts\python.exe diagnose_scheduler.py
```

---

## Stopping the System

### Stop Individual Components

#### Stop Workers (in their terminals)
Press `Ctrl + C`

#### Stop FastAPI Backend
Press `Ctrl + C` in the backend terminal

#### Stop Docker Services
```powershell
docker-compose stop
```

### Emergency Stop All Python Processes
```powershell
# Windows
taskkill /F /IM python.exe

# Or more selective
Get-Process python | Where-Object {$_.Path -like "*Dark Web BackUp*"} | Stop-Process -Force
```

### Stop External Services

#### Stop PostgreSQL
```powershell
net stop postgresql-x64-15
```

#### Stop Redis
```powershell
# If running as service
net stop redis

# If running in Docker
docker stop darkweb_redis
```

#### Stop Tor
```powershell
net stop tor
```

---

## Troubleshooting

### Common Issues & Solutions

#### 1. "ModuleNotFoundError"
**Solution:**
```powershell
.\.venv\Scripts\Activate.ps1
pip install [missing-module]
```

#### 2. Celery Workers Not Starting
**Check:**
- Redis is running: `redis-cli ping`
- Correct broker URL in `.env`
- Virtual environment is activated

**Solution:**
```powershell
# Restart Redis
net restart redis

# Clear Celery results
redis-cli
> SELECT 2
> FLUSHDB
> exit

# Restart workers
.\restart_workers.ps1
```

#### 3. Tor Connection Failures
**Check:**
- Tor service is running: `netstat -an | findstr "9050"`
- Correct SOCKS port in `.env`

**Solution:**
```powershell
# Restart Tor
net restart tor

# Or manually start Tor Browser
```

#### 4. Database Connection Errors
**Check:**
- PostgreSQL is running: `sc query postgresql-x64-15`
- Correct DATABASE_URL in `.env`

**Solution:**
```powershell
# Restart PostgreSQL
net restart postgresql-x64-15

# Test connection
psql -U darkweb_user -d darkweb_intel
```

#### 5. Crawls Timing Out
**Reason:** Dark web sites are slow or down

**Solutions:**
- Wait and retry later
- Increase timeout in `backend/config.py`: `TOR_REQUEST_TIMEOUT`
- Disable consistently failing targets

#### 6. No Screenshots Generated
**Reason:** Screenshots only captured when:
- Site loads successfully (no timeout)
- Pattern matches are found

**Solutions:**
- Ensure watchlist patterns exist and match site content
- Check if crawl succeeded in Flower
- Verify MinIO is running: `http://localhost:9001`

#### 7. "Scheduled 0 crawls"
**Reason:** All targets were recently crawled

**Solution:**
- Wait for next scheduled interval (check with `diagnose_scheduler.py`)
- Or trigger manual crawl: `trigger_both_sites.py`

---

## Quick Reference

### Essential Commands

| Action | Command |
|--------|---------|
| Activate venv | `.\.venv\Scripts\Activate.ps1` |
| Start crawler worker | `.\start_crawler_worker_solo.ps1` |
| Start NLP worker | `.\start_nlp_worker_solo.ps1` |
| Start scheduler | `.\start_beat_scheduler.ps1` |
| Start monitoring | `.\start_flower_monitoring.ps1` |
| Trigger both sites | `.\.venv\Scripts\python.exe trigger_both_sites.py` |
| View results | `.\.venv\Scripts\python.exe view_crawl_results.py` |
| Check health | `.\.venv\Scripts\python.exe analyze_target_health.py` |
| Diagnose scheduler | `.\.venv\Scripts\python.exe diagnose_scheduler.py` |

### Important URLs

| Service | URL |
|---------|-----|
| Flower Monitor | http://localhost:5555 |
| FastAPI Backend | http://localhost:8000 |
| API Docs (Swagger) | http://localhost:8000/docs |
| MinIO Console | http://localhost:9001 |
| Frontend (if running) | http://localhost:3000 |

### File Locations

| Content | Path |
|---------|------|
| Screenshots | `D:\Dark Web BackUp\screenshots\` |
| HTML Archives | `D:\Dark Web BackUp\html_archives\` |
| Evidence Files | `D:\Dark Web BackUp\evidence\` |
| Logs | `D:\Dark Web BackUp\logs\` |
| NLP Models | `D:\Dark Web BackUp\models\` |
| Configuration | `D:\Dark Web BackUp\.env` |

### Default Crawl Frequencies

| Target Type | Frequency |
|-------------|-----------|
| Dread Forum | Every 12 hours |
| Tor66 | Every 24 hours |
| High-value marketplace | Every 4-6 hours |
| Standard marketplace | Every 12 hours |
| Forums | Every 24-48 hours |

---

## Support & Maintenance

### Regular Maintenance Tasks

#### Weekly
- Review and clear old logs
- Check disk space for screenshots/archives
- Backup database
- Review findings and alerts

#### Monthly
- Update dependencies: `pip install -U -r requirements.txt`
- Review target health: `analyze_target_health.py`
- Update .onion addresses for moved sites
- Review and optimize watchlist patterns

#### As Needed
- Update NLP models
- Scale workers based on load
- Adjust crawl frequencies
- Add new monitoring targets

---

**End of Operations Manual**

*Last Updated: October 20, 2025*
*System Version: 1.0.0*
*For technical architecture details, see: TECHNICAL_ARCHITECTURE.md*
