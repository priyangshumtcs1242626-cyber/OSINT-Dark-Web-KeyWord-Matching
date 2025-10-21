# Deployment Checklist

Use this checklist to ensure proper deployment of the Dark Web Intelligence & Monitoring System.

---

## Pre-Deployment

### System Requirements
- [ ] Windows 10/11 or Windows Server 2019+
- [ ] Python 3.12+ installed
- [ ] PostgreSQL 15+ installed and running
- [ ] Redis 7+ (or Memurai) installed and running
- [ ] Tor Browser/Service installed and configured
- [ ] Docker Desktop installed (if using containers)
- [ ] Minimum 8GB RAM (16GB+ recommended)
- [ ] 50GB+ free disk space

### Network Requirements
- [ ] Ports available: 8000 (API), 5432 (PostgreSQL), 6379 (Redis), 9050 (Tor SOCKS), 9051 (Tor Control)
- [ ] Internet connection for package downloads
- [ ] Firewall rules configured (if needed)

---

## Installation

### 1. Project Setup
- [ ] Clone/download project to `d:\Dark Web`
- [ ] Open PowerShell as Administrator
- [ ] Navigate to project directory

### 2. Python Environment
```powershell
# Virtual environment (recommended)
- [ ] python -m venv venv
- [ ] .\venv\Scripts\Activate.ps1
```

### 3. Dependencies
```powershell
- [ ] pip install --upgrade pip
- [ ] pip install -r requirements.txt
```

**Verify installations:**
- [ ] `pip list | Select-String fastapi`
- [ ] `pip list | Select-String celery`
- [ ] `pip list | Select-String transformers`

### 4. Configuration
- [ ] Copy `.env.example` to `.env`
- [ ] Edit `.env` with production values

**Critical settings to configure:**
```bash
# Security (REQUIRED - CHANGE THESE!)
- [ ] SECRET_KEY=<generate-random-key>
- [ ] JWT_SECRET_KEY=<generate-random-key>
- [ ] DATA_ENCRYPTION_KEY=<generate-random-key>

# Database
- [ ] DATABASE_URL=postgresql://...
- [ ] Test connection: psql -U darkweb_user -d darkweb_intel

# Redis
- [ ] REDIS_URL=redis://localhost:6379/0
- [ ] Test connection: redis-cli ping

# Tor
- [ ] TOR_SOCKS_PORT=9050
- [ ] TOR_CONTROL_PORT=9051
- [ ] Test: curl --socks5-hostname 127.0.0.1:9050 https://check.torproject.org/api/ip

# Email (if using)
- [ ] SENDGRID_API_KEY=... or configure SMTP

# Storage
- [ ] Configure MinIO or AWS S3 credentials
```

### 5. Database Initialization
```powershell
- [ ] python scripts\init_db.py
```

**Verify:**
- [ ] Tables created in database
- [ ] Admin user exists (admin / Admin@123456)
- [ ] No errors in output

### 6. NLP Models
```powershell
- [ ] python scripts\download_models.py
```

**Verify:**
- [ ] `models\cyberbert\` directory exists
- [ ] Model files present (~500MB)
- [ ] No download errors

---

## Security Hardening

### Authentication
- [ ] Change admin password immediately
- [ ] Create additional user accounts with appropriate roles
- [ ] Set strong password policy (12+ chars, special chars)
- [ ] Configure JWT token expiry appropriately

### Secrets Management
- [ ] Generate strong random keys for SECRET_KEY, JWT_SECRET_KEY
- [ ] Never commit `.env` to version control (already in .gitignore)
- [ ] Restrict `.env` file permissions
- [ ] Consider using environment variables or secrets manager in production

### Database Security
- [ ] Enable PostgreSQL SSL/TLS
- [ ] Use strong database passwords
- [ ] Restrict database network access
- [ ] Enable transparent data encryption (TDE)
- [ ] Regular automated backups configured

### Network Security
- [ ] Enable HTTPS/TLS for API (configure Nginx)
- [ ] Use firewall rules to restrict access
- [ ] Consider VPN for remote access
- [ ] Rate limiting enabled
- [ ] CORS properly configured

### Application Security
- [ ] Set `DEBUG=False` in production
- [ ] Review audit logging configuration
- [ ] Configure data retention policies
- [ ] Implement IP whitelisting (if applicable)

---

## Service Configuration

### Tor Service
```powershell
# Edit torrc
- [ ] ControlPort 9051
- [ ] CookieAuthentication 1
- [ ] SocksPort 9050

# Test
- [ ] sc query tor
- [ ] curl --socks5-hostname 127.0.0.1:9050 https://check.torproject.org/api/ip
```

### PostgreSQL
```powershell
# Test connection
- [ ] psql -U darkweb_user -d darkweb_intel -h localhost

