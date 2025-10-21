# Dark Web Intelligence System - User Guide

## Table of Contents
1. [Quick Start](#quick-start)
2. [System Architecture](#system-architecture)
3. [Configuration](#configuration)
4. [Usage Examples](#usage-examples)
5. [API Reference](#api-reference)
6. [Best Practices](#best-practices)
7. [Troubleshooting](#troubleshooting)

---

## Quick Start

### Prerequisites Installation

#### Windows
```powershell
# Install Python 3.12+
winget install Python.Python.3.12

# Install PostgreSQL
winget install PostgreSQL.PostgreSQL

# Install Redis (via Memurai)
winget install Memurai.Memurai-Developer

# Install Tor Browser (or Tor Expert Bundle)
# Download from: https://www.torproject.org/download/
```

#### Running the Setup Script
```powershell
# Clone and navigate to project
cd "d:\Dark Web"

# Run quick start script
python scripts\quickstart.py
```

This script will:
- ✓ Check Python version
- ✓ Install all dependencies
- ✓ Create necessary directories
- ✓ Initialize the database
- ✓ Download NLP models
- ✓ Create default admin user

---

## System Architecture

### Components Overview

```
┌─────────────────┐
│  Web Dashboard  │ ← User Interface (React)
└────────┬────────┘
         │
┌────────┴────────┐
│   FastAPI API   │ ← REST API & WebSockets
└────────┬────────┘
         │
    ┌────┴────┬──────────┬─────────────┐
    │         │          │             │
┌───┴───┐ ┌──┴──┐  ┌────┴─────┐  ┌───┴────┐
│Crawler│ │ NLP │  │Alerting  │  │Storage │
│Engine │ │Class│  │Service   │  │(S3/Minio)
└───────┘ └─────┘  └──────────┘  └────────┘
```

### Data Flow

1. **Crawling**: Tor-enabled crawler visits .onion sites
2. **Pattern Matching**: Aho-Corasick algorithm scans for watchlist patterns
3. **Evidence Capture**: Screenshots & HTML archived to object storage
4. **NLP Classification**: BERT/RoBERTa models classify threat level
5. **Alerting**: Multi-channel notifications sent to analysts
6. **Analysis**: Dashboard provides real-time insights

---

## Configuration

### Environment Variables (.env)

#### Core Settings
```bash
# Application
APP_NAME="Dark Web Intelligence System"
SECRET_KEY=your-secret-key-here-change-this
DEBUG=False  # Set to False in production

# Database
DATABASE_URL=postgresql://user:password@localhost:5432/darkweb_intel

# Redis
REDIS_URL=redis://localhost:6379/0

# Tor
TOR_SOCKS_PORT=9050
TOR_CONTROL_PORT=9051
TOR_CIRCUIT_RENEWAL_INTERVAL=600  # seconds
```

#### Crawler Settings
```bash
CRAWL_DELAY_MIN=2
CRAWL_DELAY_MAX=5
CONCURRENT_CRAWLERS=10
HEADLESS_BROWSER=True
```

#### NLP Configuration
```bash
NLP_MODEL_PATH=models/cyberbert
NLP_USE_GPU=False  # Set True if GPU available
CLASSIFICATION_CONFIDENCE_THRESHOLD=0.7
```

#### Alert Configuration
```bash
# Email (SendGrid)
SENDGRID_API_KEY=your-sendgrid-key
EMAIL_FROM=alerts@yourdomain.com

# SMTP (Alternative)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password

# Webhooks
WEBHOOK_ENDPOINTS=https://your-siem.com/api/alerts
```

---

## Usage Examples

### 1. Starting the System

#### Using Docker Compose (Recommended)
```powershell
docker-compose up -d
```

#### Manual Start
```powershell
# Terminal 1: Start API
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000

# Terminal 2: Start Celery Worker
celery -A backend.crawler.tasks worker --loglevel=info -Q crawler_queue

# Terminal 3: Start NLP Worker
celery -A backend.nlp.tasks worker --loglevel=info -Q nlp_queue

# Terminal 4: Start Scheduler
celery -A backend.crawler.tasks beat --loglevel=info
```

### 2. Adding Monitoring Targets (via API)

```python
import requests

API_URL = "http://localhost:8000/api/v1"

# Login
login_response = requests.post(
    f"{API_URL}/auth/login",
    data={"username": "admin", "password": "Admin@123456"}
)
token = login_response.json()["access_token"]

headers = {"Authorization": f"Bearer {token}"}

# Add a dark web marketplace
target_data = {
    "url": "http://darkmarketonion/",
    "name": "Dark Market Example",
    "target_type": "marketplace",
    "description": "Example dark web marketplace",
    "crawl_frequency": 3600,  # Every hour
    "is_active": True
}

response = requests.post(
    f"{API_URL}/targets",
    json=target_data,
    headers=headers
)
print(f"Target added: {response.json()}")
```

### 3. Creating Watchlists

```python
# Create watchlist with patterns
watchlist_data = {
    "name": "University Credentials Monitor",
    "description": "Monitor for leaked university credentials",
    "priority": 5,
    "is_shared": False,
    "patterns": [
        {
            "pattern_type": "keyword",
            "pattern_value": "university.edu admin",
            "case_sensitive": False
        },
        {
            "pattern_type": "regex",
            "pattern_value": r"\b[\w\.-]+@\w+\.edu\b",
            "case_sensitive": False,
            "notes": "University email addresses"
        },
        {
            "pattern_type": "wildcard",
            "pattern_value": "vpn credentials*",
            "case_sensitive": False
        }
    ]
}

response = requests.post(
    f"{API_URL}/watchlists",
    json=watchlist_data,
    headers=headers
)
print(f"Watchlist created: {response.json()}")
```

### 4. Monitoring Alerts

```python
# Get recent alerts
response = requests.get(
    f"{API_URL}/alerts?status=new&limit=10",
    headers=headers
)

for alert in response.json():
    print(f"Alert #{alert['id']}: {alert['title']}")
    print(f"  Severity: {alert['severity']}")
    print(f"  Finding: {alert['finding_id']}")
    print(f"  Created: {alert['created_at']}")
```

### 5. Viewing Evidence

```python
# Get finding with evidence
finding_id = 123
response = requests.get(
    f"{API_URL}/evidence/{finding_id}",
    headers=headers
)

evidence = response.json()

# Get presigned URL for screenshot
screenshot_url = evidence['screenshot_url']
print(f"Screenshot: {screenshot_url}")

# Download screenshot
screenshot_response = requests.get(screenshot_url)
with open('evidence_screenshot.png', 'wb') as f:
    f.write(screenshot_response.content)
```

---

## API Reference

### Authentication Endpoints

#### POST /api/v1/auth/register
Register new user
```json
{
  "username": "analyst1",
  "email": "analyst@org.com",
  "password": "SecurePass123!",
  "full_name": "John Analyst",
  "role": "analyst"
}
```

#### POST /api/v1/auth/login
Login and get JWT token
```json
{
  "username": "admin",
  "password": "Admin@123456"
}
```

### Watchlist Endpoints

#### GET /api/v1/watchlists
List all watchlists

#### POST /api/v1/watchlists
Create new watchlist

#### GET /api/v1/watchlists/{id}
Get specific watchlist

#### DELETE /api/v1/watchlists/{id}
Delete watchlist

### Target Endpoints

#### GET /api/v1/targets
List monitoring targets

#### POST /api/v1/targets
Add new target

#### PUT /api/v1/targets/{id}
Update target

#### DELETE /api/v1/targets/{id}
Remove target

### Alert Endpoints

#### GET /api/v1/alerts
List alerts (with filters)
- `?status=new` - Filter by status
- `?severity=critical` - Filter by severity
- `?assigned_to=user_id` - Filter by assignee

#### PUT /api/v1/alerts/{id}/status
Update alert status

---

## Best Practices

### Security

1. **Change Default Credentials**
   ```python
   # Immediately change admin password
   # Use strong passwords (min 12 chars, special chars)
   ```

2. **Use HTTPS in Production**
   ```bash
   # Configure nginx with SSL/TLS
   # Use Let's Encrypt certificates
   ```

3. **Rotate Secrets Regularly**
   ```bash
   # Rotate SECRET_KEY, JWT_SECRET_KEY
   # Rotate API keys monthly
   ```

### Performance

1. **Tune Crawler Concurrency**
   ```bash
   CONCURRENT_CRAWLERS=10  # Adjust based on resources
   ```

2. **Optimize NLP Batch Size**
   ```bash
   NLP_BATCH_SIZE=8  # Increase with more RAM/GPU
   ```

3. **Database Indexing**
   ```sql
   -- Monitor slow queries
   -- Add indexes as needed
   ```

### Operational

1. **Monitor Tor Circuit Health**
   ```python
   from backend.tor.controller import get_tor_controller
   
   controller = get_tor_controller()
   if not controller.check_tor_connection():
       controller.renew_circuit(force=True)
   ```

2. **Regular Evidence Cleanup**
   ```bash
   # Configure retention policy
   EVIDENCE_RETENTION_DAYS=365
   AUTO_CLEANUP_ENABLED=True
   ```

3. **Backup Database Daily**
   ```bash
   pg_dump darkweb_intel > backup_$(date +%Y%m%d).sql
   ```

---

## Troubleshooting

### Common Issues

#### Tor Connection Failed
```
Error: Failed to connect to Tor control port
```
**Solution:**
1. Ensure Tor is running
2. Check control port (9051) is accessible
3. Verify control password in .env

```powershell
# Test Tor manually
curl --socks5-hostname 127.0.0.1:9050 https://check.torproject.org
```

#### Database Connection Error
```
Error: could not connect to server
```
**Solution:**
1. Verify PostgreSQL is running
2. Check DATABASE_URL in .env
3. Ensure database exists

```powershell
# Create database manually
psql -U postgres
CREATE DATABASE darkweb_intel;
CREATE USER darkweb_user WITH PASSWORD 'secure_password';
GRANT ALL PRIVILEGES ON DATABASE darkweb_intel TO darkweb_user;
```

#### Celery Worker Not Starting
```
Error: Cannot connect to redis
```
**Solution:**
1. Check Redis is running
2. Verify REDIS_URL in .env

```powershell
# Test Redis
redis-cli ping
```

#### Screenshots Not Saving
```
Error: Failed to save screenshot
```
**Solution:**
1. Check MinIO/S3 configuration
2. Verify buckets exist
3. Check storage credentials

```python
# Test storage manually
from backend.storage.object_store import storage
await storage.initialize()
```

#### NLP Model Loading Error
```
Error: Failed to load NLP model
```
**Solution:**
1. Run model download script
```powershell
python scripts/download_models.py
```
2. Check model path exists: `models/cyberbert/`
3. Verify sufficient disk space

### Debug Mode

Enable detailed logging:
```bash
LOG_LEVEL=DEBUG
DEBUG=True
```

View logs:
```powershell
# API logs
tail -f logs/darkweb_intel.log

# Celery logs
tail -f logs/celery.log

# Audit logs
tail -f logs/audit.log
```

---

## Support & Resources

- **Documentation**: See README.md
- **API Docs**: http://localhost:8000/docs
- **Monitoring**: http://localhost:5555 (Flower)
- **Metrics**: http://localhost:9090 (Prometheus)
- **Dashboards**: http://localhost:3001 (Grafana)

---

**Legal Notice**: This system is for authorized research and defensive cybersecurity operations only. Ensure compliance with all applicable laws and regulations.
