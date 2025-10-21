# Dark Web Monitoring System - Production Setup Guide
## MTech Research Project Configuration

**IMPORTANT: This guide is for legitimate research purposes only. Ensure you have proper authorization and follow all applicable laws.**

---

## Prerequisites Checklist

### 1. Tor Browser Bundle Installation
- Download Tor Expert Bundle from: https://www.torproject.org/download/tor/
- Extract to: `C:\tor` (or your preferred location)
- Configure Tor control port authentication

### 2. Install Required System Dependencies
```powershell
# Install Tor as a Windows service (run as Administrator)
# Download NSSM (Non-Sucking Service Manager)
# Place tor.exe in service mode

# Verify Tor is running
Test-NetConnection -ComputerName 127.0.0.1 -Port 9050
Test-NetConnection -ComputerName 127.0.0.1 -Port 9051
```

### 3. Configure Tor Control Password
Create/edit torrc configuration file:
```
# Location: C:\tor\torrc
ControlPort 9051
HashedControlPassword <your_hashed_password>
SOCKSPort 9050
```

Generate hashed password:
```powershell
tor.exe --hash-password "your_password_here"
```M0roMPriyangshu315```
```

---

## System Architecture for Dark Marketplace Monitoring

### Components:
1. **Tor Network Integration** - Anonymous access to .onion sites
2. **Headless Browser (Firefox + Selenium)** - JavaScript-enabled crawling
3. **Pattern Matching Engine** - Real-time keyword detection
4. **PostgreSQL Database** - Structured data storage
5. **MinIO Object Storage** - Screenshots, HTML archives, evidence
6. **Celery Workers** - Distributed task processing
7. **NLP Classifier** - Content categorization
8. **Real-time Dashboard** - Live monitoring interface

---

## Installation Steps

### Step 1: Configure Environment Variables
Edit `.env` file with production settings:

```ini
# Tor Configuration (CRITICAL)
TOR_SOCKS_HOST=127.0.0.1
TOR_SOCKS_PORT=9050
TOR_CONTROL_PORT=9051
TOR_CONTROL_PASSWORD=your_actual_password_here
TOR_CIRCUIT_RENEWAL_INTERVAL=300

# Database (PostgreSQL)
DATABASE_URL=postgresql://postgres:your_db_password@localhost:5432/darkweb_monitoring

# Redis (Message Broker)
REDIS_URL=redis://localhost:6379/0
CELERY_BROKER_URL=redis://localhost:6379/1
CELERY_RESULT_BACKEND=redis://localhost:6379/2

# Storage (MinIO)
STORAGE_ENDPOINT=localhost:9000
STORAGE_ACCESS_KEY=your_minio_access_key
STORAGE_SECRET_KEY=your_minio_secret_key
STORAGE_SECURE=False

# Security Keys (already generated)
SECRET_KEY=<existing>
JWT_SECRET_KEY=<existing>
DATA_ENCRYPTION_KEY=<existing>

# Crawling Configuration
HEADLESS_BROWSER=True
CRAWL_DELAY_MIN=3
CRAWL_DELAY_MAX=7
CRAWL_MAX_RETRIES=5
PAGE_LOAD_TIMEOUT=45
CONCURRENT_CRAWLERS=5

# Research Safety
ENABLE_CONTENT_FILTERING=True
ENABLE_AUDIT_LOGGING=True
RESEARCHER_EMAIL=your.email@university.edu
```

### Step 2: Initialize Database Schema
```powershell
# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Run database initialization
python scripts\init_db.py

# Verify tables created
# You should see: monitoring_targets, findings, crawl_logs, watchlists, etc.
```

### Step 3: Configure Dark Marketplace Monitoring Targets
```powershell
# Run the production configuration script
python scripts\configure_darkweb_monitoring.py
```

### Step 4: Start All Services

#### Terminal 1: Start Uvicorn (FastAPI Backend)
```powershell
.\venv\Scripts\Activate.ps1
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8001 --reload
```

#### Terminal 2: Start Crawler Workers
```powershell
.\venv\Scripts\Activate.ps1
celery -A backend.crawler.tasks worker --loglevel=info --concurrency=5 -Q crawler -n crawler@%COMPUTERNAME%
```

#### Terminal 3: Start NLP Workers
```powershell
.\venv\Scripts\Activate.ps1
celery -A backend.nlp.tasks worker --loglevel=info --concurrency=2 -Q nlp -n nlp@%COMPUTERNAME%
```

#### Terminal 4: Start Celery Beat (Scheduler)
```powershell
.\venv\Scripts\Activate.ps1
celery -A backend.crawler.tasks beat --loglevel=info
```

#### Terminal 5: Start Flower (Monitoring UI)
```powershell
.\venv\Scripts\Activate.ps1
celery -A backend.crawler.tasks flower --port=5555
```

---

## Dark Marketplace Keywords Configuration

### Categories Being Monitored:

1. **Drugs & Narcotics**
   - cocaine, heroin, MDMA, LSD, cannabis, fentanyl, methamphetamine
   - pharma, prescription, opioids, stimulants

2. **Weapons & Explosives**
   - firearms, ammunition, explosives, grenades, C4, gunpowder
   - AK-47, Glock, pistol, rifle

3. **Stolen Data & Credentials**
   - dumps, CVV, fullz, SSN, passport, credit card
   - hacked account, database leak, breach

