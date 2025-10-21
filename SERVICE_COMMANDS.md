# Dark Web Monitor - Quick Service Commands

## Prerequisites
- NSSM installed: `choco install nssm` or download from https://nssm.cc/download
- Run PowerShell as **Administrator**

---

## Installation (One-Time Setup)

```powershell
# Navigate to workspace
cd "D:\Dark Web"

# Install all services at once
.\scripts\install_all_services.ps1

# Or install individually:
.\scripts\install_beat_service.ps1      # Scheduler
.\scripts\install_crawler_service.ps1   # Crawler worker
.\scripts\install_nlp_service.ps1       # NLP worker
```

---

## Service Management

### View Status
```powershell
# Check all Dark Web services
Get-Service DarkWeb*

# Detailed status
Get-Service DarkWeb* | Format-Table -AutoSize
```

### Start Services
```powershell
# Start all services
Start-Service DarkWebBeat
Start-Service DarkWebCrawler
Start-Service DarkWebNLP

# Or using NSSM
nssm start DarkWebBeat
nssm start DarkWebCrawler
nssm start DarkWebNLP
```

### Stop Services
```powershell
# Stop all services
Stop-Service DarkWebBeat
Stop-Service DarkWebCrawler
Stop-Service DarkWebNLP

# Or using NSSM
nssm stop DarkWebBeat
nssm stop DarkWebCrawler
nssm stop DarkWebNLP
```

### Restart Services
```powershell
# Restart all services (e.g., after code changes)
Restart-Service DarkWebBeat
Restart-Service DarkWebCrawler
Restart-Service DarkWebNLP

# Or using NSSM
nssm restart DarkWebBeat
nssm restart DarkWebCrawler
nssm restart DarkWebNLP
```

---

## Monitoring & Logs

### View Live Logs
```powershell
# Beat scheduler logs
Get-Content "D:\Dark Web\logs\beat.log" -Tail 50 -Wait

# Crawler worker logs
Get-Content "D:\Dark Web\logs\crawler.log" -Tail 50 -Wait

# NLP worker logs
Get-Content "D:\Dark Web\logs\nlp.log" -Tail 50 -Wait

# Error logs
Get-Content "D:\Dark Web\logs\crawler_error.log" -Tail 20
```

### Health Check
```powershell
# Activate venv
.\venv\Scripts\Activate.ps1

# One-time health check
.\scripts\monitor_services.ps1 -RunOnce -Verbose

# Health check with auto-restart
.\scripts\monitor_services.ps1 -RunOnce -RestartIfUnhealthy -Verbose

# Continuous monitoring (Ctrl+C to stop)
.\scripts\monitor_services.ps1 -RestartIfUnhealthy -Verbose
```

### Celery Inspection
```powershell
# Activate venv
.\venv\Scripts\Activate.ps1

# Check workers are alive
celery -A backend.crawler.tasks inspect ping

# View registered tasks
celery -A backend.crawler.tasks inspect registered

# View active queues
celery -A backend.crawler.tasks inspect active_queues

# View active tasks
celery -A backend.crawler.tasks inspect active

# View worker stats
celery -A backend.crawler.tasks inspect stats
```

---

## Database & Data

### Check Recent Crawls
```powershell
.\venv\Scripts\Activate.ps1
python scripts/check_recent_crawls.py
```

### View Findings
```powershell
.\venv\Scripts\Activate.ps1
python scripts/simple_summary.py
```

### Check Redis Queues
```powershell
.\venv\Scripts\Activate.ps1
python scripts/check_redis_queues.py
```

---

## Scheduled Monitoring

### Create Monitoring Task (One-Time)
```powershell
# Run as Administrator
.\scripts\create_monitoring_task.ps1

# Custom interval (every 10 minutes)
.\scripts\create_monitoring_task.ps1 -IntervalMinutes 10
```

### Manage Scheduled Task
```powershell
# View task
Get-ScheduledTask -TaskName "DarkWebMonitor-HealthCheck"

# Run now
Start-ScheduledTask -TaskName "DarkWebMonitor-HealthCheck"

# Disable
Disable-ScheduledTask -TaskName "DarkWebMonitor-HealthCheck"

# Enable
Enable-ScheduledTask -TaskName "DarkWebMonitor-HealthCheck"

# Remove
Unregister-ScheduledTask -TaskName "DarkWebMonitor-HealthCheck"
```

