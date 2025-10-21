# Service Management Scripts - Quick Reference

## 🛑 Stop All Services

### Interactive Stop (with confirmation)
```powershell
.\stop_all_workers.ps1
```
**What it does:**
- Lists all running Python/Celery processes
- Asks for confirmation before stopping
- Forcefully terminates all Python processes
- Cleans up PID files
- Removes Celery Beat schedule files

### Quick Kill (no confirmation)
```powershell
Get-Process | Where-Object {$_.ProcessName -like '*python*'} | Stop-Process -Force
Remove-Item -Path "logs\*.pid","celerybeat-schedule*" -Force -ErrorAction SilentlyContinue
```

---

## 🔄 Complete System Restart

### One-Command Restart (Recommended)
```powershell
.\complete_restart.ps1
```
**What it does:**
1. Stops all Python processes
2. Cleans up PID files
3. Removes Celery Beat schedule
4. Starts all 5 services in separate windows with fixed configuration

**Services started:**
- Backend API (port 8001)
- Crawler Worker (unique node name)
- NLP Worker (unique node name)
- Beat Scheduler
- Flower Monitoring (port 5555)

---

## ▶️ Start Individual Services

### 1. Backend API
```powershell
.\venv\Scripts\Activate.ps1
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8001 --reload
```
**Access:** http://localhost:8001/docs

### 2. Crawler Worker (Fixed)
```powershell
.\start_crawler_worker_fixed.ps1
```
**Features:**
- Unique node name: `crawler_worker@COMPUTERNAME`
- 5 concurrent workers
- Queue: `crawler`
- PID file: `logs/worker_crawler.pid`
- Log file: `logs/worker_crawler.log`

### 3. NLP Worker (Fixed)
```powershell
.\start_nlp_worker_fixed.ps1
```
**Features:**
- Unique node name: `nlp_worker@COMPUTERNAME`
- 2 concurrent workers
- Queue: `nlp`
- PID file: `logs/worker_nlp.pid`
- Log file: `logs/worker_nlp.log`

### 4. Beat Scheduler
```powershell
.\start_beat_scheduler.ps1
```
**Features:**
- Runs periodic tasks (health checks, mirror discovery)
- PID file: `logs/beat.pid`
- Log file: `logs/beat.log`
- Schedule DB: `celerybeat-schedule`

### 5. Flower Monitoring (Fixed)
```powershell
.\start_flower_monitoring.ps1
```
**Features:**
- Web UI for Celery monitoring
- Port: 5555
- Persistent database: `logs/flower.db`
- Max tasks history: 10,000

**Access:** http://localhost:5555

---

## 🔍 Check Running Services

### List all Python processes
```powershell
Get-Process | Where-Object {$_.ProcessName -like '*python*'} | Select-Object Id,ProcessName,StartTime
```

### Check specific PIDs with command line
```powershell
Get-Process | Where-Object {$_.ProcessName -like '*python*'} | ForEach-Object {
    $cmd = (Get-CimInstance Win32_Process -Filter "ProcessId = $($_.Id)").CommandLine
    [PSCustomObject]@{PID=$_.Id; CommandLine=$cmd}
} | Format-Table -Wrap
```

### Check if services are responding
```powershell
# Backend API
curl http://localhost:8001/health

# Flower
curl http://localhost:5555

# Redis (Celery broker)
Test-NetConnection -ComputerName localhost -Port 6379

# PostgreSQL
Test-NetConnection -ComputerName localhost -Port 5432
```

---

## 🐛 Troubleshooting

### Problem: Duplicate Node Name Warning
```
DuplicateNodenameWarning: Received multiple replies from node name: celery@Lucifer
```

**Cause:** Multiple workers with same node name running

**Solution:**
1. Stop all workers: `.\stop_all_workers.ps1`
2. Use fixed startup scripts (already have unique names)
3. Verify no duplicates: Check Flower UI after restart

### Problem: "PID file already exists"
```
ERROR: Pidfile (logs/worker_crawler.pid) already exists.
Seems we're already running? (pid: 22804)
```

**Solution:**
```powershell
# Stop the process
Stop-Process -Id 22804 -Force

# Or remove stale PID files
Remove-Item logs\*.pid -Force
```

### Problem: Port Already in Use
```
ERROR: [Errno 10048] error while attempting to bind on address ('0.0.0.0', 8001)
```

**Solution:**
```powershell
# Find what's using the port
Get-NetTCPConnection -LocalPort 8001 | Select-Object LocalPort,OwningProcess
Get-Process -Id <OwningProcess>

# Stop it
Stop-Process -Id <OwningProcess> -Force
```

### Problem: Celery Can't Connect to Redis
```
[ERROR/MainProcess] consumer: Cannot connect to redis://localhost:6379/1
```