# Backup configuration
- [ ] Configure pg_dump schedule
- [ ] Test backup restore
```

### Redis
```powershell
# Test
- [ ] redis-cli ping
- [ ] redis-cli INFO
```

---

## Application Startup

### Option 1: Docker Compose (Recommended)
```powershell
- [ ] docker-compose build
- [ ] docker-compose up -d
- [ ] docker-compose ps  # Verify all services running
- [ ] docker-compose logs backend  # Check for errors
```

**Verify Docker services:**
- [ ] postgres (healthy)
- [ ] redis (healthy)
- [ ] minio (healthy)
- [ ] tor (running)
- [ ] backend (running)
- [ ] celery_crawler (running)
- [ ] celery_nlp (running)
- [ ] celery_beat (running)

### Option 2: Manual Start

**Terminal 1 - API Server:**
```powershell
- [ ] python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

**Terminal 2 - Crawler Worker:**
```powershell
- [ ] celery -A backend.crawler.tasks worker --loglevel=info -Q crawler_queue --concurrency=5
```

**Terminal 3 - NLP Worker:**
```powershell
- [ ] celery -A backend.nlp.tasks worker --loglevel=info -Q nlp_queue --concurrency=3
```

**Terminal 4 - Scheduler:**
```powershell
- [ ] celery -A backend.crawler.tasks beat --loglevel=info
```

**Terminal 5 - Flower (Optional):**
```powershell
- [ ] celery -A backend.crawler.tasks flower --port=5555
```

---

## Verification & Testing

### Health Checks
- [ ] API Health: http://localhost:8000/health
  - Expected: `{"status": "healthy", "components": {"database": "healthy", "redis": "healthy"}}`

- [ ] API Docs: http://localhost:8000/docs
  - Expected: Swagger UI loads

- [ ] Flower: http://localhost:5555
  - Expected: Task monitor dashboard

### Authentication Test
```powershell
# Test login
- [ ] curl -X POST http://localhost:8000/api/v1/auth/login \
      -H "Content-Type: application/x-www-form-urlencoded" \
      -d "username=admin&password=Admin@123456"

# Expected: {"access_token": "...", "token_type": "bearer"}
```

### Tor Connection Test
```python
- [ ] python
from backend.tor.controller import get_tor_controller
controller = get_tor_controller()
print(controller.check_tor_connection())
# Expected: True
```

### Database Test
```python
- [ ] python
from backend.database import SessionLocal
db = SessionLocal()
result = db.execute("SELECT COUNT(*) FROM users").fetchone()
print(f"Users: {result[0]}")
# Expected: Users: 1 (admin)
```

### NLP Test
```python
- [ ] python
from backend.nlp.classifier import get_classifier
classifier = get_classifier()
result = classifier.classify("selling admin credentials for university.edu")
print(result['threat_type'], result['threat_level'])
# Expected: credential_leak high (or similar)
```

---

## Initial Configuration

### Create Monitoring Targets
```python
- [ ] Use API to add first dark web target
- [ ] Verify target appears in database
- [ ] Check target is marked as active
```

### Create Watchlists
```python
- [ ] Create test watchlist with keywords
- [ ] Add patterns (keyword, regex, wildcard)
- [ ] Verify patterns compile correctly
```

### Configure Alerts
```python
- [ ] Configure email recipients
- [ ] Test email notification
- [ ] Configure webhook endpoints (if applicable)
- [ ] Set up Slack integration (if applicable)
```

### Test Crawling
```python
- [ ] Trigger manual crawl of test target
- [ ] Verify crawl completes successfully
- [ ] Check screenshots saved to storage
- [ ] Verify findings recorded in database
```

---

## Monitoring Setup

### Prometheus
- [ ] Access: http://localhost:9090
- [ ] Verify metrics being collected
- [ ] Check scrape targets

### Grafana
- [ ] Access: http://localhost:3001
- [ ] Login: admin / admin
- [ ] Change default password
- [ ] Import dashboards from `monitoring/grafana/dashboards/`
- [ ] Configure alerting rules

### Logging
- [ ] Verify logs writing to `logs/darkweb_intel.log`
- [ ] Check audit logs enabled: `logs/audit.log`
- [ ] Configure log rotation
- [ ] Set up centralized logging (ELK stack, Splunk, etc.)

---

## Backup & Recovery

### Database Backups
```powershell
# Configure automated backup
- [ ] Create backup script
- [ ] Schedule daily backups (Task Scheduler)
- [ ] Test restore procedure
- [ ] Store backups off-site

# Example backup command
pg_dump -U darkweb_user darkweb_intel > backup_$(Get-Date -Format 'yyyyMMdd').sql
```