4. **Hacking Services**
   - DDoS, ransomware, malware, exploit, zero-day
   - phishing kit, botnet, RAT (Remote Access Trojan)

5. **Counterfeit Documents**
   - fake ID, passport scan, driver license, diploma
   - counterfeit money, forged documents

6. **Child Exploitation (CRITICAL - Immediate Alert)**
   - [Keywords redacted for safety - configured in secure database]
   - Auto-reported to NCMEC/law enforcement

7. **Human Trafficking**
   - escort service, trafficking, smuggling
   - [Context-dependent patterns]

### Pattern Matching Types:
- **Exact Keywords**: Fast Aho-Corasick matching
- **Regex Patterns**: Complex patterns (e.g., credit card numbers, Bitcoin addresses)
- **Contextual ML**: NLP-based classification for ambiguous content

---

## Real-Time Monitoring Workflow

1. **Target Discovery**: Crawler visits .onion marketplace URLs
2. **Content Extraction**: Full HTML + rendered JavaScript content
3. **Pattern Matching**: Real-time keyword detection (< 100ms)
4. **Evidence Capture**: Screenshot + HTML archive stored in MinIO
5. **NLP Classification**: Content categorized (threat level, category)
6. **Alert Generation**: High-severity findings trigger instant notifications
7. **Dashboard Update**: Live visualization of findings

---

## Dashboard Access

- **Main Dashboard**: http://localhost:8001/dashboard
- **API Documentation**: http://localhost:8001/docs
- **Flower (Celery Monitor)**: http://localhost:5555
- **MinIO Console**: http://localhost:9000

---

## Safety & Legal Compliance

### Built-in Protections:

1. **Automated Content Filtering**
   - Illegal material quarantined immediately
   - No display in UI without authorization
   - Hash-based deduplication

2. **Audit Logging**
   - Every access logged with timestamp
   - Researcher ID tracking
   - Immutable audit trail

3. **Encrypted Storage**
   - All findings encrypted at rest
   - Evidence stored with restricted access
   - Automatic retention policies

4. **Legal Reporting**
   - CSAM automatically reported to authorities
   - Configurable reporting webhooks
   - Evidence chain-of-custody maintained

### Research Ethics:
- Document your institutional IRB approval
- Maintain researcher access logs
- Never interact with marketplaces (passive monitoring only)
- Follow your university's research ethics guidelines

---

## Verification Tests

### Test 1: Verify Tor Connection
```powershell
python scripts\test_tor_connection.py
```
Expected: Current exit IP displayed (different from your real IP)

### Test 2: Test Crawl (Safe Target)
```powershell
python scripts\test_crawl.py --url "http://3g2upl4pq6kufc4m.onion" --keywords "privacy,search"
```

### Test 3: Verify Pattern Matching
```powershell
python scripts\test_pattern_matcher.py
```

---

## Monitoring Best Practices for Research

1. **Start Small**: Begin with 2-3 known marketplaces
2. **Gradual Scale**: Increase concurrency slowly
3. **Circuit Rotation**: Renew Tor circuits every 5-10 minutes
4. **Rate Limiting**: 3-7 second delays between requests
5. **Data Validation**: Manual review of high-confidence findings
6. **Regular Backups**: Database + evidence storage
7. **Incident Response Plan**: Protocol for discovering illegal content

---

## Troubleshooting

### Tor Connection Failed
```powershell
# Check Tor service
Get-Service -Name "Tor" | Select-Object Status

# Test SOCKS proxy
Test-NetConnection -ComputerName 127.0.0.1 -Port 9050

# Check control port authentication
python -c "from backend.tor.controller import get_tor_controller; tc = get_tor_controller(); print(tc.connect())"
```

### Crawler Timing Out
- Increase `PAGE_LOAD_TIMEOUT` in .env
- Check Tor circuit quality: `python scripts\check_tor_circuit.py`
- Reduce `CONCURRENT_CRAWLERS` if overloaded

### Database Connection Issues
```powershell
# Verify PostgreSQL running
Get-Service -Name "postgresql*" | Select-Object Status

# Test connection
python -c "from backend.database import SessionLocal; db = SessionLocal(); print('OK')"
```

---

## Next Steps for Your MTech Research

1. **Baseline Data Collection** (Week 1-2)
   - Crawl 5-10 marketplaces daily
   - Build keyword frequency dataset
   - Establish normal activity patterns

2. **Algorithm Development** (Week 3-6)
   - Train custom NLP model on collected data
   - Optimize pattern matching performance
   - Develop threat scoring algorithm

3. **Validation & Analysis** (Week 7-10)
   - Cross-validate findings with manual review
   - Measure precision/recall metrics
   - Compare with existing tools (if any)

4. **Thesis Documentation**
   - Methodology section: Describe this architecture
   - Results: Quantitative analysis of findings
   - Ethics: Document compliance measures

---

## Support & Documentation

- Full API docs: `/docs` endpoint (Swagger UI)
- Code documentation: See `HOW_IT_IS_WORKING.md`
- Architecture diagrams: `docs/architecture/`
- Database schema: `docs/schema.sql`

---

**Remember**: This is a powerful monitoring tool. Use responsibly, legally, and ethically. Your research should contribute to cybersecurity knowledge while protecting potential victims.

For questions specific to your MTech project, consult with your research advisor and your institution's IRB/ethics committee.
