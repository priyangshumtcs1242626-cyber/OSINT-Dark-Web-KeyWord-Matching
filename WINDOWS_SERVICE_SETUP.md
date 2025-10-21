# Windows Service Setup Guide for Dark Web Monitor

## Overview

This guide walks you through setting up the Dark Web Monitor as Windows services that run continuously and automatically restart on failures or reboots.

## Prerequisites

1. **NSSM (Non-Sucking Service Manager)**
   - Install via Chocolatey: `choco install nssm`
   - Or download from: https://nssm.cc/download
   - Extract and add to PATH

2. **Administrator Access**
   - All service installation scripts must run as Administrator

3. **Dependencies Running**
   - Redis (localhost:6379)
   - PostgreSQL (database configured in .env)
   - Tor (control port 9051, SOCKS 9050)
   - MinIO (or accept local filesystem fallback)

## Quick Installation

### Option 1: Install All Services at Once (Recommended)

```powershell
# Open PowerShell as Administrator
cd "D:\Dark Web"

# Install all three services
.\scripts\install_all_services.ps1
```

This will install:
- **DarkWebBeat** - Celery Beat scheduler (runs schedule_crawls every 5 minutes)
- **DarkWebCrawler** - Crawler worker (processes crawl tasks)
- **DarkWebNLP** - NLP worker (processes classification tasks)

### Option 2: Install Services Individually

```powershell
# Install Beat scheduler
.\scripts\install_beat_service.ps1

# Install Crawler worker
.\scripts\install_crawler_service.ps1

# Install NLP worker
.\scripts\install_nlp_service.ps1
```

## Service Configuration

Each service is configured with:
- **Startup Type**: Automatic (starts on boot)
- **Recovery**: Auto-restart on failure (5 second delay)
- **Logging**: Rotating log files (10MB per file)
- **Node Names**: Unique per service (avoids DuplicateNodename warnings)
- **Events**: Enabled for Flower monitoring

### Service Details

| Service | Queue | Concurrency | Pool | Node Name |
|---------|-------|-------------|------|-----------|
| DarkWebBeat | N/A (scheduler) | N/A | N/A | N/A |
| DarkWebCrawler | crawler | 5 | solo | crawler@COMPUTERNAME |
| DarkWebNLP | nlp_queue | 3 | solo | nlp@COMPUTERNAME |

### Log Files

All logs are written to `D:\Dark Web\logs\`:
- `beat.log` / `beat_error.log` - Scheduler logs
- `crawler.log` / `crawler_error.log` - Crawler worker logs
- `nlp.log` / `nlp_error.log` - NLP worker logs

## Managing Services

### Using Windows Services

```powershell
# View all Dark Web services
Get-Service DarkWeb*

# Start/Stop/Restart services
Start-Service DarkWebBeat
Stop-Service DarkWebCrawler
Restart-Service DarkWebNLP
```

### Using NSSM Commands

```powershell
# Start service
nssm start DarkWebBeat

# Stop service
nssm stop DarkWebCrawler

# Restart service
nssm restart DarkWebNLP

# View service status
nssm status DarkWebBeat

# Edit service configuration
nssm edit DarkWebCrawler

# Remove service
nssm remove DarkWebBeat confirm
```

### Viewing Logs

```powershell
# Follow Beat logs
Get-Content "D:\Dark Web\logs\beat.log" -Tail 50 -Wait

# Follow Crawler logs
Get-Content "D:\Dark Web\logs\crawler.log" -Tail 50 -Wait

# Follow NLP logs
Get-Content "D:\Dark Web\logs\nlp.log" -Tail 50 -Wait

# Check error logs
Get-Content "D:\Dark Web\logs\crawler_error.log" -Tail 50
```

## Health Monitoring

### Manual Health Check

```powershell
# Run a one-time health check
.\scripts\monitor_services.ps1 -RunOnce -Verbose

# Run with auto-restart if unhealthy
.\scripts\monitor_services.ps1 -RunOnce -RestartIfUnhealthy -Verbose
```

### Continuous Monitoring

```powershell
# Monitor continuously (check every 60 seconds)
.\scripts\monitor_services.ps1 -RestartIfUnhealthy -Verbose

# Custom interval (every 5 minutes)
.\scripts\monitor_services.ps1 -CheckIntervalSeconds 300 -RestartIfUnhealthy
```

### Scheduled Monitoring Task

Create a Windows Scheduled Task to run health checks automatically:

```powershell
# Run as Administrator
.\scripts\create_monitoring_task.ps1

