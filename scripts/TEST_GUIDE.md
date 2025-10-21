# Comprehensive System Test

This test suite validates all components of the Dark Web Intelligence System.

## What It Tests

### ✅ Infrastructure Services
1. **Environment Variables** - Validates all required settings loaded from `.env`
2. **PostgreSQL Database** - Connection, table counts, query execution
3. **Redis** - Connection to Redis and Celery broker
4. **Tor Network** - Control port, SOCKS proxy, circuit info
5. **MinIO Object Storage** - Bucket access and storage initialization

### ✅ Application Components
6. **Celery Workers & Tasks** - Worker status, registered tasks, active queues
7. **Marketplace Management** - Marketplace count, mirrors, health checks
8. **Watchlist System** - Active watchlists and pattern entries
9. **Monitoring Targets** - Target count and active status

### ✅ Functional Tests (Optional)
10. **Test Crawl** - Enqueues a crawl task (skipped if no workers/targets)
11. **Marketplace Health Check** - Enqueues health check (skipped if no workers)

## Quick Start

### Option A: PowerShell Runner (Recommended)
```powershell
cd "d:\Dark Web"
.\run-system-test.ps1
```

### Option B: Direct Python Execution
```powershell
cd "d:\Dark Web"
.\venv\Scripts\Activate.ps1
$env:URL_ENCRYPTION_KEY = "uKksV-_PZRgN6ZQJ8s-_xpk65yzYPVBHZFiRojDS9PY="
python scripts\comprehensive_system_test.py
```

## Prerequisites

Before running tests, ensure:

1. **Virtual environment created**:
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

2. **`.env` file exists** in `d:\Dark Web\` with all required variables:
   - `SECRET_KEY`
   - `DATABASE_URL`
   - `JWT_SECRET_KEY`
   - `DATA_ENCRYPTION_KEY`
   - (See `.env.example` or existing `.env`)

3. **Core services running**:
   - PostgreSQL (port 5432)
   - Redis (port 6379)
   - Tor (ports 9050, 9051)
   - MinIO (port 9000)

   Start with:
   ```powershell
   docker-compose up -d
   ```

4. **Database initialized**:
   ```powershell
   python scripts\init_db.py
   python scripts\setup_marketplace_system.py
   ```

## Understanding Results

### ✅ PASS - Test successful
- Component working correctly
- Details shown with `ℹ` prefix

### ❌ FAIL - Test failed
- Component not working
- Error message shown with `⚠` prefix

### Example Output
```
✅ PASS | PostgreSQL Database Connection
    ℹ Database connected: localhost:5432/darkweb_intel
    ℹ MonitoringTargets: 12
    ℹ Marketplaces: 14
    ℹ Watchlists: 3

❌ FAIL | Celery Workers & Tasks
    ⚠ Error: Consumer timeout (workers not running)
```

## Interpreting Results

### 100% Pass Rate (11/11)
🎉 **System fully operational!** All components working.

**Next steps:**
1. Start Celery: `.\start-marketplace-services.ps1`
2. Start API: `uvicorn backend.main:app --reload`
3. Start Flower: `celery -A backend.crawler.tasks flower --port=5555`

### 70-99% Pass Rate
⚠️ **Minor issues detected.** Most components working.

**Common causes:**
- Celery workers not running → Start workers
- No active targets → Add monitoring targets
- No marketplaces → Run `setup_marketplace_system.py`

### Below 70% Pass Rate
❌ **Critical issues!** Multiple components failing.

**Check:**
- Services running? `docker-compose ps`
- `.env` file correct?
- Database initialized? `python scripts\init_db.py`
- Virtual environment activated?

## Troubleshooting

### "Missing required environment variables"
**Fix:** Create or update `.env` file with all required keys.

### "Database connection failed"
**Fix:** 
```powershell
# Check PostgreSQL running
docker ps | Select-String postgres

# Start if not running
docker-compose up -d postgres
```

### "Redis connection failed"
**Fix:**
```powershell
# Check Redis running
docker ps | Select-String redis

# Start if not running
docker-compose up -d redis
```

### "Tor connection failed"
**Fix:**
```powershell
# Check Tor running
Get-Process | Where-Object {$_.ProcessName -eq "tor"}

# Start Tor Browser or service
# Verify control password in .env matches torrc
```

### "No Celery workers running"
**Fix:**
```powershell
# Start workers
.\start-marketplace-services.ps1
```

### "No marketplaces found"
**Fix:**
```powershell
# Seed marketplace data
python scripts\setup_marketplace_system.py
```

### "ModuleNotFoundError" or import errors
**Fix:**
```powershell
# Reinstall dependencies
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt --upgrade
```

## Manual Component Testing

If specific tests fail, test components individually:

### Test Database
```powershell
python -c "from backend.database import SessionLocal; db=SessionLocal(); print('OK'); db.close()"
```

### Test Redis
```powershell
python -c "import redis; r=redis.Redis(host='localhost',port=6379); r.ping(); print('OK')"
```

### Test Tor
```powershell
python -c "from backend.tor.controller import TorController; t=TorController(); print(t.get_circuit_info())"
```

### Test Celery Workers
```powershell
celery -A backend.crawler.tasks inspect active
celery -A backend.crawler.tasks inspect registered
```

### Test Marketplace Encryption
```powershell
$env:URL_ENCRYPTION_KEY = "uKksV-_PZRgN6ZQJ8s-_xpk65yzYPVBHZFiRojDS9PY="
python -c "from backend.database import SessionLocal; from backend.models_marketplace import Marketplace; db=SessionLocal(); m=db.query(Marketplace).first(); print(m.name, m.primary_url_decrypted); db.close()"
```

## Running Specific Tests

To run only certain tests, modify `comprehensive_system_test.py` and comment out unwanted test function calls at the bottom:

```python
# Run all tests
test_environment()
test_database()
# test_redis()  # Skip this
# test_tor()    # Skip this
test_celery()
# ... etc
```

## CI/CD Integration

Exit codes:
- `0` - All tests passed
- `1` - One or more tests failed

Use in CI pipelines:
```yaml
- name: Run System Tests
  run: python scripts/comprehensive_system_test.py
```

## Support

If tests continue to fail after troubleshooting:

1. Check logs:
   - `logs/darkweb_intel.log`
   - `logs/celery.log`
   - `logs/celery_beat.log`

2. Review documentation:
   - `INSTALLATION_GUIDE.md`
   - `TROUBLESHOOTING.md`
   - `MARKETPLACE_MIRROR_GUIDE.md`

3. Verify system requirements:
   - Python 3.9+
   - PostgreSQL 13+
   - Redis 6+
   - Tor installed

## Test Maintenance

Update tests when adding new features:

1. Add new test function following pattern:
```python
def test_new_feature():
    result = TestResult("New Feature Name")
    try:
        # Test logic here
        result.success("Details...")
    except Exception as e:
        result.fail(e)
    results.append(result)
```

2. Call test function in main execution block

3. Update this README with new test description

---

**Last Updated:** October 18, 2025  
**Version:** 1.0.0
