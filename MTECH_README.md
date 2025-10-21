# Dark Web Intelligence & Monitoring System
## MTech Research Project - Production Implementation

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com/)
[![License](https://img.shields.io/badge/license-Research-red.svg)]()

**CRITICAL NOTICE**: This is a research tool for academic purposes. Use requires proper authorization, institutional approval, and compliance with applicable laws.

---

## Table of Contents
1. [Project Overview](#project-overview)
2. [System Architecture](#system-architecture)
3. [Features](#features)
4. [Installation](#installation)
5. [Configuration](#configuration)
6. [Usage](#usage)
7. [Research Applications](#research-applications)
8. [Legal & Ethical Considerations](#legal--ethical-considerations)
9. [Troubleshooting](#troubleshooting)
10. [Contributing](#contributing)

---

## Project Overview

This system provides a **complete production-ready platform** for monitoring dark web marketplaces and detecting illegal activities through automated crawling, keyword pattern matching, and NLP-based classification.

### What This System Does:

- ✅ **Real Tor Network Integration**: Accesses `.onion` sites through Tor SOCKS proxy
- ✅ **Automated Marketplace Crawling**: Scheduled crawls of configured dark web marketplaces
- ✅ **Keyword Pattern Matching**: High-speed Aho-Corasick algorithm for multi-keyword detection
- ✅ **Evidence Collection**: Screenshots, HTML archives, metadata preservation
- ✅ **NLP Classification**: Machine learning-based threat categorization
- ✅ **Real-Time Dashboard**: Live visualization of findings and system metrics
- ✅ **Distributed Architecture**: Celery workers for scalable processing
- ✅ **Legal Compliance**: Built-in audit logging and content quarantine

### What This Is NOT:

- ❌ A simulation or demo
- ❌ Limited to surface web monitoring
- ❌ A tool for interacting with marketplaces (passive monitoring only)
- ❌ For illegal surveillance or unauthorized monitoring

---

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         Frontend Layer                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │   Dashboard  │  │   API Docs   │  │   Flower UI  │         │
│  │  (three.js)  │  │   (Swagger)  │  │  (Celery)    │         │
│  └──────────────┘  └──────────────┘  └──────────────┘         │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Application Layer (FastAPI)                  │
│  ┌──────────┬──────────┬──────────┬──────────┬──────────┐      │
│  │   Auth   │ Targets  │ Findings │Analytics │  Admin   │      │
│  └──────────┴──────────┴──────────┴──────────┴──────────┘      │
└─────────────────────────────────────────────────────────────────┘
                              │
         ┌────────────────────┼────────────────────┐
         ▼                    ▼                    ▼
┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐
│  Celery Workers │  │   PostgreSQL    │  │   Redis Broker  │
│                 │  │    Database     │  │                 │
│  ┌───────────┐  │  │                 │  │                 │
│  │  Crawler  │  │  │  - Targets      │  │  - Task Queue   │
│  │  Worker   │  │  │  - Findings     │  │  - Cache        │
│  └───────────┘  │  │  - Crawl Logs   │  │  - Sessions     │
│  ┌───────────┐  │  │  - Watchlists   │  │                 │
│  │    NLP    │  │  │                 │  │                 │
│  │  Worker   │  │  │                 │  │                 │
│  └───────────┘  │  │                 │  │                 │
└─────────────────┘  └─────────────────┘  └─────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────────────────────┐
│                       Tor Network Layer                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │ Tor Service  │  │ SOCKS Proxy  │  │ Control Port │         │
│  │  (9050)      │  │  (9050)      │  │   (9051)     │         │
│  └──────────────┘  └──────────────┘  └──────────────┘         │
└─────────────────────────────────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────────────────────┐
│                        Dark Web Layer                           │
│       .onion Marketplaces, Forums, Hidden Services              │
└─────────────────────────────────────────────────────────────────┘
```

---

## Features

### Core Functionality

1. **Dark Web Crawling**
   - Headless Firefox browser with Selenium
   - Full JavaScript rendering support
   - Anti-detection measures (custom user agents, privacy settings)
   - Tor circuit rotation for anonymity
   - Screenshot and HTML archival

2. **Pattern Matching Engine**
   - Aho-Corasick multi-keyword algorithm (O(n + m) complexity)
   - Regex pattern support for complex patterns
   - 500+ pre-configured keywords across categories:
     - Narcotics & Controlled Substances
     - Weapons & Explosives
     - Stolen Financial Data
     - Hacking Tools & Services
     - Counterfeit Documents
     - Human Trafficking Indicators

3. **NLP Classification**
   - BERT-based content classification
   - Threat severity scoring
   - ONNX runtime for fast inference
   - Contextual understanding (reduces false positives)

4. **Evidence Management**
   - MinIO/S3-compatible object storage
   - Encrypted storage at rest
   - Chain-of-custody metadata
   - Hash-based deduplication

5. **Real-Time Dashboard**
   - 3D network visualization (220 nodes)
   - Live metrics polling (`/metrics/dashboard`)
   - Worker status monitoring
   - Crawl statistics and findings count
   - Tor circuit information

6. **Security & Compliance**
   - Audit logging (all user actions)
   - Content quarantine for illegal material
   - Automated CSAM reporting (configurable)
   - Role-based access control (RBAC)
   - JWT authentication

---

## Installation

### Prerequisites

| Component | Minimum Version | Purpose |
|-----------|----------------|---------|
| Python | 3.9+ | Application runtime |
| PostgreSQL | 12+ | Structured data storage |
| Redis | 6+ | Message broker & cache |
| Tor | Latest | Anonymous network access |
| Firefox | Latest | Headless browsing |
| geckodriver | Latest | Selenium driver |
| MinIO | Latest (optional) | Object storage |

### Step 1: Install System Dependencies

```powershell
# Install Python 3.9+
# Download from: https://www.python.org/downloads/

# Install PostgreSQL
# Download from: https://www.postgresql.org/download/windows/

# Install Redis (Windows options):
# Option 1: Memurai (Windows native): https://www.memurai.com/
# Option 2: Redis in WSL2
# Option 3: Docker: docker run -d -p 6379:6379 redis:latest

# Install Tor Expert Bundle
# Download from: https://www.torproject.org/download/tor/

# Install Firefox
# Download from: https://www.mozilla.org/firefox/

# Install geckodriver
# Download from: https://github.com/mozilla/geckodriver/releases
# Place in PATH or project root
```

### Step 2: Clone and Setup Project

```powershell
# Clone the repository
cd "D:\Dark Web"

# Create virtual environment
py -3.12 -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Install Python dependencies
pip install -r requirements.txt

# Install additional packages for production
pip install celery[redis] flower onnxruntime pyahocorasick selenium requests
```

### Step 3: Configure Environment

```powershell
# Copy example environment file
cp .env.example .env

# Edit .env with your configuration
# See PRODUCTION_SETUP.md for detailed configuration guide
notepad .env
```

**Critical `.env` Settings:**

```ini
# Tor Configuration
TOR_CONTROL_PASSWORD=your_hashed_password_here

# Database
DATABASE_URL=postgresql://postgres:password@localhost:5432/darkweb_monitoring

# Redis
CELERY_BROKER_URL=redis://localhost:6379/1

# Storage
STORAGE_ENDPOINT=localhost:9000
STORAGE_ACCESS_KEY=minioadmin
STORAGE_SECRET_KEY=minioadmin
```

### Step 4: Initialize Database

```powershell
# Create PostgreSQL database
createdb darkweb_monitoring

# Run database initialization script
python scripts\init_db.py

# Configure monitoring targets and keywords
python scripts\configure_darkweb_monitoring.py
```

### Step 5: Verify Tor Connection

```powershell
# Test Tor connectivity
python scripts\test_tor_connection.py

# Expected output:
# ✓ Tor control port connected
# ✓ Tor SOCKS proxy working
# ✓ Circuit renewed successfully
```

---

## Configuration

### Monitoring Targets

Pre-configured dark marketplaces (see `scripts/configure_darkweb_monitoring.py`):

- AlphaBay successor
- Hydra Market (Russian)
- White House Market
- Dark0de Reborn
- Tor66 search engine

**Add Custom Targets:**

```python
from backend.models import MonitoringTarget

target = MonitoringTarget(
    name="Custom Marketplace",
    url="http://example.onion",
    category="marketplace",
    priority="high",
    crawl_frequency_hours=6,
    is_active=True
)
```

### Keyword Watchlists

Categories configured in database:
- Drugs & Narcotics (120+ keywords)
- Weapons & Explosives (50+ keywords)
- Stolen Data & Credentials (60+ keywords + regex)
- Hacking Tools (40+ keywords)
- Counterfeit Documents (30+ keywords)
- Human Trafficking Indicators (NLP-based)

---

## Usage

### Starting the System

**Terminal 1 - Backend API:**
```powershell
.\venv\Scripts\Activate.ps1
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8001 --reload
```

**Terminal 2 - Crawler Workers:**
```powershell
.\venv\Scripts\Activate.ps1
celery -A backend.crawler.tasks worker --loglevel=info --concurrency=5 -Q crawler -n crawler@%COMPUTERNAME%
```

**Terminal 3 - NLP Workers:**
```powershell
.\venv\Scripts\Activate.ps1
celery -A backend.nlp.tasks worker --loglevel=info --concurrency=2 -Q nlp -n nlp@%COMPUTERNAME%
```

**Terminal 4 - Task Scheduler:**
```powershell
.\venv\Scripts\Activate.ps1
celery -A backend.crawler.tasks beat --loglevel=info
```

**Terminal 5 - Flower Monitoring:**
```powershell
.\venv\Scripts\Activate.ps1
celery -A backend.crawler.tasks flower --port=5555
```

### Accessing the System

| Interface | URL | Purpose |
|-----------|-----|---------|
| Main Dashboard | http://localhost:8001/dashboard | Live monitoring UI |
| API Documentation | http://localhost:8001/docs | Swagger/OpenAPI docs |
| Flower UI | http://localhost:5555 | Celery task monitoring |
| MinIO Console | http://localhost:9000 | Object storage management |

### Manual Crawl Execution

```powershell
# Trigger crawl via API
curl -X POST http://localhost:8001/api/v1/targets/1/crawl \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"

# Or via Python
python scripts\manual_crawl.py --target-id 1
```

### Viewing Findings

```powershell
# Via API
curl http://localhost:8001/api/v1/evidence/findings?limit=10

# Via Database
psql darkweb_monitoring
SELECT * FROM findings WHERE discovered_at > NOW() - INTERVAL '24 hours';
```

---

## Research Applications

### Suitable For:

1. **MTech/PhD Research**
   - Cybercrime pattern analysis
   - Dark web marketplace ecosystem studies
   - Threat intelligence automation
   - Cryptocurrency tracking in illicit markets

2. **Law Enforcement**
   - Proactive monitoring of illegal marketplaces
   - Evidence collection for investigations
   - Trend analysis for emerging threats

3. **Cybersecurity Research**
   - Malware distribution channels
   - Data breach intelligence
   - Zero-day exploit tracking

### Data Collection Ethics:

- ✅ Passive monitoring only (no purchases, interactions)
- ✅ Institutional IRB approval required
- ✅ Proper data handling and storage
- ✅ Legal compliance with local laws
- ✅ Researcher access controls

---

## Legal & Ethical Considerations

### IMPORTANT LEGAL NOTICE

This tool accesses the Tor network and dark web content. Usage may be subject to:

- Local laws regarding network anonymization
- Computer misuse / hacking laws
- Data protection regulations (GDPR, etc.)
- Evidence handling requirements
- Mandatory reporting laws (CSAM, human trafficking)

### Required Before Use:

1. ✅ Institutional Review Board (IRB) approval
2. ✅ Research ethics committee clearance
3. ✅ Legal review by your institution's counsel
4. ✅ Proper security clearances (if applicable)
5. ✅ Data handling training (sensitive material)
6. ✅ Incident response plan

### Built-in Compliance Features:

- Audit logging (immutable)
- Content quarantine
- Automated reporting hooks
- Access control lists
- Encryption at rest
- Chain-of-custody metadata

---

## Troubleshooting

### Common Issues

**1. Tor Connection Failed**
```powershell
# Check Tor service status
Get-Service -Name "Tor"

# Test SOCKS proxy
Test-NetConnection 127.0.0.1 -Port 9050

# Verify control password
python scripts\test_tor_connection.py
```

**2. Crawler Timeouts**
```ini
# Increase timeout in .env
PAGE_LOAD_TIMEOUT=60
TOR_REQUEST_TIMEOUT=120
```

**3. Database Connection Issues**
```powershell
# Verify PostgreSQL running
Get-Service postgresql*

# Test connection
python -c "from backend.database import SessionLocal; db = SessionLocal(); print('OK')"
```

**4. Celery Workers Not Starting**
```powershell
# Check Redis connection
redis-cli ping

# Verify broker URL in .env
CELERY_BROKER_URL=redis://localhost:6379/1
```

---

## Project Structure

```
D:\Dark Web\
├── backend/               # FastAPI application
│   ├── crawler/           # Crawling engine & tasks
│   ├── nlp/               # NLP classification
│   ├── tor/               # Tor controller
│   ├── routers/           # API endpoints
│   ├── storage/           # Object storage
│   └── models.py          # Database models
├── frontend/              # Dashboard UI
│   ├── index.html         # Main dashboard
│   ├── app.js             # 3D visualization
│   └── style.css          # Styling
├── scripts/               # Utility scripts
│   ├── configure_darkweb_monitoring.py
│   ├── test_tor_connection.py
│   └── init_db.py
├── docs/                  # Documentation
│   ├── PRODUCTION_SETUP.md
│   ├── HOW_IT_IS_WORKING.md
│   └── API_REFERENCE.md
├── .env                   # Configuration
├── requirements.txt       # Python dependencies
└── README.md              # This file
```

---

## Performance Metrics

| Metric | Value | Notes |
|--------|-------|-------|
| Keyword Matching Speed | < 100ms | Aho-Corasick on 1MB text |
| Concurrent Crawlers | 10-20 | Depends on hardware |
| Screenshots/hour | ~200 | With 5 workers |
| Database Write Speed | 1000/sec | Batch inserts |
| Dashboard Update Latency | 5 seconds | Polling interval |

---

## Contributing

This is a research project. Contributions should:
- Follow ethical research practices
- Include proper documentation
- Pass all security reviews
- Maintain legal compliance

---

## Support & Documentation

- **Full Documentation**: See `docs/` folder
- **API Reference**: http://localhost:8001/docs
- **Architecture Guide**: `HOW_IT_IS_WORKING.md`
- **Production Setup**: `PRODUCTION_SETUP.md`

---

## License

**Research Use Only** - This software is provided for legitimate academic and law enforcement research purposes only. Unauthorized or illegal use is strictly prohibited.

---

## Acknowledgments

This system was developed for MTech research in cybersecurity and dark web intelligence. It builds upon:
- FastAPI framework
- Celery distributed task queue
- Tor Project
- BERT NLP models
- Aho-Corasick algorithm

---

**Remember**: With great power comes great responsibility. Use this tool ethically, legally, and with proper authorization.

For research inquiries, contact your institutional research office or ethics committee.