---

## Troubleshooting

### Services Won't Start
```powershell
# Check error logs
Get-Content "D:\Dark Web\logs\beat_error.log" -Tail 20
Get-Content "D:\Dark Web\logs\crawler_error.log" -Tail 20
Get-Content "D:\Dark Web\logs\nlp_error.log" -Tail 20

# Test manual start
.\venv\Scripts\Activate.ps1
celery -A backend.crawler.tasks worker -Q crawler --loglevel=debug
```

### Verify Dependencies
```powershell
# Test Redis
Test-NetConnection -ComputerName localhost -Port 6379

# Test Tor
Test-NetConnection -ComputerName localhost -Port 9050
Test-NetConnection -ComputerName localhost -Port 9051

# Test PostgreSQL
Test-NetConnection -ComputerName localhost -Port 5432

# Test MinIO
Test-NetConnection -ComputerName localhost -Port 9000
```

### Reset Everything
```powershell
# Stop all services
Stop-Service DarkWebBeat, DarkWebCrawler, DarkWebNLP

# Clear Redis queues (if needed)
redis-cli -n 1 FLUSHDB

# Restart services
Start-Service DarkWebBeat, DarkWebCrawler, DarkWebNLP

# Check status
Get-Service DarkWeb*
```

---

## Uninstallation

### Remove All Services
```powershell
# Run as Administrator
.\scripts\uninstall_all_services.ps1

# Or confirm without prompt
.\scripts\uninstall_all_services.ps1 -Confirm
```

### Remove Individual Services
```powershell
nssm stop DarkWebBeat
nssm remove DarkWebBeat confirm

nssm stop DarkWebCrawler
nssm remove DarkWebCrawler confirm

nssm stop DarkWebNLP
nssm remove DarkWebNLP confirm
```

---

## Common Operations

### After Code Changes
```powershell
# Restart services to pick up new code
Restart-Service DarkWebBeat
Restart-Service DarkWebCrawler
Restart-Service DarkWebNLP

# Wait a few seconds
Start-Sleep -Seconds 5

# Verify they're running
Get-Service DarkWeb*
```

### After Configuration Changes (.env)
```powershell
# Restart all services
Restart-Service DarkWebBeat, DarkWebCrawler, DarkWebNLP
```

### Manual Crawl Test
```powershell
.\venv\Scripts\Activate.ps1
python scripts/trigger_test_crawl.py
```

### Check System Health
```powershell
.\venv\Scripts\Activate.ps1
python scripts/comprehensive_test.py
```

---

## Performance Tuning

### Adjust Worker Concurrency
```powershell
# Edit crawler worker
nssm edit DarkWebCrawler
# Modify AppParameters: change --concurrency=5 to desired value

# Edit NLP worker
nssm edit DarkWebNLP
# Modify AppParameters: change --concurrency=3 to desired value

# Restart after changes
Restart-Service DarkWebCrawler
Restart-Service DarkWebNLP
```

### Adjust Scheduler Frequency
Edit `backend/crawler/tasks.py`:
```python
celery_app.conf.beat_schedule = {
    'schedule-crawls-every-5-minutes': {
        'task': 'crawler.schedule_crawls',
        'schedule': crontab(minute='*/5'),  # Change to */10 for every 10 min
    },
}
```
Then restart Beat:
```powershell
Restart-Service DarkWebBeat
```

---

## File Locations

- **Service Executables**: `D:\Dark Web\venv\Scripts\celery.exe`
- **Working Directory**: `D:\Dark Web`
- **Log Files**: `D:\Dark Web\logs\`
- **Screenshots**: `D:\Dark Web\screenshots\` (fallback when MinIO full)
- **Configuration**: `D:\Dark Web\.env`
- **Service Scripts**: `D:\Dark Web\scripts\install_*_service.ps1`

---

## Support & Documentation

- **Full Setup Guide**: `WINDOWS_SERVICE_SETUP.md`
- **Troubleshooting**: `TROUBLESHOOTING.md`
- **Production Guide**: `PRODUCTION_SETUP.md`
- **Usage Guide**: `USAGE_GUIDE.md`
