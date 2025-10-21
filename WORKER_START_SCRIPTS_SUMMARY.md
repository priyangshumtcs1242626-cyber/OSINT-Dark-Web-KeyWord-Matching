# Worker Start Scripts - Summary

## ✅ RECOMMENDED: Solo Pool Workers (Windows Optimized)

These scripts use `--pool=solo` which is optimized for Windows and avoids multiprocessing issues:

### Start Individual Workers

**Crawler Worker (Solo Pool):**
```powershell
.\start_crawler_worker_solo.ps1
```
- Node name: `crawler_worker_solo@YourPC`
- Pool: solo (Windows-compatible)
- Concurrency: 5
- Queue: crawler
- PID file: `logs/worker_crawler_solo.pid`
- Log file: `logs/worker_crawler_solo.log`

**NLP Worker (Solo Pool):**
```powershell
.\start_nlp_worker_solo.ps1
```
- Node name: `nlp_worker_solo@YourPC`
- Pool: solo (Windows-compatible)
- Concurrency: 3
- Queue: nlp
- PID file: `logs/worker_nlp_solo.pid`
- Log file: `logs/worker_nlp_solo.log`

**Or start as background process:**
```powershell
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd 'D:\Dark Web BackUp' ; .\start_nlp_worker_solo.ps1"
```

### Complete Restart with Solo Pool
```powershell
.\complete_restart_solo.ps1
```
Starts all 5 services with solo pool workers.

---

## Alternative: Prefork Pool Workers (May have issues on Windows)

These use the default prefork pool which can have multiprocessing issues on Windows:

### Start Individual Workers

**Crawler Worker (Prefork):**
```powershell
.\start_crawler_worker_fixed.ps1
```
- Node name: `crawler_worker@YourPC`
- Pool: prefork (default)
- Concurrency: 5

**NLP Worker (Prefork):**
```powershell
.\start_nlp_worker_fixed.ps1
```
- Node name: `nlp_worker@YourPC`
- Pool: prefork (default)
- Concurrency: 2

### Complete Restart with Prefork
```powershell
.\complete_restart.ps1
```

---

## Other Service Scripts

**Beat Scheduler:**
```powershell
.\start_beat_scheduler.ps1
```

**Flower Monitoring:**
```powershell
.\start_flower_monitoring.ps1
```

**Quick Stop All:**
```powershell
.\quick_stop.ps1
```

---

## Quick Reference

| Script | Purpose | Pool Type | Recommended |
|--------|---------|-----------|-------------|
| `start_crawler_worker_solo.ps1` | Crawler worker | Solo | ✅ Yes |
| `start_nlp_worker_solo.ps1` | NLP worker | Solo | ✅ Yes |
| `complete_restart_solo.ps1` | Restart all with solo | Solo | ✅ Yes |
| `start_crawler_worker_fixed.ps1` | Crawler worker | Prefork | ⚠️ May have issues |
| `start_nlp_worker_fixed.ps1` | NLP worker | Prefork | ⚠️ May have issues |
| `complete_restart.ps1` | Restart all with prefork | Prefork | ⚠️ May have issues |
| `start_beat_scheduler.ps1` | Periodic tasks | N/A | ✅ Required |
| `start_flower_monitoring.ps1` | Web monitoring UI | N/A | ✅ Recommended |
| `quick_stop.ps1` | Stop all services | N/A | ✅ Yes |

---

## What's the Difference?

### Solo Pool (Recommended for Windows)
- ✅ Single-threaded, no multiprocessing
- ✅ More stable on Windows
- ✅ Lower memory usage
- ✅ Avoids Windows multiprocessing issues
- ⚠️ Sequential task processing (one at a time per worker)

### Prefork Pool (Better for Linux)
- ✅ Multi-process parallelism
- ✅ Better performance under high load
- ✅ True concurrent task processing
- ⚠️ Can have issues on Windows (serialization errors)
- ⚠️ Higher memory usage

---

## Daily Workflow (Recommended)

**Morning Startup:**
```powershell
.\complete_restart_solo.ps1
```

**Check Status:**
```powershell
Get-Process -Name "python*" | Measure-Object
# Should show multiple Python processes
```

**Access Dashboards:**
- Backend API: http://localhost:8001/docs
- Flower Monitor: http://localhost:5555

**Evening Shutdown:**
```powershell
.\quick_stop.ps1
```

---

## Troubleshooting

### No Duplicate Name Warnings
All scripts now use unique node names:
- `crawler_worker_solo@YourPC`
- `nlp_worker_solo@YourPC`
- `crawler_worker@YourPC`
- `nlp_worker@YourPC`

### Check Running Workers in Flower
1. Open http://localhost:5555
2. Click "Workers"
3. Should see 2 workers online with unique names

### View Logs
```powershell
# Crawler worker (solo)
Get-Content logs\worker_crawler_solo.log -Wait -Tail 20

# NLP worker (solo)
Get-Content logs\worker_nlp_solo.log -Wait -Tail 20

# Beat scheduler
Get-Content logs\beat.log -Wait -Tail 20
```

---

## Files Created

### Solo Pool Scripts (Recommended)
- ✅ `start_crawler_worker_solo.ps1` - Crawler with solo pool
- ✅ `start_nlp_worker_solo.ps1` - NLP with solo pool
- ✅ `complete_restart_solo.ps1` - Full restart with solo pool

### Prefork Pool Scripts (Alternative)
- `start_crawler_worker_fixed.ps1` - Crawler with prefork
- `start_nlp_worker_fixed.ps1` - NLP with prefork
- `complete_restart.ps1` - Full restart with prefork

### Utility Scripts
- `start_beat_scheduler.ps1` - Periodic task scheduler
- `start_flower_monitoring.ps1` - Monitoring dashboard
- `quick_stop.ps1` - Stop all services

### Documentation
- `SERVICE_MANAGEMENT_QUICKREF.md` - Complete reference
- `WORKER_START_SCRIPTS_SUMMARY.md` - This file

---

**Use the SOLO POOL scripts for most reliable operation on Windows!**
