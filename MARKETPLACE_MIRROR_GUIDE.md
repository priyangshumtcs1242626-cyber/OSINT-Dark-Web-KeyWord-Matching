# Marketplace Mirror Management System - User Guide

## Overview

The Marketplace Mirror Management System provides intelligent, automated handling of dark web marketplace URLs, including:

- **Auto-Discovery**: Automatically finds new mirror URLs from trusted sources (Dread, Telegram)
- **Health Monitoring**: Continuous health checks of all marketplace URLs and mirrors
- **Automatic Failover**: Switches to healthy mirrors when primary URLs fail
- **Change Tracking**: Complete audit log of all URL changes and switchovers
- **Real-time Notifications**: Alerts when URLs change or all mirrors go offline
- **Encrypted Storage**: All URLs stored encrypted in database
- **API Management**: Full REST API for marketplace and mirror operations

---

## Architecture

### Database Models

1. **Marketplace**: Master table for marketplaces/forums
   - Encrypted primary URL
   - Status, priority, category metadata
   - Auto-discovery and switchover settings
   - Links to mirrors, health checks, change logs

2. **MarketplaceMirror**: Alternative URLs for each marketplace
   - Encrypted mirror URL
   - Health status (healthy, degraded, offline, unverified)
   - Verification source (Dread, Telegram, manual, etc.)
   - Performance metrics (response time, success rate, uptime)

3. **MirrorHealthCheck**: Historical health check data
   - Accessibility status
   - HTTP status code, response time
   - Content validation results
   - Error details

4. **URLChangeLog**: Audit trail of all URL changes
   - Change type (primary update, mirror added/removed, switchover)
   - Old and new URLs
   - Reason and initiator
   - Timestamp

5. **MirrorDiscoverySource**: Trusted sources for finding mirrors
   - Dread threads, Telegram channels
   - Scraping configuration
   - Accuracy metrics

### Celery Tasks

1. **check_all_mirrors_health** (every 15 minutes)
   - Checks health of all marketplace URLs and mirrors
   - Updates mirror status based on results
   - Triggers automatic switchover if needed
   - Sends alerts when all mirrors go offline

2. **discover_mirrors_from_dread** (hourly)
   - Scrapes Dread forum for new mirror announcements
   - Adds unverified mirrors to database
   - Logs discoveries and sends notifications

3. **discover_mirrors_from_telegram** (every 2 hours)
   - Monitors Telegram channels for mirror updates
   - Requires Telegram API credentials

4. **cleanup_old_health_checks** (daily at 3 AM)
   - Removes health check records older than 30 days
   - Keeps database size manageable

---

## Installation & Setup

### 1. Run Database Migration

```powershell
cd "d:\Dark Web"
python scripts/setup_marketplace_system.py
```

This will:
- Create new database tables
- Seed 14 initial marketplaces
- Add trusted discovery sources

### 2. Configure Encryption Key

**IMPORTANT**: Set a persistent encryption key for URL storage

```powershell
# Generate a new key (one-time only)
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"

# Set as environment variable (add to your PowerShell profile)
$env:URL_ENCRYPTION_KEY = "your-generated-key-here"
```

**⚠️ WARNING**: If you lose this key, all encrypted URLs become unrecoverable!

### 3. Restart Celery Services

After adding the new tasks, restart Beat and workers:

```powershell
# Stop existing services
nssm stop DarkWebBeat
nssm stop DarkWebCrawler

# Start with new configuration
nssm start DarkWebBeat
nssm start DarkWebCrawler
```

### 4. Verify Tasks Running

Check logs to confirm new tasks are scheduled:

```powershell
# Check Beat scheduler log
Get-Content "d:\Dark Web\logs\celery_beat.log" -Tail 20

# You should see:
# - check_all_mirrors_health scheduled every 15 minutes
# - discover_mirrors_from_dread scheduled hourly
```

---

## API Usage

### Base URL
```
http://localhost:8000/api/v1/marketplaces
```

