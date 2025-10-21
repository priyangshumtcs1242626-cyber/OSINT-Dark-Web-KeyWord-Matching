# 🎯 To Make Monitoring Fully Automatic - DO THIS

## Current Situation
✅ Your system IS working and IS crawling automatically **right now**
✅ Beat is scheduling crawls every 5 minutes
✅ Workers are processing tasks
✅ Tor connection working
✅ Screenshots being saved
✅ NLP classification running

⚠️ **BUT**: It only runs while your terminal windows are open

---

## Make It Permanent (3 Simple Steps)

### 1️⃣ Install NSSM
```powershell
# If you have Chocolatey:
choco install nssm

# Or download manually:
# Visit: https://nssm.cc/download
# Extract nssm.exe to C:\Windows\System32 or add to PATH
```

### 2️⃣ Install Services (MUST RUN AS ADMINISTRATOR)
```powershell
# Right-click PowerShell → "Run as Administrator"
cd "D:\Dark Web"
.\scripts\install_all_services.ps1
```

Wait 30 seconds, then check:
```powershell
Get-Service DarkWeb*
```

You should see:
```
Status   Name           DisplayName
------   ----           -----------
Running  DarkWebBeat    Dark Web Monitor - Celery Beat Scheduler
Running  DarkWebCrawler Dark Web Monitor - Crawler Worker
Running  DarkWebNLP     Dark Web Monitor - NLP Worker
```

### 3️⃣ Stop Your Manual Processes
```powershell
# Press Ctrl+C in all your terminal windows running:
# - celery beat
# - crawler worker
# - nlp worker

# The services are now handling everything
```

---

## That's It! ✅

**After this:**
- ✅ Crawls run automatically every 5 minutes (per target frequency)
- ✅ Survives Windows reboots
- ✅ Auto-restarts on crashes
- ✅ Runs 24/7 without terminal windows
- ✅ Logs everything to files

---

## Verify It's Working

### Check Service Status
```powershell
Get-Service DarkWeb*
```

### Check Logs (Live)
```powershell
# Beat scheduler
Get-Content "D:\Dark Web\logs\beat.log" -Tail 50 -Wait

# Crawler worker
Get-Content "D:\Dark Web\logs\crawler.log" -Tail 50 -Wait
```

You should see:
- Beat: "Scheduler: Sending due task schedule-crawls-every-5-minutes"
- Crawler: "Starting crawl of target...", "Crawl completed..."

### Check Recent Activity
```powershell
.\venv\Scripts\Activate.ps1
python scripts/check_recent_crawls.py
```

---

## Common Commands

```powershell
# Restart all services (after code changes)
Restart-Service DarkWebBeat, DarkWebCrawler, DarkWebNLP

# Check status
Get-Service DarkWeb*

# View logs
Get-Content "D:\Dark Web\logs\crawler.log" -Tail 50 -Wait

# Health check
.\scripts\monitor_services.ps1 -RunOnce -Verbose

# Check recent crawls
python scripts/check_recent_crawls.py
```

---

## Optional: Automated Health Monitoring

Create a scheduled task that checks health and restarts services if needed:

```powershell
# Run as Administrator
.\scripts\create_monitoring_task.ps1
```

This runs every 5 minutes and auto-restarts any failed services.

---

## If You Don't Want Services

If you prefer to keep running manually:
- Your current setup already works
- Just keep the terminal windows open
- Beat + workers will continue scheduling/processing
- But they'll stop when you close terminals or reboot

---

## Questions?

**Q: Will it crawl every marketplace?**
A: Yes, each active target in the database, according to its `crawl_frequency`

**Q: How often?**
A: Beat checks every 5 minutes. If a target is due (based on its frequency), it gets crawled.

**Q: Do I need to do anything else?**
A: No. Once services are installed, it runs completely automatically.

**Q: What about screenshots?**
A: Saved to `D:\Dark Web\screenshots\` (MinIO fallback since it's full)

**Q: What about NLP classification?**
A: Automatic. NLP worker picks up tasks and classifies findings.

---

## Full Documentation

- `SERVICE_INSTALLATION_SUMMARY.md` - Installation overview
- `WINDOWS_SERVICE_SETUP.md` - Detailed setup guide
- `SERVICE_COMMANDS.md` - Command reference
- `AUTOMATIC_MONITORING_STATUS.md` - Current status
- `TROUBLESHOOTING.md` - Common issues

---

## Summary

**Current State**: ✅ Working, but manual
**After Services**: ✅ Working, automatic, permanent

**To Install**: Run `.\scripts\install_all_services.ps1` as Administrator

**That's all you need!** 🚀
