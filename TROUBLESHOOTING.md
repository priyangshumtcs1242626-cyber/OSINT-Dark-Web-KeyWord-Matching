# Troubleshooting Guide

## Common Issues and Solutions

---

## Installation & Setup Issues

### Issue: Python Package Installation Fails

**Symptoms:**
```
ERROR: Could not install packages due to an OSError
```

**Solutions:**
1. **Run as Administrator** (Windows)
   ```powershell
   # Right-click PowerShell → "Run as Administrator"
   pip install -r requirements.txt
   ```

2. **Use Virtual Environment**
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

3. **Install Build Tools**
   ```powershell
   # Install Microsoft C++ Build Tools
   winget install Microsoft.VisualStudio.2022.BuildTools
   ```

---

### Issue: Tor Service Not Running

**Symptoms:**
```
Error: Failed to connect to Tor control port
ConnectionRefusedError: [WinError 10061]
```

**Solutions:**

1. **Install Tor**
   - Download from: https://www.torproject.org/download/
   - Or use Tor Expert Bundle

2. **Configure Tor**
   Edit `torrc` file:
   ```
   ControlPort 9051
   CookieAuthentication 1
   SocksPort 9050
   ```

3. **Start Tor Service**
   ```powershell
   # If installed as service
   sc start tor
   
   # Or run manually
   tor.exe -f torrc
   ```

4. **Test Tor Connection**
   ```powershell
   curl --socks5-hostname 127.0.0.1:9050 https://check.torproject.org/api/ip
   ```

---

### Issue: PostgreSQL Connection Failed

**Symptoms:**
```
sqlalchemy.exc.OperationalError: could not connect to server
psycopg2.OperationalError: connection to server failed
```

**Solutions:**

1. **Verify PostgreSQL is Running**
   ```powershell
   # Check service status
   sc query postgresql-x64-15
   
   # Start if stopped
   sc start postgresql-x64-15
   ```

2. **Check Connection Settings**
   Edit `.env`:
   ```bash
   DATABASE_URL=postgresql://darkweb_user:secure_password@localhost:5432/darkweb_intel
   ```

3. **Create Database and User**
   ```powershell
   psql -U postgres
   ```
   ```sql
   CREATE DATABASE darkweb_intel;
   CREATE USER darkweb_user WITH PASSWORD 'secure_password';
   GRANT ALL PRIVILEGES ON DATABASE darkweb_intel TO darkweb_user;
   \q
   ```

4. **Test Connection**
   ```powershell
   psql -U darkweb_user -d darkweb_intel -h localhost
   ```

---

### Issue: Redis Connection Failed

**Symptoms:**
```
redis.exceptions.ConnectionError: Error connecting to Redis
```

**Solutions:**

1. **Install Redis (Memurai on Windows)**
   ```powershell
   winget install Memurai.Memurai-Developer
   ```

2. **Start Redis Service**
   ```powershell
   sc start memurai
   ```

3. **Test Redis**
   ```powershell
   redis-cli ping
   # Should return: PONG
   ```

4. **Check Configuration**
   Edit `.env`:
   ```bash
   REDIS_URL=redis://localhost:6379/0
   ```

---

## Runtime Issues

### Issue: Celery Worker Won't Start

**Symptoms:**
```
[ERROR/MainProcess] consumer: Cannot connect to redis://localhost:6379/1
```

**Solutions:**

1. **Verify Redis is Running**
   ```powershell
   redis-cli ping
   ```

2. **Check Celery Configuration**
   Edit `.env`:
   ```bash
   CELERY_BROKER_URL=redis://localhost:6379/1
   CELERY_RESULT_BACKEND=redis://localhost:6379/2
   ```

3. **Start with Verbose Logging**
   ```powershell
   celery -A backend.crawler.tasks worker --loglevel=debug
   ```

4. **Clear Redis Queue** (if stuck)
   ```powershell
   redis-cli FLUSHDB
   ```

---

### Issue: Selenium/Geckodriver Not Found

**Symptoms:**
```
selenium.common.exceptions.WebDriverException: geckodriver not found
```

**Solutions:**

1. **Install Geckodriver**
   ```powershell
   # Download from: https://github.com/mozilla/geckodriver/releases
   # Extract to: C:\Windows\System32\ or add to PATH
   ```

