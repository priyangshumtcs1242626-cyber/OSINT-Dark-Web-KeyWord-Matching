# ✅ SYSTEM READY FOR CONTINUOUS AUTOMATIC MONITORING

## Current Status: OPERATIONAL ✓

Based on your screenshots and system verification:

### ✅ What's Working
- **Celery Beat Scheduler**: Running and sending scheduled tasks every 5 minutes
- **Crawler Worker**: Running on queue `crawler`, processing crawl tasks
- **NLP Worker**: Running on queue `nlp_queue`, processing classifications
- **Tor Connection**: Successfully connecting and establishing circuits
- **Pattern Matching**: 243 patterns loaded, detecting matches
- **Screenshot Capture**: Working (saving to local filesystem as MinIO is full)
- **NLP Classification**: PyTorch model loaded, classifying findings
- **Database Updates**: Crawl logs and findings being saved

### ⚠️ Known Issues (Non-Critical)
- **MinIO Storage Full**: System automatically falls back to local filesystem at `D:\Dark Web\screenshots\`
  - This is working as designed - screenshots are still being saved
  - To use MinIO again, free up disk space or delete old objects

---

## Will It Crawl Automatically? YES! ✅

**Current Behavior:**
- Celery Beat runs `schedule_crawls` task **every 5 minutes**
- `schedule_crawls` checks each active target's `last_crawled_at` timestamp
- If target's `last_crawled_at` is older than `target.crawl_frequency`, it enqueues a new `crawl_target` task
- Crawler worker picks up the task and executes the crawl
- NLP worker processes classifications for any findings

**This means:**
- Each marketplace will be crawled **according to its configured frequency** (stored in `MonitoringTarget.crawl_frequency`)
- No manual intervention needed
- Runs 24/7 as long as services stay up

---

## What You Need to Do for Continuous Operation

### Option A: Keep Current Manual Processes Running (NOT RECOMMENDED)

If you keep your current terminal windows open:
- Beat will continue scheduling
- Workers will continue processing
- BUT: They will stop when you close terminals or reboot

### Option B: Install as Windows Services (RECOMMENDED) ✅

This makes everything automatic and persistent:

#### 1. Install NSSM (if not already installed)
```powershell
# Using Chocolatey
choco install nssm

# Or download from https://nssm.cc/download and add to PATH
```

#### 2. Install Services (Run PowerShell as Administrator)
```powershell
cd "D:\Dark Web"

# Install all services at once
.\scripts\install_all_services.ps1
```

This creates three Windows services:
- **DarkWebBeat** - Schedules crawls every 5 minutes
- **DarkWebCrawler** - Processes crawl tasks
- **DarkWebNLP** - Processes NLP classifications

#### 3. Create Monitoring Task (Optional but Recommended)
```powershell
# Run as Administrator
.\scripts\create_monitoring_task.ps1
```

This creates a scheduled task that:
- Checks service health every 5 minutes
- Automatically restarts any failed services
- Logs all activity

#### 4. Verify Services Are Running
```powershell
Get-Service DarkWeb*
```

All three should show status: **Running**

---

## After Service Installation

### Services Will:
- ✅ Start automatically on Windows boot
- ✅ Auto-restart on failure (5 second delay)
- ✅ Continue running 24/7
- ✅ Schedule crawls every 5 minutes
- ✅ Process tasks as they arrive
- ✅ Log everything to files

### You Can:
- Close all terminal windows - services keep running
- Reboot - services restart automatically
- Monitor with Flower: http://localhost:5555
- Check logs: `Get-Content "D:\Dark Web\logs\crawler.log" -Tail 50 -Wait`
- View findings: `python scripts/simple_summary.py`

---

## Quick Service Commands

```powershell
# View status
Get-Service DarkWeb*

# Restart after code changes
Restart-Service DarkWebBeat, DarkWebCrawler, DarkWebNLP

# View logs
Get-Content "D:\Dark Web\logs\beat.log" -Tail 50 -Wait
Get-Content "D:\Dark Web\logs\crawler.log" -Tail 50 -Wait
Get-Content "D:\Dark Web\logs\nlp.log" -Tail 50 -Wait

# Health check
.\scripts\monitor_services.ps1 -RunOnce -Verbose

# Check recent crawls
python scripts/check_recent_crawls.py
```

---

## Per-Target Crawl Frequency

Each target in the database has a `crawl_frequency` field (in seconds):

```python
# Example: Crawl every hour
target.crawl_frequency = 3600

# Example: Crawl every 30 minutes
target.crawl_frequency = 1800

# Example: Crawl every day
target.crawl_frequency = 86400
```

The `schedule_crawls` task (runs every 5 minutes) checks:
```
if (now - target.last_crawled_at) >= target.crawl_frequency:
    enqueue crawl_target(target.id)
```

So each marketplace is crawled at its own pace, not all at once.

---

## Verification Checklist

After installing services, verify:

- [ ] All services running: `Get-Service DarkWeb*`
- [ ] Beat scheduling: `Get-Content "D:\Dark Web\logs\beat.log" -Tail 20`
  - Should see: "Scheduler: Sending due task schedule-crawls-every-5-minutes"
- [ ] Workers registered: `celery -A backend.crawler.tasks inspect ping`
- [ ] Queues active: `celery -A backend.crawler.tasks inspect active_queues`
- [ ] Database updating: `python scripts/check_recent_crawls.py`
- [ ] Screenshots saved: Check `D:\Dark Web\screenshots\` for new files
- [ ] Monitoring task created: `Get-ScheduledTask -TaskName "DarkWebMonitor-HealthCheck"`

---

## What Happens Next (Automatic)

Once services are running:

1. **Every 5 minutes**: Beat sends `schedule_crawls` task
2. **schedule_crawls checks**: Each active target's last crawl time
3. **For due targets**: Enqueues `crawl_target` task with random 0-60s delay
4. **Crawler worker**: Picks up task, connects to Tor, loads page, matches patterns
5. **If patterns match**: Creates Finding records, captures screenshot, saves HTML
6. **NLP worker**: Picks up `classify_finding` task, runs inference, saves result
7. **Database updated**: `last_crawled_at`, findings, classifications saved
8. **Repeat**: Process continues indefinitely

---

## Need Help?

- **Service Setup**: See `WINDOWS_SERVICE_SETUP.md`
- **Command Reference**: See `SERVICE_COMMANDS.md`
- **Troubleshooting**: See `TROUBLESHOOTING.md`
- **Usage Guide**: See `USAGE_GUIDE.md`

---

## Summary

**Question**: Will it crawl automatically?

**Answer**: 

**Currently**: YES, as long as you keep your Beat and worker terminal windows open.

**After installing services**: YES, completely automatically - starts on boot, runs 24/7, auto-restarts on failure, requires no manual intervention.

**Recommended Next Step**: Run `.\scripts\install_all_services.ps1` as Administrator to make it permanent.

---

**You're all set!** The system is working correctly and will continue monitoring automatically. Installing as Windows services just makes it persistent and production-ready.