### Authentication
All endpoints require authentication. Include JWT token in headers:
```
Authorization: Bearer <your-token>
```

---

## API Endpoints

### Marketplace Management

#### List All Marketplaces
```http
GET /api/v1/marketplaces?status=active&category=marketplace
```

**Response**:
```json
[
  {
    "id": 1,
    "name": "Abacus Market",
    "category": "marketplace",
    "status": "active",
    "priority": 9,
    "current_url": "http://abacusli5gzc...onion",
    "mirror_count": 3,
    "healthy_mirrors": 2,
    "last_verified_at": "2024-01-15T10:30:00Z",
    "created_at": "2024-01-01T00:00:00Z"
  }
]
```

#### Get Marketplace Details
```http
GET /api/v1/marketplaces/{id}
```

**Response** includes:
- Full marketplace details
- Recent health checks (last 10)
- Recent URL changes (last 10)
- All mirrors with status

#### Create New Marketplace
```http
POST /api/v1/marketplaces
Content-Type: application/json

{
  "name": "Example Market",
  "primary_url": "http://example...onion",
  "category": "marketplace",
  "marketplace_type": "drugs, fraud",
  "priority": 7,
  "crawl_frequency": 21600,
  "enable_mirror_discovery": true,
  "auto_switchover": true,
  "dread_thread_url": "http://dread...onion/d/ExampleMarket",
  "tags": {"verified": true, "escrow": true}
}
```

#### Update Marketplace
```http
PUT /api/v1/marketplaces/{id}
Content-Type: application/json

{
  "status": "offline",
  "priority": 5,
  "is_monitored": false
}
```

#### Delete Marketplace
```http
DELETE /api/v1/marketplaces/{id}
```

---

### Mirror Management

#### List Mirrors for Marketplace
```http
GET /api/v1/marketplaces/{id}/mirrors?status=healthy
```

**Response**:
```json
[
  {
    "id": 1,
    "marketplace_id": 1,
    "url": "http://mirror1...onion",
    "status": "healthy",
    "priority": 8,
    "verification_source": "dread_forum",
    "is_official": true,
    "avg_response_time": 1250.5,
    "success_rate": 0.95,
    "last_check_at": "2024-01-15T10:30:00Z",
    "discovered_at": "2024-01-10T15:00:00Z"
  }
]
```

#### Add New Mirror
```http
POST /api/v1/marketplaces/{id}/mirrors
Content-Type: application/json

{
  "url": "http://newmirror...onion",
  "verification_source": "manual",
  "is_official": false,
  "priority": 6,
  "notes": "Found on Dread announcements"
}
```

#### Update Mirror Status
```http
PUT /api/v1/marketplaces/mirrors/{mirror_id}
Content-Type: application/json

{
  "status": "healthy",
  "priority": 8,
  "is_official": true
}
```

#### Delete Mirror
```http
DELETE /api/v1/marketplaces/mirrors/{mirror_id}
```

---

### Health & Monitoring

#### Trigger Manual Health Check
```http
POST /api/v1/marketplaces/{id}/check-health
```

**Response**:
```json
{
  "marketplace_id": 1,
  "primary_check": {
    "is_accessible": true,
    "response_time": 1234.5,
    "http_status": 200
  },
  "mirror_checks": [
    {
      "mirror_id": 1,
      "url": "http://mirror...onion",
      "is_accessible": true,
      "response_time": 987.3
    }
  ],
  "timestamp": "2024-01-15T10:30:00Z"
}
```

#### Manual Switchover to Mirror
```http
POST /api/v1/marketplaces/{id}/switchover?mirror_id=5
```

Or auto-select best mirror:
```http
POST /api/v1/marketplaces/{id}/switchover
```

**Response**:
```json
{
  "message": "Switchover complete",
  "new_url": "http://newmirror...onion",
  "marketplace_id": 1,
  "timestamp": "2024-01-15T10:30:00Z"
}
```

