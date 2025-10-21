# Marketplace Mirror Management - Quick Reference

## 🚀 Quick Start

### 1. Setup (One-Time)
```powershell
# Run database migration and seed data
python scripts/setup_marketplace_system.py

# Generate and set encryption key
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
$env:URL_ENCRYPTION_KEY = "your-key-here"

# Restart Celery services
nssm restart DarkWebBeat
nssm restart DarkWebCrawler
```

### 2. Verify Running
```powershell
# Check Beat scheduler log
Get-Content "logs\celery_beat.log" -Tail 20 | Select-String "check_all_mirrors"
```

---

## 📋 Common API Operations

### Authentication
```bash
# Get token
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"your-password"}'

# Use token in requests
export TOKEN="your-jwt-token"
```

### List Marketplaces
```bash
# All active marketplaces
curl http://localhost:8000/api/v1/marketplaces?status=active \
  -H "Authorization: Bearer $TOKEN"

# High-priority only
curl http://localhost:8000/api/v1/marketplaces?priority=8 \
  -H "Authorization: Bearer $TOKEN"
```

### Check Marketplace Health
```bash
# Manual health check
curl -X POST http://localhost:8000/api/v1/marketplaces/1/check-health \
  -H "Authorization: Bearer $TOKEN"
```

### Add New Mirror
```bash
curl -X POST http://localhost:8000/api/v1/marketplaces/1/mirrors \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "url": "http://newmirror...onion",
    "verification_source": "dread_forum",
    "priority": 8,
    "notes": "Official mirror from Dread announcement"
  }'
```

### Trigger Switchover
```bash
# Auto-select best mirror
curl -X POST http://localhost:8000/api/v1/marketplaces/1/switchover \
  -H "Authorization: Bearer $TOKEN"

# Switch to specific mirror
curl -X POST http://localhost:8000/api/v1/marketplaces/1/switchover?mirror_id=5 \
  -H "Authorization: Bearer $TOKEN"
```

### Get System Stats
```bash
curl http://localhost:8000/api/v1/marketplaces/stats/overview \
  -H "Authorization: Bearer $TOKEN"
```

---

## 🔍 Database Queries

### Check Marketplace Status
```sql
-- All marketplaces with mirror counts
SELECT 
    m.id,
    m.name,
    m.status,
    m.priority,
    COUNT(mm.id) as total_mirrors,
    SUM(CASE WHEN mm.status = 'healthy' THEN 1 ELSE 0 END) as healthy_mirrors
FROM marketplaces m
LEFT JOIN marketplace_mirrors mm ON m.id = mm.marketplace_id
GROUP BY m.id, m.name, m.status, m.priority
ORDER BY m.priority DESC;
```

### Find Offline Marketplaces
```sql
SELECT m.name, m.status, m.last_verified_at
FROM marketplaces m
WHERE m.status = 'offline' 
ORDER BY m.last_verified_at DESC;
```

### Recent URL Changes
```sql
SELECT 
    m.name,
    uc.change_type,
    uc.reason,
    uc.initiated_by,
    uc.change_timestamp
FROM url_change_logs uc
JOIN marketplaces m ON uc.marketplace_id = m.id
WHERE uc.change_timestamp >= NOW() - INTERVAL '7 days'
ORDER BY uc.change_timestamp DESC;
```

### Health Check Success Rate (24h)
```sql
SELECT 
    m.name,
    COUNT(*) as checks,
    SUM(CASE WHEN hc.is_accessible THEN 1 ELSE 0 END) as successful,
    ROUND(100.0 * SUM(CASE WHEN hc.is_accessible THEN 1 ELSE 0 END) / COUNT(*), 2) || '%' as success_rate
FROM mirror_health_checks hc
JOIN marketplaces m ON hc.marketplace_id = m.id
WHERE hc.check_timestamp >= NOW() - INTERVAL '24 hours'
GROUP BY m.name
ORDER BY success_rate DESC;
```

### Unverified Mirrors Needing Review
```sql
SELECT 
    m.name,
    mm.url,
    mm.verification_source,
    mm.discovered_at
FROM marketplace_mirrors mm
JOIN marketplaces m ON mm.marketplace_id = m.id
WHERE mm.status = 'unverified'
ORDER BY mm.discovered_at DESC;
```

---

## ⚙️ Celery Tasks

### Scheduled Tasks

| Task | Schedule | Purpose |
|------|----------|---------|
| `check_all_mirrors_health` | Every 15 min | Health checks all marketplace URLs |
| `discover_mirrors_from_dread` | Hourly | Scrapes Dread for new mirrors |
| `discover_mirrors_from_telegram` | Every 2 hours | Monitors Telegram channels |
| `cleanup_old_health_checks` | Daily 3 AM | Removes old health check records |

### Manual Task Execution
```python
from backend.tasks_marketplace import check_all_mirrors_health

# Trigger immediate health check
result = check_all_mirrors_health.apply_async()
print(result.get())
```

---

## 🛠️ Troubleshooting

### Health Checks Failing

```powershell
# Check Tor connectivity
curl --socks5 127.0.0.1:9050 https://check.torproject.org/

# Check Celery worker logs
Get-Content logs\celery_worker.log -Tail 50 | Select-String "health_check"

# Test manual health check via API
curl -X POST http://localhost:8000/api/v1/marketplaces/1/check-health \
  -H "Authorization: Bearer $TOKEN"
```

