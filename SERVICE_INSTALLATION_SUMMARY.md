# 🎯 INSTALLATION COMPLETE - READY TO DEPLOY

## Files Created for Windows Service Setup

I've created everything you need to run the Dark Web Monitor as persistent Windows services:

### 📋 Service Installation Scripts
- `scripts/install_beat_service.ps1` - Install Celery Beat scheduler
- `scripts/install_crawler_service.ps1` - Install crawler worker
- `scripts/install_nlp_service.ps1` - Install NLP worker
- `scripts/install_all_services.ps1` - **Install all three at once (USE THIS)**
- `scripts/uninstall_all_services.ps1` - Remove all services

### 📊 Monitoring Scripts
- `scripts/monitor_services.ps1` - Health check and auto-restart script
- `scripts/create_monitoring_task.ps1` - Create scheduled health monitoring task

### 📖 Documentation
- `WINDOWS_SERVICE_SETUP.md` - Complete service setup guide
- `SERVICE_COMMANDS.md` - Quick command reference
- `AUTOMATIC_MONITORING_STATUS.md` - **READ THIS FIRST** - Status & next steps

---

## 🚀 Quick Start (3 Steps)

### Step 1: Install NSSM (One-Time)
```powershell
# Using Chocolatey
choco install nssm

# Or download from https://nssm.cc/download
```

### Step 2: Install Services (Run as Administrator)
```powershell
cd "D:\Dark Web"
.\scripts\install_all_services.ps1
```

This creates three Windows services that:
- Start automatically on boot
- Auto-restart on failure
- Run 24/7 without manual intervention
- Log everything to `D:\Dark Web\logs\`

### Step 3: Verify Everything Works
```powershell
# Check services are running
Get-Service DarkWeb*

# All three should show: Running

# Check logs
Get-Content "D:\Dark Web\logs\beat.log" -Tail 20
# Should see: "Scheduler: Sending due task schedule-crawls-every-5-minutes"
```

---

## ✅ What You Get

### Services Created
1. **DarkWebBeat** - Scheduler
   - Runs `schedule_crawls` every 5 minutes
   - Sends `health_check` every minute
   
2. **DarkWebCrawler** - Crawler Worker
   - Queue: `crawler`
   - Concurrency: 5
   - Processes crawl tasks
   
3. **DarkWebNLP** - NLP Worker
   - Queue: `nlp_queue`
   - Concurrency: 3
   - Processes classification tasks

### Features
- ✅ Auto-start on Windows boot
- ✅ Auto-restart on crash (5 second delay)
- ✅ Rotating log files (10MB limit per file)
- ✅ Unique node names (no DuplicateNodename warnings)
- ✅ Events enabled for Flower monitoring
- ✅ Configured for `solo` pool (Windows compatible)

---

## 📊 Optional: Scheduled Health Monitoring

After services are installed, create a scheduled task for automatic health checks:

```powershell
# Run as Administrator
.\scripts\create_monitoring_task.ps1
```

This creates a Windows Scheduled Task that:
- Runs every 5 minutes
- Checks Redis, services, workers, and Beat scheduler
- Auto-restarts unhealthy services
- Logs to `logs/service_monitor.log`

---

## 🔧 Managing Services

### View Status
```powershell
Get-Service DarkWeb*
```

### Start/Stop/Restart
```powershell
# Restart all (e.g., after code changes)
Restart-Service DarkWebBeat, DarkWebCrawler, DarkWebNLP

# Stop all
Stop-Service DarkWebBeat, DarkWebCrawler, DarkWebNLP

# Start all
Start-Service DarkWebBeat, DarkWebCrawler, DarkWebNLP
```

### View Logs
```powershell
# Live tail
Get-Content "D:\Dark Web\logs\crawler.log" -Tail 50 -Wait

