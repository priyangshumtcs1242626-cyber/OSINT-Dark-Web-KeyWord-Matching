# Quick Reference Guide
## Dark Web Intelligence & Monitoring System

**Version:** 1.0.0  
**Last Updated:** October 2025

---

## Installation Options

### Option 1: Automated Installation (Recommended)
```powershell
# Run as Administrator
.\install.ps1
```
Installs everything: Python, PostgreSQL, Redis, Tor, MinIO, Docker, and all dependencies.

### Option 2: Quick Install (Prerequisites Ready)
```powershell
.\quick-install.ps1
```
For systems with Python, PostgreSQL, and Redis already installed.

### Option 3: Docker Only
```powershell
.\quick-install.ps1 -DockerOnly
docker-compose up -d
```
Uses Docker for all services.

### Option 4: Manual Installation
See **INSTALLATION_GUIDE.md** for detailed step-by-step instructions.

---

## Starting the System

### Docker Compose (Recommended)
```powershell
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f backend

# Check status
docker-compose ps

# Stop all services
docker-compose down
```

### Manual Start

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
celery -A backend.crawler.tasks worker -Q crawler_queue --pool=solo --concurrency=5 --loglevel=info
```

**Terminal 3 - NLP Worker:**
```powershell
cd "D:\Dark Web"
.\venv\Scripts\Activate.ps1
celery -A backend.nlp.tasks worker -Q nlp_queue --pool=solo --concurrency=3 --loglevel=info
```

**Terminal 4 - Scheduler:**
```powershell
cd "D:\Dark Web"
.\venv\Scripts\Activate.ps1
celery -A backend.crawler.tasks beat --loglevel=info
```

**Terminal 5 - Flower (Optional):**
```powershell
cd "D:\Dark Web"
.\venv\Scripts\Activate.ps1
celery -A backend.crawler.tasks flower --port=5555
```

---

## Access Points

| Service | URL | Credentials |
|---------|-----|-------------|
| **API Documentation** | http://localhost:8000/docs | - |
| **Health Check** | http://localhost:8000/health | - |
| **API Login** | http://localhost:8000/api/v1/auth/login | admin / Admin@123456 |
| **Flower (Celery)** | http://localhost:5555 | - |
| **MinIO Console** | http://localhost:9001 | minioadmin / minioadmin123 |
| **Grafana** | http://localhost:3001 | admin / admin |
| **Prometheus** | http://localhost:9090 | - |

---

## Common Commands

### Database

```powershell
# Initialize database
python scripts\init_db.py

# Connect to database
psql -U darkweb_user -d darkweb_intel -h localhost

# Backup database
pg_dump -U darkweb_user darkweb_intel > backup.sql

# Restore database
psql -U darkweb_user darkweb_intel < backup.sql
```

### NLP Models

```powershell
# Download models
python scripts\download_models.py

# Check models
ls models\cyberbert
```

### Logs

```powershell
# View application logs
Get-Content logs\darkweb_intel.log -Tail 50 -Wait

# View audit logs
Get-Content logs\audit.log -Tail 50

# View Celery logs
Get-Content logs\celery_*.log -Tail 50
```

### Services

```powershell
# Check Windows services
Get-Service postgresql*, Memurai, tor, MinIO

# Start service
Start-Service postgresql-x64-15

# Restart service
Restart-Service Memurai

# Stop service
Stop-Service tor
```

### Docker

```powershell
# View running containers
docker ps

# View all containers
docker ps -a

# View logs for specific container
docker logs backend

# Restart container
docker restart backend

# Execute command in container
docker exec -it backend bash

# Clean up
docker system prune -a --volumes
```

### Testing

```powershell
# Verify installation
.\verify-install.ps1 -Detailed

# Test API health
Invoke-WebRequest http://localhost:8000/health

# Test database connection
python -c "from backend.database import SessionLocal; db = SessionLocal(); print('DB OK'); db.close()"

# Test Redis connection
python -c "from backend.utils.redis_client import RedisClient; r = RedisClient(); r.ping(); print('Redis OK')"

# Test Tor connection
curl --socks5-hostname 127.0.0.1:9050 https://check.torproject.org/api/ip
```

---

## API Quick Start

### 1. Login and Get Token

```powershell
$response = Invoke-RestMethod -Uri "http://localhost:8000/api/v1/auth/login" `
  -Method Post `
  -ContentType "application/x-www-form-urlencoded" `
  -Body "username=admin&password=Admin@123456"

$token = $response.access_token
```