**Solution:**
```powershell
# Check Redis is running
Get-Process redis-server

# Start Redis (if not running)
redis-server

# Test connection
redis-cli ping
# Should return: PONG
```

### Problem: Worker Not Processing Tasks

**Check in Flower:**
1. Go to http://localhost:5555
2. Click "Workers" - should see both workers online
3. Click "Tasks" - should see task history

**Check in terminal:**
- Look for errors in worker log files
- Verify correct queue names (`crawler`, `nlp`)

**Restart specific worker:**
```powershell
# Example: Restart crawler worker
Get-Process | Where-Object {$_.CommandLine -like '*worker_crawler*'} | Stop-Process -Force
.\start_crawler_worker_fixed.ps1
```

---

## 📊 Monitoring Commands

### View Real-time Logs
```powershell
# Beat scheduler
Get-Content logs\beat.log -Wait -Tail 20

# Crawler worker
Get-Content logs\worker_crawler.log -Wait -Tail 20

# NLP worker
Get-Content logs\worker_nlp.log -Wait -Tail 20
```

### Check Task Status via Redis
```powershell
redis-cli -n 1 keys "celery-task-meta-*" | measure
```

### Database: Active Marketplaces
```powershell
# Using PowerShell
psql -U postgres -d darkweb_monitoring -c "SELECT name, status, priority FROM marketplaces ORDER BY priority DESC;"
```

---

## 🎯 Common Workflows

### Daily Startup
```powershell
# Option 1: All at once
.\complete_restart.ps1

# Option 2: Manual control (5 separate terminals)
# Terminal 1
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8001 --reload

# Terminal 2
.\start_crawler_worker_fixed.ps1

# Terminal 3
.\start_nlp_worker_fixed.ps1

# Terminal 4
.\start_beat_scheduler.ps1

# Terminal 5
.\start_flower_monitoring.ps1
```

### Daily Shutdown
```powershell
.\stop_all_workers.ps1
# Then answer 'y' to confirm
```

### Testing New Configuration
```powershell
# 1. Stop everything
.\stop_all_workers.ps1

# 2. Make your changes to config

# 3. Start just one service to test
.\start_crawler_worker_fixed.ps1

# 4. If OK, start the rest
.\complete_restart.ps1
```

### Emergency Stop
```powershell
# Nuclear option - kills everything immediately
Get-Process | Where-Object {$_.ProcessName -like '*python*'} | Stop-Process -Force
```

---

## 📁 File Reference

| File | Purpose |
|------|---------|
| `stop_all_workers.ps1` | Interactive stop with cleanup |
| `complete_restart.ps1` | Stop + clean + restart all services |
| `start_crawler_worker_fixed.ps1` | Start crawler worker (unique name) |
| `start_nlp_worker_fixed.ps1` | Start NLP worker (unique name) |
| `start_beat_scheduler.ps1` | Start periodic task scheduler |
| `start_flower_monitoring.ps1` | Start Flower web UI (fixed args) |

### Log Files Location
- `logs/worker_crawler.log` - Crawler worker logs
- `logs/worker_nlp.log` - NLP worker logs
- `logs/beat.log` - Beat scheduler logs
- `logs/flower.db` - Flower persistent database

### PID Files
- `logs/worker_crawler.pid`
- `logs/worker_nlp.pid`
- `logs/beat.pid`

---

## ✅ What Was Fixed

### Before (Problems)
- ❌ Duplicate node names (`celery@Lucifer` used by all workers)
- ❌ Workers couldn't distinguish between instances
- ❌ Flower had incorrect argument order (`--broker` after `flower`)
- ❌ No easy way to restart everything cleanly

### After (Solutions)
- ✅ Unique node names (`crawler_worker@COMPUTERNAME`, `nlp_worker@COMPUTERNAME`)
- ✅ Each worker has distinct identity
- ✅ Flower uses correct syntax (`--broker` before `flower`)
- ✅ One-command restart: `.\complete_restart.ps1`
- ✅ Log files for each component
- ✅ PID files for process management

---

## 🚀 Recommended Daily Workflow

**Morning startup:**
```powershell
.\complete_restart.ps1
```

**Check everything is running:**
- Open http://localhost:5555 (Flower)
- Verify 2 workers online
- Check recent tasks are processing

**Monitor throughout the day:**
```powershell
# Quick status check
Get-Process | Where-Object {$_.ProcessName -like '*python*'} | Measure-Object | Select-Object Count
# Should show ~5-7 Python processes
```

**Evening shutdown:**
```powershell
.\stop_all_workers.ps1
```

---

**For more details, see:**
- `PRODUCTION_SETUP.md` - Full production setup guide
- `MARKETPLACE_MIRROR_GUIDE.md` - Marketplace monitoring system
- `TROUBLESHOOTING.md` - Detailed troubleshooting guide