# Custom interval (every 10 minutes)
.\scripts\create_monitoring_task.ps1 -IntervalMinutes 10
```

The scheduled task will:
- Run every 5 minutes (configurable)
- Check Redis, services, Celery workers, and Beat scheduler
- Automatically restart unhealthy services
- Log all activity to `logs\service_monitor.log`

## Verification Steps

After installation, verify everything is working:

### 1. Check Service Status

```powershell
Get-Service DarkWeb* | Format-Table -AutoSize
```

Expected output: All services should be "Running"

### 2. Verify Workers with Celery Inspect

```powershell
# Activate venv first
.\venv\Scripts\Activate.ps1

# Check workers respond
celery -A backend.crawler.tasks inspect ping

# Check registered tasks
celery -A backend.crawler.tasks inspect registered

# Check active queues
celery -A backend.crawler.tasks inspect active_queues
```

### 3. Check Beat Scheduler

Look for scheduled task execution in logs:

```powershell
Get-Content "D:\Dark Web\logs\beat.log" -Tail 20
```

You should see lines like:
```
Scheduler: Sending due task schedule-crawls-every-5-minutes (crawler.schedule_crawls)
Scheduler: Sending due task health-check-every-minute (crawler.health_check)
```

### 4. Verify Database Updates

Check that crawls are happening:

```powershell
# Run check script
python scripts/check_recent_crawls.py
```

### 5. Monitor with Flower (Optional)

If you want the Flower UI, start it separately (not as a service by default):

```powershell
# In a terminal
.\venv\Scripts\Activate.ps1
celery -A backend.crawler.tasks flower --port=5555
```

Then visit: http://localhost:5555

## Troubleshooting

### Services Won't Start

1. Check error logs in `D:\Dark Web\logs\*_error.log`
2. Verify dependencies (Redis, PostgreSQL, Tor) are running
3. Test manual start:
   ```powershell
   .\venv\Scripts\Activate.ps1
   celery -A backend.crawler.tasks worker -Q crawler --loglevel=debug
   ```

### Workers Not Registering Tasks

- Ensure you've restarted services after code changes
- Check `backend/crawler/tasks.py` for correct task definitions
- Verify queue names match (crawler, nlp_queue)

### Beat Not Scheduling Tasks

- Check `beat.log` for scheduler activity
- Verify beat_schedule is defined in `backend/crawler/tasks.py`
- Ensure Beat service is running (not just workers)

### High CPU Usage

- Reduce worker concurrency:
  ```powershell
  # Edit service
  nssm edit DarkWebCrawler
  # Change AppParameters to include: --concurrency=2
  ```

### MinIO Storage Full

- Check MinIO console: http://localhost:9001
- Delete old objects or increase storage
- System will fallback to local filesystem automatically

## Uninstalling Services

To remove all services:

```powershell
# Run as Administrator
.\scripts\uninstall_all_services.ps1

# Or confirm without prompt
.\scripts\uninstall_all_services.ps1 -Confirm
```

## Advanced Configuration

### Custom Service Parameters

Edit individual services with NSSM:

```powershell
nssm edit DarkWebCrawler
```

You can modify:
- Concurrency level
- Pool type (solo, threads, gevent)
- Queue subscriptions
- Environment variables

### Service Dependencies

If Redis/PostgreSQL are Windows services, set dependencies:

```powershell
# Example: Make crawler depend on Redis
nssm set DarkWebCrawler DependOnService Redis PostgreSQL
```

### Environment Variables

Add environment variables to services:

```powershell
nssm set DarkWebCrawler AppEnvironmentExtra "PYTHONUNBUFFERED=1"
```

### Log Rotation Settings

Adjust log rotation (default: 10MB):

```powershell
# Set to 50MB
nssm set DarkWebCrawler AppRotateBytes 52428800
```

## Production Checklist

- [ ] NSSM installed and in PATH
- [ ] All services installed and running
- [ ] Health monitoring scheduled task created
- [ ] Service dependencies configured (if using Redis/PostgreSQL as services)
- [ ] Log rotation configured
- [ ] Flower monitoring setup (optional)
- [ ] Database backup schedule in place
- [ ] MinIO storage capacity monitored
- [ ] Firewall rules configured (if remote access needed)
- [ ] Alert system configured for failures
- [ ] Documentation updated with any custom configurations

## Next Steps

1. **Set up monitoring alerts**: Configure email/SMS alerts when services fail
2. **Database maintenance**: Schedule PostgreSQL backups and cleanup
3. **Storage management**: Set up MinIO retention policies or cleanup jobs
4. **Performance tuning**: Adjust concurrency based on load
5. **Security hardening**: Review service account permissions and network access

## Support

For issues or questions:
- Check logs in `D:\Dark Web\logs\`
- Run health check: `.\scripts\monitor_services.ps1 -RunOnce -Verbose`
- Review troubleshooting guide in `TROUBLESHOOTING.md`
- Inspect Celery workers: `celery -A backend.crawler.tasks inspect stats`