2. **Or Use WebDriver Manager** (already in requirements)
   ```python
   from webdriver_manager.firefox import GeckoDriverManager
   # Automatically downloads driver
   ```

3. **Verify Installation**
   ```powershell
   geckodriver --version
   ```

---

### Issue: Screenshots Not Saving

**Symptoms:**
```
Error: Failed to save screenshot
S3Error: Bucket does not exist
```

**Solutions:**

1. **Initialize MinIO**
   ```powershell
   # Start MinIO
   docker run -p 9000:9000 -p 9001:9001 minio/minio server /data --console-address ":9001"
   ```

2. **Create Buckets Manually**
   - Access: http://localhost:9001
   - Login: minioadmin / minioadmin
   - Create buckets:
     - `darkweb-screenshots`
     - `darkweb-html`

3. **Check Configuration**
   Edit `.env`:
   ```bash
   STORAGE_TYPE=minio
   STORAGE_ENDPOINT=localhost:9000
   STORAGE_ACCESS_KEY=minioadmin
   STORAGE_SECRET_KEY=minioadmin
   ```

---

### Issue: NLP Model Not Found

**Symptoms:**
```
OSError: models/cyberbert does not appear to be a valid directory
```

**Solutions:**

1. **Download Models**
   ```powershell
   python scripts\download_models.py
   ```

2. **Verify Model Path**
   ```powershell
   ls models\cyberbert\
   # Should contain: config.json, pytorch_model.bin, tokenizer files
   ```

3. **Manual Download** (if script fails)
   ```python
   from transformers import AutoTokenizer, AutoModelForSequenceClassification
   
   model_name = "bert-base-uncased"
   tokenizer = AutoTokenizer.from_pretrained(model_name)
   model = AutoModelForSequenceClassification.from_pretrained(model_name)
   
   tokenizer.save_pretrained("models/cyberbert")
   model.save_pretrained("models/cyberbert")
   ```

---

## Tor-Specific Issues

### Issue: Tor Circuit Not Renewing

**Symptoms:**
```
Warning: Circuit renewal failed
Error: NEWNYM signal timeout
```

**Solutions:**

1. **Check Control Port Password**
   Edit `.env`:
   ```bash
   TOR_CONTROL_PASSWORD=yourpassword
   ```

2. **Wait for NEWNYM Timeout**
   Tor enforces a 10-second minimum between circuit renewals.

3. **Restart Tor**
   ```powershell
   sc stop tor
   sc start tor
   ```

---

### Issue: Blocked by .onion Site

**Symptoms:**
```
HTTP 403 Forbidden
Cloudflare challenge page detected
```

**Solutions:**

1. **Renew Tor Circuit**
   ```python
   from backend.tor.controller import get_tor_controller
   controller = get_tor_controller()
   controller.renew_circuit(force=True)
   ```

2. **Increase Crawl Delays**
   Edit `.env`:
   ```bash
   CRAWL_DELAY_MIN=5
   CRAWL_DELAY_MAX=10
   ```

3. **Rotate User Agents**
   Already enabled by default.

4. **Handle CAPTCHA**
   - Currently detects CAPTCHAs
   - Future: Integrate 2Captcha/Anti-Captcha

---

## API Issues

### Issue: JWT Token Invalid

**Symptoms:**
```
401 Unauthorized: Could not validate credentials
```

**Solutions:**

1. **Re-login to Get Fresh Token**
   ```python
   response = requests.post(
       "http://localhost:8000/api/v1/auth/login",
       data={"username": "admin", "password": "Admin@123456"}
   )
   token = response.json()["access_token"]
   ```

2. **Check Token Expiry**
   Default: 60 minutes. Adjust in `.env`:
   ```bash
   JWT_ACCESS_TOKEN_EXPIRE_MINUTES=120
   ```

3. **Verify Secret Key Hasn't Changed**
   `.env` must have consistent `JWT_SECRET_KEY`

---

### Issue: Rate Limited

**Symptoms:**
```
429 Too Many Requests: Rate limit exceeded
```

**Solutions:**

1. **Wait 60 Seconds** (rate limit window)

2. **Increase Limit**
   Edit `.env`:
   ```bash
   RATE_LIMIT_PER_MINUTE=120
   ```

3. **Disable Rate Limiting** (development only)
   ```bash
   RATE_LIMIT_ENABLED=False
   ```

---

## Docker Issues

### Issue: Docker Compose Fails