### Mirrors Not Being Discovered

```powershell
# Check Dread scraper logs
Get-Content logs\celery_worker.log -Tail 50 | Select-String "dread"

# Verify Dread URLs in database
# (Run in psql or pgAdmin)
SELECT name, dread_thread_url FROM marketplaces WHERE dread_thread_url IS NOT NULL;

# Manual trigger
python -c "from backend.tasks_marketplace import discover_mirrors_from_dread; discover_mirrors_from_dread.apply_async()"
```

### Automatic Switchover Not Working

```sql
-- Check marketplace auto_switchover setting
SELECT name, auto_switchover, status FROM marketplaces WHERE id = 1;

-- Check for healthy mirrors
SELECT * FROM marketplace_mirrors 
WHERE marketplace_id = 1 AND status = 'healthy';

-- Review switchover logs
SELECT * FROM url_change_logs 
WHERE marketplace_id = 1 AND change_type = 'switchover'
ORDER BY change_timestamp DESC;
```

---

## 📊 Monitoring Dashboard

### Python Script for Quick Status
```python
from backend.database import SessionLocal
from backend.models_marketplace import Marketplace, MarketplaceMirror

db = SessionLocal()

# Summary stats
total = db.query(Marketplace).count()
active = db.query(Marketplace).filter(Marketplace.status == 'active').count()
mirrors = db.query(MarketplaceMirror).filter(MarketplaceMirror.status == 'healthy').count()

print(f"Marketplaces: {active}/{total} active")
print(f"Healthy Mirrors: {mirrors}")

# List with health status
for mp in db.query(Marketplace).order_by(Marketplace.priority.desc()).all():
    healthy = len([m for m in mp.mirrors if m.status == 'healthy'])
    total_mirrors = len(mp.mirrors)
    print(f"{mp.name:25} | {mp.status:8} | Mirrors: {healthy}/{total_mirrors}")

db.close()
```

---

## 🔐 Security Checklist

- [ ] Encryption key set in environment variable
- [ ] Encryption key backed up securely
- [ ] Regular database backups scheduled
- [ ] API authentication enabled
- [ ] HTTPS enabled for production
- [ ] Change logs reviewed weekly
- [ ] Unverified mirrors reviewed before approval
- [ ] Notification alerts configured

---

## 📝 Workflow Examples

### Adding a New Marketplace

1. **Via API**:
```bash
curl -X POST http://localhost:8000/api/v1/marketplaces \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "New Market",
    "primary_url": "http://newmarket...onion",
    "category": "marketplace",
    "marketplace_type": "drugs, fraud",
    "priority": 7,
    "crawl_frequency": 21600,
    "enable_mirror_discovery": true,
    "dread_thread_url": "http://dread...onion/d/NewMarket"
  }'
```

2. **Via Database**:
```sql
INSERT INTO marketplaces (name, primary_url_encrypted, category, priority, status, is_monitored)
VALUES ('New Market', 'encrypted_url_here', 'marketplace', 7, 'active', true);
```

### Verifying a Discovered Mirror

1. **Check the mirror**:
```sql
SELECT * FROM marketplace_mirrors WHERE id = 123;
```

2. **Test manually** via Tor Browser

3. **Approve via API**:
```bash
curl -X PUT http://localhost:8000/api/v1/marketplaces/mirrors/123 \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"status": "healthy", "is_official": true, "priority": 8}'
```

### Investigating a Switchover

1. **Check change log**:
```sql
SELECT * FROM url_change_logs 
WHERE change_type = 'switchover' 
ORDER BY change_timestamp DESC 
LIMIT 5;
```

2. **Check health history**:
```sql
SELECT * FROM mirror_health_checks 
WHERE marketplace_id = 1 
ORDER BY check_timestamp DESC 
LIMIT 20;
```

3. **Verify new URL working**:
```bash
curl -X POST http://localhost:8000/api/v1/marketplaces/1/check-health \
  -H "Authorization: Bearer $TOKEN"
```

---

## 🎯 Priority Guide

| Priority | Use Case | Crawl Frequency |
|----------|----------|-----------------|
| 10 | Critical sources (Dread) | 2 hours |
| 8-9 | High-value marketplaces | 4 hours |
| 6-7 | Standard targets | 6 hours |
| 4-5 | Low-priority targets | 12 hours |
| 1-3 | Archived/experimental | 24 hours |

---

## 📞 Quick Help

- **API Docs**: http://localhost:8000/docs
- **Full Guide**: `MARKETPLACE_MIRROR_GUIDE.md`
- **Logs**: `d:\Dark Web\logs\`
- **Database**: PostgreSQL on localhost:5432

---

## 🎉 Initial Setup Complete When You See:

```
✓ Tables created successfully
✓ Marketplace data seeded successfully
✓ Discovery sources seeded successfully

Current database state:
  • Marketplaces: 14
  • Mirrors: 0
```

Then in Beat logs:
```
[check_all_mirrors_health] Starting comprehensive mirror health check
[discover_mirrors_from_dread] Starting Dread forum mirror discovery
```

**System is now fully operational!** 🚀