#### Get Health History
```http
GET /api/v1/marketplaces/{id}/health-history?hours=24
```

Returns all health checks in last 24 hours.

#### Get URL Change Log
```http
GET /api/v1/marketplaces/{id}/changelog?limit=50
```

**Response**:
```json
[
  {
    "id": 123,
    "marketplace_id": 1,
    "change_type": "switchover",
    "change_timestamp": "2024-01-15T10:00:00Z",
    "reason": "Primary URL offline",
    "initiated_by": "system"
  }
]
```

---

### Analytics

#### Get System Overview
```http
GET /api/v1/marketplaces/stats/overview
```

**Response**:
```json
{
  "total_marketplaces": 14,
  "active_marketplaces": 12,
  "offline_marketplaces": 2,
  "total_mirrors": 45,
  "healthy_mirrors": 38,
  "degraded_mirrors": 7,
  "health_checks_24h": 672,
  "successful_checks_24h": 640,
  "success_rate_24h": 95.24,
  "timestamp": "2024-01-15T10:30:00Z"
}
```

---

## How It Works

### Automatic Mirror Discovery

1. **Dread Scraping**:
   - Every hour, scrapes configured Dread threads
   - Extracts .onion URLs using regex patterns
   - Checks if URL already in database
   - Adds new mirrors with `unverified` status
   - Sends notification to analysts

2. **Telegram Monitoring** (optional):
   - Monitors Telegram announcement channels
   - Requires `telethon` library and API credentials
   - Same workflow as Dread scraping

### Automatic Switchover Logic

1. **Health Check Detects Failure**:
   - Primary URL fails 5 consecutive checks
   - Marked as offline

2. **Find Best Mirror**:
   - Filter mirrors with `healthy` or `degraded` status
   - Sort by priority (high to low)
   - Sort by response time (low to high)
   - Select top mirror

3. **Perform Switchover**:
   - Update marketplace `primary_url` to mirror URL
   - Log change in `URLChangeLog`
   - Send notification to analysts
   - Continue crawling with new URL

### Content Validation

Health checks validate content, not just connectivity:
- Checks for expected page elements (login form, search, etc.)
- Counts marketplace-specific DOM elements
- Marks mirror as `healthy` only if content matches expected signature

This prevents false positives from:
- Seized marketplaces showing law enforcement banners
- Phishing sites impersonating real marketplaces
- Error pages that return HTTP 200

---

## Initial Marketplaces

The system includes these 14 marketplaces out of the box:

### Active Marketplaces
1. **Abacus Market** - Drugs, fraud, digital goods (Priority 9)
2. **STYX Market** - Fraud, stolen data, hacking (Priority 8)
3. **Brian's Club** - Stolen credit cards (Priority 8)
4. **Russian Market** - Fraud, malware (Priority 9, Russian)
5. **Exodus Marketplace** - Drugs, fraud (Priority 7)
6. **TorZon Market** - Drugs, digital goods (Priority 8)
7. **WeTheNorth** - Canada-focused (Priority 7)
8. **RAMP** - Russian market (Priority 7)

### Forums
9. **Dread** - Primary discussion forum (Priority 10) ⭐
10. **CryptBB** - Carding forum (Priority 7)
11. **LeakBase** - Data breach forum (Priority 8)
12. **FreeHacks** - Hacking tutorials (Priority 6)
13. **BHF (BlackHatForum)** - Blackhat discussion (Priority 7)
14. **DarkForums** - General discussion (Priority 6)

**⭐ Dread** has highest priority as it's the source for mirror announcements.

---

## Monitoring & Alerts

### Notification Types

1. **marketplace_all_mirrors_down**:
   - Triggered when primary AND all mirrors fail
   - Critical alert - marketplace may be seized or offline

2. **marketplace_url_switchover**:
   - Triggered on automatic switchover
   - Informational - system adapting to failures

3. **new_mirror_discovered**:
   - Triggered when auto-discovery finds new mirror
   - Requires analyst approval before use