# Check errors
Get-Content "D:\Dark Web\logs\crawler_error.log" -Tail 20
```

### Check Worker Health
```powershell
.\venv\Scripts\Activate.ps1
celery -A backend.crawler.tasks inspect ping
celery -A backend.crawler.tasks inspect active_queues
```

---

## 🎓 How Automatic Monitoring Works

1. **Celery Beat** (DarkWebBeat service) sends `schedule_crawls` every 5 minutes
2. **schedule_crawls** task checks each active target:
   - If `(now - last_crawled_at) >= crawl_frequency`: enqueue `crawl_target`
3. **Crawler worker** (DarkWebCrawler service) picks up task:
   - Connects to Tor
   - Loads page
   - Matches patterns (243 loaded)
   - Captures screenshot
   - Saves to MinIO or local fallback
   - Creates Finding records
4. **NLP worker** (DarkWebNLP service) picks up `classify_finding`:
   - Loads PyTorch model
   - Runs inference
   - Saves classification result

### Per-Target Frequency
Each `MonitoringTarget` has a `crawl_frequency` field (seconds):
- 3600 = every hour
- 1800 = every 30 minutes
- 86400 = daily

The system respects each target's frequency, so different marketplaces can be crawled at different intervals.

---

## 📁 Log Files Location

All logs written to: `D:\Dark Web\logs\`

- `beat.log` - Beat scheduler activity
- `beat_error.log` - Beat errors
- `crawler.log` - Crawler worker output
- `crawler_error.log` - Crawler errors
- `nlp.log` - NLP worker output
- `nlp_error.log` - NLP errors
- `service_monitor.log` - Health monitoring logs (if scheduled task created)

---

## 🔍 Verification Checklist

After installation:

- [ ] Services installed: `Get-Service DarkWeb*` shows 3 services
- [ ] All running: All three show "Running" status
- [ ] Beat scheduling: `Get-Content logs\beat.log -Tail 20` shows scheduled tasks
- [ ] Workers responding: `celery -A backend.crawler.tasks inspect ping` succeeds
- [ ] Crawls happening: `python scripts\check_recent_crawls.py` shows activity
- [ ] Screenshots saved: Check `screenshots\` directory for new files
- [ ] Health monitoring: Scheduled task created (optional)

---

## 🆘 Troubleshooting

### Services Won't Start
```powershell
# Check error logs
Get-Content "D:\Dark Web\logs\beat_error.log"
Get-Content "D:\Dark Web\logs\crawler_error.log"

# Verify dependencies
Test-NetConnection -ComputerName localhost -Port 6379  # Redis
Test-NetConnection -ComputerName localhost -Port 9050  # Tor
```

### No Crawls Happening
```powershell
# Check Beat is scheduling
Get-Content "D:\Dark Web\logs\beat.log" -Tail 20
# Should see: "Scheduler: Sending due task schedule-crawls-every-5-minutes"

# Check workers are registered
.\venv\Scripts\Activate.ps1
celery -A backend.crawler.tasks inspect registered
```

### After Code Changes
```powershell
# Always restart services to pick up changes
Restart-Service DarkWebBeat, DarkWebCrawler, DarkWebNLP
```

---

## 📚 Documentation Reference

- **`AUTOMATIC_MONITORING_STATUS.md`** - Current status & verification
- **`WINDOWS_SERVICE_SETUP.md`** - Complete setup guide with troubleshooting
- **`SERVICE_COMMANDS.md`** - Quick command reference
- **`PRODUCTION_SETUP.md`** - Production deployment guide
- **`TROUBLESHOOTING.md`** - Common issues and solutions

---

## 🎯 Next Steps

1. **Install NSSM**: `choco install nssm`
2. **Install services**: `.\scripts\install_all_services.ps1` (as Administrator)
3. **Verify running**: `Get-Service DarkWeb*`
4. **Check logs**: `Get-Content logs\beat.log -Tail 20`
5. **Optional monitoring**: `.\scripts\create_monitoring_task.ps1`

---

## ✨ Summary

**Your system is currently working** - Beat is scheduling, workers are processing, crawls are happening.

**To make it permanent**:
- Run `install_all_services.ps1` as Administrator
- Services will then run 24/7 automatically
- Survives reboots and terminal closures
- Auto-restarts on failures

**You're ready to deploy!** 🚀