### Evidence Backups
```powershell
# MinIO/S3 backups
- [ ] Configure bucket versioning
- [ ] Set up backup sync to secondary location
- [ ] Test evidence retrieval
```

### Configuration Backups
```powershell
- [ ] Backup .env file (encrypted!)
- [ ] Backup nginx configuration
- [ ] Backup Tor configuration
- [ ] Document all custom settings
```

---

## Performance Tuning

### Database
- [ ] Analyze query performance
- [ ] Add indexes as needed (already defined in models)
- [ ] Configure connection pooling (already configured)
- [ ] Tune PostgreSQL parameters for workload

### Celery
- [ ] Adjust worker concurrency based on CPU/RAM
- [ ] Monitor task queue lengths in Flower
- [ ] Configure task retry policies
- [ ] Set appropriate task timeouts

### Crawling
- [ ] Tune `CONCURRENT_CRAWLERS` for optimal throughput
- [ ] Adjust crawl delays to avoid detection
- [ ] Monitor Tor circuit health
- [ ] Optimize screenshot settings

### NLP
- [ ] Enable GPU if available (`NLP_USE_GPU=True`)
- [ ] Adjust batch size based on RAM
- [ ] Use ONNX Runtime for 2-5x speedup
- [ ] Consider model quantization for speed

---

## Documentation

### Internal Documentation
- [ ] Document deployment process
- [ ] Create runbook for common issues
- [ ] Document custom configurations
- [ ] Create incident response procedures

### User Training
- [ ] Train analysts on dashboard usage
- [ ] Document watchlist creation best practices
- [ ] Create alert response workflows
- [ ] Document evidence retrieval procedures

---

## Legal & Compliance

### Authorization
- [ ] Obtain written authorization for monitoring activities
- [ ] Document scope of authorized monitoring
- [ ] Maintain authorization records

### Compliance
- [ ] Review GDPR/CCPA requirements
- [ ] Configure data retention policies
- [ ] Enable audit logging
- [ ] Document data handling procedures
- [ ] Conduct privacy impact assessment

### Terms of Service
- [ ] Review target site terms of service
- [ ] Ensure monitoring is within legal bounds
- [ ] Document compliance measures

---

## Production Readiness

### Pre-Launch Checklist
- [ ] All security settings configured
- [ ] All default passwords changed
- [ ] HTTPS/TLS enabled
- [ ] Monitoring and alerting configured
- [ ] Backups tested and automated
- [ ] Documentation complete
- [ ] Team trained
- [ ] Incident response plan in place
- [ ] Legal review completed
- [ ] Performance tested under load

### Launch Checklist
- [ ] Start all services
- [ ] Verify health checks passing
- [ ] Monitor logs for errors
- [ ] Test end-to-end workflow
- [ ] Notify stakeholders
- [ ] Begin monitoring operations

---

## Post-Deployment

### First 24 Hours
- [ ] Monitor all services continuously
- [ ] Check for errors in logs
- [ ] Verify Tor circuits renewing
- [ ] Confirm crawls completing successfully
- [ ] Test alert delivery
- [ ] Review initial findings

### First Week
- [ ] Review system performance metrics
- [ ] Optimize crawler schedules
- [ ] Refine watchlist patterns
- [ ] Address any issues discovered
- [ ] Collect user feedback
- [ ] Fine-tune alert thresholds

### Ongoing Maintenance
- [ ] Weekly: Review logs and metrics
- [ ] Weekly: Verify backups
- [ ] Monthly: Update dependencies
- [ ] Monthly: Review and rotate secrets
- [ ] Quarterly: Security audit
- [ ] Quarterly: Performance review
- [ ] Annually: Disaster recovery test

---

## Troubleshooting Reference

If issues arise, consult:
- [ ] `TROUBLESHOOTING.md` - Common issues and solutions
- [ ] Logs in `logs/` directory
- [ ] Health endpoint: http://localhost:8000/health
- [ ] Flower task monitor: http://localhost:5555
- [ ] API documentation: http://localhost:8000/docs

---

## Sign-Off

### Deployment Team
- [ ] System Administrator: _________________ Date: _______
- [ ] Security Officer: _________________ Date: _______
- [ ] Project Manager: _________________ Date: _______

### Approval
- [ ] Legal Counsel: _________________ Date: _______
- [ ] Management: _________________ Date: _______

---

## Notes

Use this space to document any deployment-specific details or deviations from standard procedure:

```
_____________________________________________________________________

_____________________________________________________________________

_____________________________________________________________________
```

---

**Deployment Status**: [ ] Not Started  [ ] In Progress  [ ] Completed  [ ] Verified

**Production Launch Date**: ___________________

**System Version**: 1.0.0

**Last Updated**: October 2025