### Notification Configuration

Edit `backend/notifications/service.py` to configure:
- Email notifications
- Slack webhooks
- Custom alerting endpoints

---

## Best Practices

### Priority Levels (1-10)

- **10**: Critical sources (Dread, high-value targets)
- **8-9**: Important marketplaces (Abacus, Russian Market)
- **6-7**: Standard marketplaces and forums
- **4-5**: Low-priority or experimental targets
- **1-3**: Rarely used or archived

Higher priority = more frequent crawls and health checks.

### Crawl Frequency

- **2-4 hours**: High-priority active marketplaces
- **6 hours**: Standard marketplaces
- **12 hours**: Forums and low-priority targets

### Mirror Verification

Always verify newly discovered mirrors before marking as `official`:

1. Check multiple sources (Dread + Telegram)
2. Verify PGP-signed announcements when available
3. Test manually via Tor Browser
4. Look for legitimate login pages, not phishing

### Security

- **Never share encryption key**: Loss = all URLs unrecoverable
- **Rotate keys periodically**: Use database backup before rotation
- **Audit change logs**: Review `URLChangeLog` for suspicious activity
- **Monitor notifications**: Investigate unexpected switchovers

---

## Troubleshooting

### Mirror Discovery Not Working

**Check Dread URLs**:
```sql
SELECT name, dread_thread_url FROM marketplaces WHERE dread_thread_url IS NOT NULL;
```

**Check discovery sources**:
```sql
SELECT * FROM mirror_discovery_sources WHERE is_active = true;
```

**Check Celery logs**:
```powershell
Get-Content "d:\Dark Web\logs\celery_beat.log" | Select-String "discover_mirrors"
```

### Health Checks Failing

**Check Tor connectivity**:
```powershell
curl --socks5 127.0.0.1:9050 https://check.torproject.org/
```

**Check health check task**:
```sql
SELECT * FROM mirror_health_checks 
ORDER BY check_timestamp DESC 
LIMIT 10;
```

**Manual health check**:
```bash
curl -X POST http://localhost:8000/api/v1/marketplaces/1/check-health \
  -H "Authorization: Bearer <token>"
```

### Automatic Switchover Not Happening

**Check marketplace settings**:
```sql
SELECT name, auto_switchover, status FROM marketplaces WHERE id = 1;
```

**Verify healthy mirrors exist**:
```sql
SELECT * FROM marketplace_mirrors 
WHERE marketplace_id = 1 AND status = 'healthy';
```

**Check change log**:
```sql
SELECT * FROM url_change_logs 
WHERE marketplace_id = 1 
ORDER BY change_timestamp DESC;
```

---

## Database Queries

### Find Marketplaces Needing Attention

```sql
-- Marketplaces with no healthy mirrors
SELECT m.name, m.status, COUNT(mm.id) as mirror_count
FROM marketplaces m
LEFT JOIN marketplace_mirrors mm ON m.id = mm.marketplace_id AND mm.status = 'healthy'
GROUP BY m.id, m.name, m.status
HAVING COUNT(mm.id) = 0;
```

### Mirror Performance Report

```sql
-- Best performing mirrors by response time
SELECT m.name, mm.url, mm.avg_response_time, mm.success_rate, mm.status
FROM marketplace_mirrors mm
JOIN marketplaces m ON mm.marketplace_id = m.id
WHERE mm.status = 'healthy'
ORDER BY mm.avg_response_time ASC
LIMIT 10;
```

### Recent URL Changes

```sql
-- All URL changes in last 7 days
SELECT m.name, uc.change_type, uc.reason, uc.initiated_by, uc.change_timestamp
FROM url_change_logs uc
JOIN marketplaces m ON uc.marketplace_id = m.id
WHERE uc.change_timestamp >= NOW() - INTERVAL '7 days'
ORDER BY uc.change_timestamp DESC;
```

### Health Check Success Rate