### 2. Create Watchlist

```powershell
$headers = @{
    "Authorization" = "Bearer $token"
    "Content-Type" = "application/json"
}

$watchlist = @{
    name = "Credentials Monitor"
    description = "Track credential leaks"
    priority = "high"
    patterns = @(
        @{
            pattern_type = "keyword"
            pattern_value = "password"
            case_sensitive = $false
        },
        @{
            pattern_type = "regex"
            pattern_value = "[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"
        }
    )
} | ConvertTo-Json -Depth 3

Invoke-RestMethod -Uri "http://localhost:8000/api/v1/watchlists" `
  -Method Post `
  -Headers $headers `
  -Body $watchlist
```

### 3. Create Monitoring Target

```powershell
$target = @{
    url = "http://exampleonion.onion/forum"
    target_type = "forum"
    crawl_frequency = 60
    is_active = $true
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:8000/api/v1/targets" `
  -Method Post `
  -Headers $headers `
  -Body $target
```

### 4. List Alerts

```powershell
Invoke-RestMethod -Uri "http://localhost:8000/api/v1/alerts?severity=high" `
  -Headers $headers
```

---

## Configuration Files

| File | Purpose |
|------|---------|
| `.env` | Main configuration (secrets, database, services) |
| `docker-compose.yml` | Docker service orchestration |
| `requirements.txt` | Python dependencies |
| `.gitignore` | Git exclusions |
| `torrc` | Tor configuration (C:\Tor\torrc) |

### Critical .env Variables

```bash
# Security (MUST CHANGE!)
SECRET_KEY=<your-secret-key>
JWT_SECRET_KEY=<your-jwt-secret>
DATA_ENCRYPTION_KEY=<your-encryption-key>

# Database
DATABASE_URL=postgresql://darkweb_user:password@localhost:5432/darkweb_intel

# Redis
REDIS_URL=redis://localhost:6379/0

# Tor
TOR_SOCKS_PORT=9050
TOR_CONTROL_PORT=9051

# MinIO/S3
MINIO_ENDPOINT=localhost:9000
MINIO_ACCESS_KEY=minioadmin
MINIO_SECRET_KEY=minioadmin123

# NLP
NLP_MODEL_TYPE=cyberbert
NLP_USE_GPU=False
```

---

## Troubleshooting Quick Fixes

### PostgreSQL Won't Start
```powershell
# Check logs
Get-Content "C:\Program Files\PostgreSQL\15\data\log\*" -Tail 50

# Restart service
Restart-Service postgresql-x64-15
```

### Redis Connection Failed
```powershell
# Start Memurai
Start-Service Memurai

# Or use Docker
docker run -d -p 6379:6379 redis:7-alpine
```

### Tor Not Connecting
```powershell
# Restart Tor service
Restart-Service tor

# Check logs
Get-Content "C:\Tor\Data\tor.log" -Tail 50

# Test connection
curl --socks5-hostname 127.0.0.1:9050 https://check.torproject.org/api/ip
```

### Celery Workers Not Processing
```powershell
# Check Flower
# Open: http://localhost:5555

# Restart workers
docker-compose restart celery_crawler celery_nlp

# Or manually
celery -A backend.crawler.tasks worker -Q crawler_queue --pool=solo
```

### Database Connection Refused
```bash
# Check .env DATABASE_URL
# Should be: postgresql://user:password@localhost:5432/dbname

# Test connection
psql -U darkweb_user -d darkweb_intel -h localhost
```

### Import Errors
```powershell
# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Reinstall packages
pip install -r requirements.txt --force-reinstall
```

---

## Performance Tuning

### For High Volume Crawling
```bash
# In .env
CONCURRENT_CRAWLERS=10
CRAWLER_POOL_SIZE=20
CELERY_CRAWLER_CONCURRENCY=10
```

### For Better NLP Performance
```bash
# In .env (if you have GPU)
NLP_USE_GPU=True
NLP_BATCH_SIZE=32

# Use ONNX Runtime
NLP_USE_ONNX=True
```

### For Large Databases
```sql
-- In PostgreSQL
CREATE INDEX CONCURRENTLY idx_findings_discovered 
  ON findings(discovered_at DESC);

CREATE INDEX CONCURRENTLY idx_findings_target 
  ON findings(target_id, discovered_at DESC);
```

---

## Security Checklist

- [ ] Change default admin password
- [ ] Set strong SECRET_KEY, JWT_SECRET_KEY
- [ ] Enable HTTPS/TLS (configure Nginx)
- [ ] Restrict database network access
- [ ] Use firewall rules for ports
- [ ] Enable audit logging
- [ ] Configure data retention policies
- [ ] Review LEGAL_NOTICE.md
- [ ] Obtain proper authorization
- [ ] Set up backup procedures

---

## Daily Operations

### Morning Checks
```powershell
# 1. Check services
Get-Service postgresql*, Memurai, tor, MinIO

# 2. Check health
Invoke-WebRequest http://localhost:8000/health

# 3. Review alerts
# API: http://localhost:8000/docs → /api/v1/alerts

# 4. Check logs for errors
Get-Content logs\darkweb_intel.log -Tail 100 | Select-String "ERROR"
```

### Weekly Maintenance
```powershell
# 1. Backup database
pg_dump -U darkweb_user darkweb_intel > "backup_$(Get-Date -Format 'yyyyMMdd').sql"

# 2. Review findings
# Via API: GET /api/v1/findings?limit=100

# 3. Clean old evidence (if policy allows)
# Run cleanup script when available

# 4. Check disk space
Get-PSDrive C

# 5. Review system metrics
# Grafana: http://localhost:3001
```

---

## Documentation Index

| Document | Purpose |
|----------|---------|
| **README.md** | Project overview and quick start |
| **INSTALLATION_GUIDE.md** | Complete installation instructions |
| **USAGE_GUIDE.md** | Detailed usage and API examples |
| **DEPLOYMENT_CHECKLIST.md** | Production deployment steps |
| **TROUBLESHOOTING.md** | Common issues and solutions |
| **LEGAL_NOTICE.md** | Legal requirements and ethics |
| **PROJECT_STRUCTURE.md** | Architecture and file organization |
| **IMPLEMENTATION_SUMMARY.md** | Technical achievements |
| **QUICK_REFERENCE.md** | This document |

---

## Support Resources

### In Case of Issues

1. **Check logs**: `logs\darkweb_intel.log`
2. **Run verification**: `.\verify-install.ps1 -Detailed`
3. **Check TROUBLESHOOTING.md**
4. **Review service logs**: `Get-Service -Name *dark* | Format-List *`
5. **Check API health**: http://localhost:8000/health

### Useful Links

- **Tor Project**: https://www.torproject.org/
- **FastAPI Docs**: https://fastapi.tiangolo.com/
- **Celery Docs**: https://docs.celeryproject.org/
- **Transformers**: https://huggingface.co/docs/transformers/
- **PostgreSQL**: https://www.postgresql.org/docs/

---

## Quick Commands Cheat Sheet

```powershell
# START
docker-compose up -d                    # Start all with Docker
uvicorn backend.main:app --reload      # Start API only

# STOP
docker-compose down                     # Stop Docker services
Ctrl+C                                  # Stop manual services

# STATUS
docker-compose ps                       # Docker status
Get-Service postgresql*, Memurai, tor  # Windows services
Invoke-WebRequest http://localhost:8000/health  # API health

# LOGS
docker-compose logs -f backend         # Docker logs
Get-Content logs\darkweb_intel.log -Tail 50 -Wait  # App logs

# DATABASE
psql -U darkweb_user -d darkweb_intel  # Connect
python scripts\init_db.py               # Initialize
pg_dump -U darkweb_user darkweb_intel > backup.sql  # Backup

# VERIFY
.\verify-install.ps1                    # Check installation
Invoke-WebRequest http://localhost:8000/docs  # API docs

# TROUBLESHOOT
docker-compose restart backend          # Restart service
Restart-Service postgresql-x64-15       # Restart PostgreSQL
Get-Content logs\darkweb_intel.log | Select-String "ERROR"  # Find errors
```

---

**For detailed information, always refer to the specific documentation files.**

**Remember:** This is a research and security tool. Ensure you have proper authorization before monitoring any websites or services. Review LEGAL_NOTICE.md for compliance requirements.