**Symptoms:**
```
ERROR: Couldn't connect to Docker daemon
```

**Solutions:**

1. **Start Docker Desktop**
   ```powershell
   # Ensure Docker Desktop is running
   ```

2. **Run as Administrator**

3. **Check Docker Version**
   ```powershell
   docker --version
   docker-compose --version
   ```

---

### Issue: Container Won't Start

**Symptoms:**
```
Container exited with code 1
```

**Solutions:**

1. **Check Logs**
   ```powershell
   docker-compose logs backend
   docker-compose logs postgres
   ```

2. **Rebuild Containers**
   ```powershell
   docker-compose down
   docker-compose build --no-cache
   docker-compose up -d
   ```

3. **Check Port Conflicts**
   ```powershell
   netstat -ano | findstr :8000
   # Kill process if port in use
   ```

---

## Performance Issues

### Issue: Slow Crawling

**Symptoms:**
- Crawls taking >5 minutes per page
- High CPU usage

**Solutions:**

1. **Disable Screenshot for Faster Crawling**
   Modify crawler code or reduce screenshot quality.

2. **Increase Concurrent Crawlers**
   Edit `.env`:
   ```bash
   CONCURRENT_CRAWLERS=20
   ```

3. **Use Faster Tor Circuits**
   ```bash
   TOR_CIRCUIT_RENEWAL_INTERVAL=300  # 5 minutes
   ```

4. **Optimize Database Queries**
   Add indexes as needed.

---

### Issue: High Memory Usage

**Symptoms:**
- System running out of RAM
- OOM errors

**Solutions:**

1. **Reduce NLP Batch Size**
   Edit `.env`:
   ```bash
   NLP_BATCH_SIZE=4
   ```

2. **Limit Celery Concurrency**
   ```powershell
   celery -A backend.crawler.tasks worker --concurrency=3
   ```

3. **Enable GPU for NLP** (if available)
   ```bash
   NLP_USE_GPU=True
   ```

---

## Database Issues

### Issue: Database Migration Failed

**Symptoms:**
```
alembic.util.exc.CommandError: Target database is not up to date
```

**Solutions:**

1. **Run Migration**
   ```powershell
   alembic upgrade head
   ```

2. **Re-initialize Database**
   ```powershell
   python scripts\init_db.py
   ```

---

### Issue: Slow Queries

**Symptoms:**
- API responses taking >5 seconds
- High database CPU

**Solutions:**

1. **Add Indexes**
   Already defined in models, ensure they're created.

2. **Optimize Watchlist Queries**
   ```sql
   CREATE INDEX idx_finding_discovered ON findings(discovered_at DESC);
   ```

3. **Use Database Connection Pooling**
   Already configured in `database.py`.

---

## Debugging Tips

### Enable Debug Logging

Edit `.env`:
```bash
LOG_LEVEL=DEBUG
DEBUG=True
```

### Check Logs

```powershell
# API logs
type logs\darkweb_intel.log

# Celery logs
celery -A backend.crawler.tasks worker --loglevel=debug

# Audit logs
type logs\audit.log
```

### Test Individual Components

```python
# Test Tor
from backend.tor.controller import get_tor_controller
controller = get_tor_controller()
print(controller.check_tor_connection())

# Test Database
from backend.database import SessionLocal
db = SessionLocal()
db.execute("SELECT 1")

# Test Crawler
from backend.crawler.engine import DarkWebCrawler
crawler = DarkWebCrawler("https://www.torproject.org")
result = crawler.crawl()
print(result)

# Test NLP
from backend.nlp.classifier import get_classifier
classifier = get_classifier()
result = classifier.classify("selling admin credentials for university.edu")
print(result)
```

---

## Still Having Issues?

1. **Check Project Documentation**
   - README.md
   - USAGE_GUIDE.md
   - IMPLEMENTATION_SUMMARY.md

2. **Review Code Comments**
   Extensive inline documentation

3. **Check API Docs**
   http://localhost:8000/docs

4. **Enable Verbose Logging**
   Set `LOG_LEVEL=DEBUG`

5. **Isolate the Problem**
   Test components individually

---

## Getting Help

- **Check logs** in `logs/` directory
- **Review health endpoint**: http://localhost:8000/health
- **Monitor Flower**: http://localhost:5555
- **Check Prometheus**: http://localhost:9090

---

**Last Updated**: October 2025