```sql
-- Success rate by marketplace (last 24 hours)
SELECT 
    m.name,
    COUNT(*) as total_checks,
    SUM(CASE WHEN hc.is_accessible THEN 1 ELSE 0 END) as successful,
    ROUND(100.0 * SUM(CASE WHEN hc.is_accessible THEN 1 ELSE 0 END) / COUNT(*), 2) as success_rate
FROM mirror_health_checks hc
JOIN marketplaces m ON hc.marketplace_id = m.id
WHERE hc.check_timestamp >= NOW() - INTERVAL '24 hours'
GROUP BY m.id, m.name
ORDER BY success_rate DESC;
```

---

## Integration with Existing Crawler

The marketplace management system integrates seamlessly:

1. **`crawl_target` function** now automatically:
   - Uses `marketplace.current_url` (primary or best mirror)
   - Falls back to healthy mirrors if primary fails
   - Logs URL changes when switching

2. **`schedule_crawls` function**:
   - Works with both `MonitoringTarget` (old) and `Marketplace` (new)
   - Respects priority levels for scheduling
   - Can gradually migrate targets to marketplace system

### Migration Path

**Option 1 - Keep Both Systems**:
- Use `MonitoringTarget` for non-marketplace targets (paste sites, blogs)
- Use `Marketplace` for marketplaces and forums

**Option 2 - Full Migration**:
```python
# Example migration script
from backend.models import MonitoringTarget
from backend.models_marketplace import Marketplace

targets = db.query(MonitoringTarget).all()
for target in targets:
    marketplace = Marketplace(
        name=target.name,
        primary_url=target.url,
        category="marketplace",
        crawl_frequency=target.crawl_frequency,
        # ... other fields
    )
    db.add(marketplace)
db.commit()
```

---

## Advanced Features

### Custom Health Check Logic

Edit `check_url_health()` in `backend/tasks_marketplace.py`:

```python
# Add marketplace-specific validation
if marketplace.name == "Abacus Market":
    # Check for Abacus-specific elements
    if soup.find('div', class_='abacus-header'):
        health_check.content_signature_match = True
```

### Custom Discovery Sources

Add new sources beyond Dread/Telegram:

```sql
INSERT INTO mirror_discovery_sources (name, source_type, url, is_active)
VALUES ('Custom Forum', 'official_site', 'http://custom...onion', true);
```

Implement scraping logic in `backend/tasks_marketplace.py`.

### Webhook Notifications

Configure webhooks for external integrations:

```python
# In backend/notifications/service.py
def send_notification(event_type, data):
    if event_type == "marketplace_url_switchover":
        requests.post(
            "https://your-webhook-url.com/alerts",
            json=data
        )
```

---

## Maintenance

### Regular Tasks

**Weekly**:
- Review new discovered mirrors
- Approve verified mirrors
- Check for marketplaces with all mirrors offline

**Monthly**:
- Audit URL change logs
- Review and adjust priority levels
- Update Dread thread URLs if changed
- Backup encryption key

**As Needed**:
- Add new marketplaces as they emerge
- Remove exit-scammed or seized marketplaces
- Update discovery source URLs

---

## Support & Resources

- **API Documentation**: http://localhost:8000/docs
- **Database Schema**: See `backend/models_marketplace.py`
- **Task Implementation**: See `backend/tasks_marketplace.py`
- **Logs**: `d:\Dark Web\logs\celery_beat.log` and `celery_worker.log`

---

## Summary

The Marketplace Mirror Management System transforms your static monitoring into an adaptive, intelligent system that:

✅ **Automatically discovers** new mirrors from trusted sources
✅ **Continuously validates** URL health and content
✅ **Seamlessly switches** to working mirrors when failures occur
✅ **Tracks all changes** in comprehensive audit logs
✅ **Alerts analysts** to critical events
✅ **Encrypts all URLs** for security
✅ **Provides full API** for programmatic control

Your dark web monitoring is now resilient to the constantly changing nature of these platforms!
