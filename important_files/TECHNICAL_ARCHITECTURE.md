# Dark Web Intelligence System - Technical Architecture

**Version:** 1.0.0  
**Date:** October 20, 2025  
**System:** Comprehensive Technical Documentation

---

## Table of Contents

1. [Executive Summary](#executive-summary)
2. [System Architecture Overview](#system-architecture-overview)
3. [Technology Stack](#technology-stack)
4. [Core Components](#core-components)
5. [Data Flow & Processing Pipeline](#data-flow--processing-pipeline)
6. [Security & Privacy](#security--privacy)
7. [Scalability & Performance](#scalability--performance)
8. [Implementation Details](#implementation-details)
9. [Database Schema](#database-schema)
10. [API Design](#api-design)
11. [Deployment Architecture](#deployment-architecture)

---

## Executive Summary

### Project Vision
The Dark Web Intelligence & Monitoring System is a sophisticated, enterprise-grade platform designed to monitor, analyze, and extract intelligence from dark web marketplaces, forums, and hidden services. The system provides automated crawling, real-time pattern matching, NLP-powered content analysis, and comprehensive monitoring capabilities.

### Key Objectives
1. **Automated Monitoring**: Continuous surveillance of dark web sites
2. **Intelligence Gathering**: Extract and catalog relevant information
3. **Threat Detection**: Identify suspicious patterns and keywords
4. **Data Preservation**: Archive evidence for analysis
5. **Real-time Alerting**: Notify stakeholders of critical findings

### Technical Highlights
- **Distributed Architecture**: Microservices-based design
- **Asynchronous Processing**: Celery-powered task queue
- **Tor Integration**: Anonymous crawling via Tor network
- **Advanced NLP**: Transformer-based text analysis
- **Real-time Monitoring**: WebSocket-enabled dashboards
- **Scalable Storage**: Object storage for artifacts
- **Docker-ready**: Containerized deployment

---

## System Architecture Overview

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         User Interface Layer                     │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │   React UI   │  │  Dashboard   │  │    Grafana   │         │
│  │  (Frontend)  │  │   (Flower)   │  │ (Monitoring) │         │
│  └──────────────┘  └──────────────┘  └──────────────┘         │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                          API Gateway Layer                       │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  FastAPI REST API (Port 8000)                            │  │
│  │  - Authentication/Authorization                          │  │
│  │  - Request Validation                                    │  │
│  │  - WebSocket Support                                     │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                       Business Logic Layer                       │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │   Crawler    │  │   NLP Engine │  │  Alert System│         │
│  │   Service    │  │   (AI/ML)    │  │   (Notify)   │         │
│  └──────────────┘  └──────────────┘  └──────────────┘         │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                        Task Queue Layer                          │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  Celery Distributed Task Queue                           │  │
│  │  - Crawler Worker (Queue: crawler)                       │  │
│  │  - NLP Worker (Queue: nlp_queue)                         │  │
│  │  - Beat Scheduler (Periodic Tasks)                       │  │
│  │  - Flower Monitor (UI: localhost:5555)                   │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Data Persistence Layer                      │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │  PostgreSQL  │  │    Redis     │  │    MinIO     │         │
│  │  (Primary DB)│  │ (Cache/Queue)│  │  (Objects)   │         │
│  └──────────────┘  └──────────────┘  └──────────────┘         │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                       Network/Proxy Layer                        │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  Tor Network (SOCKS5 Proxy: Port 9050)                   │  │
│  │  - Anonymous routing through Tor relays                  │  │
│  │  - Circuit management via Control Port (9051)            │  │
│  │  - IP rotation every 10 minutes                          │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

### Component Interaction Flow

1. **User Request** → FastAPI handles API calls
2. **Task Creation** → Celery enqueues crawl/analysis tasks
3. **Worker Processing** → Workers pick up tasks from queues
4. **Tor Routing** → Crawler routes through Tor for anonymity
5. **Data Extraction** → Scrape and parse .onion sites
6. **NLP Analysis** → Process text through AI models
7. **Pattern Matching** → Detect keywords/regex patterns
8. **Data Storage** → Save to PostgreSQL + MinIO
9. **Notifications** → Alert users of findings
10. **Monitoring** → Flower tracks task execution

---

## Technology Stack

### Backend Framework
#### FastAPI (v0.109.0)
**Why:** Modern, high-performance Python web framework
- **Async/Await Support**: Native async for concurrent operations
- **Auto-documentation**: OpenAPI (Swagger) out-of-the-box
- **Type Safety**: Pydantic validation
- **WebSocket Support**: Real-time bidirectional communication
- **Dependency Injection**: Clean architecture patterns

**How It Works:**
- Receives HTTP requests on port 8000
- Validates inputs via Pydantic models
- Routes to appropriate handlers
- Returns JSON responses
- Maintains WebSocket connections for live updates

### Task Queue & Async Processing
#### Celery (v5.3.6)
**Why:** Distributed task queue for background jobs
- **Scalability**: Add workers dynamically
- **Reliability**: Task retry, error handling
- **Scheduling**: Cron-like periodic tasks
- **Monitoring**: Flower web interface
- **Multi-queue**: Separate queues for different task types

**How It Works:**
```
┌──────────────┐
│   Producer   │ (FastAPI creates task)
│  (Backend)   │
└──────┬───────┘
       │
       │ task.delay(args)
       ▼
┌──────────────┐
│    Broker    │ (Redis stores task)
│   (Redis)    │
└──────┬───────┘
       │
       │ Workers poll for tasks
       ▼
┌──────────────┐
│   Worker 1   │ (Processes crawler tasks)
│  (Crawler)   │
└──────────────┘
┌──────────────┐
│   Worker 2   │ (Processes NLP tasks)
│    (NLP)     │
└──────────────┘
       │
       │ Stores result
       ▼
┌──────────────┐
│   Backend    │ (Redis stores result)
│   (Redis)    │
└──────────────┘
```

**Queues Configuration:**
- `crawler`: Web scraping tasks (concurrency: 5)
- `nlp_queue`: Text analysis tasks (concurrency: 3)
- `default`: General tasks

### Message Broker & Caching
#### Redis (v7.0)
**Why:** In-memory data structure store
- **Speed**: Sub-millisecond latency
- **Versatility**: Cache, message broker, session store
- **Pub/Sub**: Real-time messaging
- **Persistence**: RDB/AOF snapshots

**How It Works:**
- **Database 0**: General caching (API responses, session data)
- **Database 1**: Celery message broker (task queue)
- **Database 2**: Celery result backend (task results)

**Data Structures Used:**
- Lists: Task queues
- Strings: Task results, cached values
- Sets: Active worker IDs
- Sorted Sets: Scheduled tasks

### Primary Database
#### PostgreSQL (v15+)
**Why:** Advanced relational database
- **ACID Compliance**: Data integrity
- **JSON Support**: Flexible schemas
- **Full-text Search**: Built-in text indexing
- **Performance**: Query optimization, indexing
- **Scalability**: Partitioning, replication

**How It Works:**
- Stores structured data (targets, findings, logs)
- Uses SQLAlchemy ORM for Python interaction
- Employs indexes for fast queries
- Supports transactions for data consistency

**Key Tables:**
- `monitoring_targets`: Sites to monitor
- `findings`: Detected matches
- `crawl_logs`: Crawl execution history
- `users`: User accounts
- `watchlists`: Pattern definitions
- `alerts`: Notification records

### Object Storage
#### MinIO (Latest)
**Why:** S3-compatible object storage
- **Scalability**: Store unlimited objects
- **S3 API**: Compatible with AWS SDK
- **Lightweight**: Runs in Docker
- **Cost-effective**: Self-hosted

**How It Works:**
- Stores binary data (screenshots, HTML archives)
- Accessed via boto3 (AWS SDK for Python)
- Buckets: `screenshots`, `html-archives`, `evidence`
- Returns URLs for accessing stored objects

**Storage Structure:**
```
minio://darkweb-storage/
├── screenshots/
│   ├── target_5_20251020_120530.png
│   └── target_6_20251020_121045.png
├── html-archives/
│   ├── target_5_20251020_120530.html
│   └── target_6_20251020_121045.html
└── evidence/
    └── case_123_archive.zip
```

### Tor Network Integration
#### Stem (v1.8.2) + PySocks (v1.7.1)
**Why:** Anonymous dark web access
- **Anonymity**: Route through Tor network
- **Circuit Control**: Manage Tor circuits
- **IP Rotation**: Change exit nodes
- **SOCKS Proxy**: SOCKS5 protocol support

**How It Works:**
1. **Control Connection**: Python connects to Tor Control Port (9051)
2. **Circuit Management**: Request new circuits via Stem
3. **SOCKS Proxy**: Route traffic through SOCKS5 (port 9050)
4. **Exit Node Verification**: Confirm Tor connectivity
5. **IP Rotation**: Renew circuit every 10 minutes

**Tor Circuit Flow:**
```
Your PC → Tor Client → Guard Node → Middle Node → Exit Node → .onion Site
         (Encrypted)   (Encrypted)   (Encrypted)
```

### Web Scraping & Automation
#### Selenium (v4.17.2) + Playwright (v1.41.2)
**Why:** Browser automation for JavaScript-heavy sites

**Selenium:**
- **Browser Control**: Automate Firefox/Chrome
- **JavaScript Execution**: Render dynamic content
- **Screenshot Capture**: Full-page screenshots
- **Form Interaction**: Fill forms, click buttons

**Playwright:**
- **Modern API**: Simpler, more powerful
- **Headless**: Faster, no GUI
- **Network Interception**: Modify requests
- **Multi-browser**: Chromium, Firefox, WebKit

**How It Works:**
```python
# Initialize browser with Tor SOCKS proxy
options = webdriver.FirefoxOptions()
options.set_preference("network.proxy.type", 1)
options.set_preference("network.proxy.socks", "127.0.0.1")
options.set_preference("network.proxy.socks_port", 9050)
driver = webdriver.Firefox(options=options)

# Navigate to .onion site
driver.get("http://example.onion")

# Wait for content to load
WebDriverWait(driver, 30).until(
    EC.presence_of_element_located((By.TAG_NAME, "body"))
)

# Extract HTML
html = driver.page_source

# Take screenshot
driver.save_screenshot("screenshot.png")
```

### HTML Parsing
#### BeautifulSoup4 (v4.12.3) + lxml (v5.1.0)
**Why:** Extract data from HTML/XML

**BeautifulSoup:**
- **Easy API**: Intuitive navigation
- **Robust**: Handles malformed HTML
- **Multiple Parsers**: lxml, html.parser, html5lib

**lxml:**
- **Speed**: C-based, extremely fast
- **XPath Support**: Powerful selectors
- **XML Support**: Parse XML documents

**How It Works:**
```python
from bs4 import BeautifulSoup

soup = BeautifulSoup(html, 'lxml')

# Extract text
text = soup.get_text(separator=' ', strip=True)

# Find specific elements
products = soup.find_all('div', class_='product-listing')

# Extract links
links = [a['href'] for a in soup.find_all('a', href=True)]
```

### Natural Language Processing
#### Transformers (v4.37.2) + PyTorch (v2.2.0)
**Why:** Advanced AI-powered text analysis

**Transformers (Hugging Face):**
- **Pre-trained Models**: CyberBERT, BERT, RoBERTa
- **Transfer Learning**: Domain-specific fine-tuning
- **Multiple Tasks**: Classification, NER, sentiment analysis

**PyTorch:**
- **Deep Learning**: Neural network framework
- **GPU Acceleration**: CUDA support
- **Dynamic Graphs**: Flexible model building

**How It Works:**
```python
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch

# Load CyberBERT model (cyber threat domain-specific)
tokenizer = AutoTokenizer.from_pretrained("./models/cyberbert")
model = AutoModelForSequenceClassification.from_pretrained("./models/cyberbert")

# Tokenize input text
inputs = tokenizer(text, return_tensors="pt", truncation=True, max_length=512)

# Run inference
with torch.no_grad():
    outputs = model(**inputs)

# Get predictions
predictions = torch.nn.functional.softmax(outputs.logits, dim=-1)

# Extract classifications
threat_score = predictions[0][1].item()  # Probability of threat
```

**NLP Pipeline:**
1. **Text Extraction**: Get raw text from HTML
2. **Tokenization**: Break into tokens
3. **Encoding**: Convert to numerical embeddings
4. **Model Inference**: Pass through neural network
5. **Classification**: Categorize (threat/benign, topic, sentiment)
6. **Entity Extraction**: Identify names, locations, emails, etc.

### Pattern Matching
#### PyAhoCorasick (v2.1.0) + Regex (v2023.12.25)
**Why:** Fast pattern detection

**Aho-Corasick Algorithm:**
- **Multi-pattern**: Search thousands of patterns simultaneously
- **Linear Time**: O(n + m) complexity
- **Efficient**: Finite state machine

**How It Works:**
```python
import ahocorasick

# Build automaton
automaton = ahocorasick.Automaton()
patterns = ['stolen credit card', 'hacked database', 'ransomware']

for pattern in patterns:
    automaton.add_word(pattern, pattern)

automaton.make_automaton()

# Search text
for end_index, pattern in automaton.iter(text.lower()):
    start_index = end_index - len(pattern) + 1
    print(f"Found '{pattern}' at position {start_index}-{end_index}")
```

**Regex Patterns:**
- Email addresses: `[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}`
- Bitcoin addresses: `[13][a-km-zA-HJ-NP-Z1-9]{25,34}`
- Onion URLs: `http[s]?://[a-z2-7]{16,56}\.onion`

### ORM & Database Management
#### SQLAlchemy (v2.0.25) + Alembic (v1.13.1)
**Why:** Database abstraction and migrations

**SQLAlchemy:**
- **ORM**: Object-Relational Mapping
- **Type Safety**: Pydantic integration
- **Async Support**: AsyncIO-compatible
- **Query Builder**: Composable SQL

**Alembic:**
- **Migrations**: Version-controlled schema changes
- **Rollback**: Undo migrations
- **Auto-generation**: Detect model changes

**How It Works:**
```python
from sqlalchemy import Column, Integer, String, DateTime
from backend.database import Base

# Define model
class MonitoringTarget(Base):
    __tablename__ = "monitoring_targets"
    
    id = Column(Integer, primary_key=True)
    name = Column(String(200), nullable=False)
    url = Column(String(500), unique=True, nullable=False)
    crawl_frequency = Column(Integer, default=3600)
    last_crawled_at = Column(DateTime(timezone=True))

# Query data
from backend.database import SessionLocal
db = SessionLocal()
targets = db.query(MonitoringTarget).filter(
    MonitoringTarget.is_active == True
).all()
```

---

## Core Components

### 1. Crawler Engine

**Location:** `backend/crawler/engine.py`

**Responsibilities:**
- Browser automation (Selenium/Playwright)
- Tor circuit management
- Page rendering and interaction
- Content extraction
- Screenshot capture
- Error handling and retries

**Key Classes:**
- `TorBrowser`: Manages Selenium browser with Tor proxy
- `DarkWebCrawler`: Main crawler orchestration
- `PageHandler`: Handles page-specific logic

**Crawl Process:**
```
1. Initialize Browser
   ├─ Configure Tor proxy (SOCKS5: 127.0.0.1:9050)
   ├─ Set user agent (random rotation)
   ├─ Configure timeouts (30-60 seconds)
   └─ Start browser in headless mode

2. Verify Tor Connection
   ├─ Navigate to check.torproject.org
   ├─ Confirm Tor is active
   └─ Log exit IP address

3. Navigate to Target
   ├─ Request new Tor circuit
   ├─ Load .onion URL
   ├─ Wait for page load (30s timeout)
   └─ Handle timeouts/errors

4. Extract Content
   ├─ Get page HTML (driver.page_source)
   ├─ Parse with BeautifulSoup
   ├─ Extract text content
   └─ Extract links and metadata

5. Pattern Matching
   ├─ Load watchlist patterns
   ├─ Run Aho-Corasick multi-pattern search
   ├─ Run regex patterns
   └─ Record matches with context

6. Capture Evidence
   ├─ Take full-page screenshot (if matches found)
   ├─ Save HTML archive
   └─ Upload to MinIO

7. Store Results
   ├─ Save findings to PostgreSQL
   ├─ Update crawl log
   ├─ Calculate statistics
   └─ Trigger alerts (if configured)

8. Cleanup
   ├─ Close browser
   ├─ Renew Tor circuit
   └─ Log completion
```

### 2. NLP Engine

**Location:** `backend/nlp/analyzer.py`

**Responsibilities:**
- Text preprocessing
- Language detection
- Named entity recognition (NER)
- Sentiment analysis
- Topic classification
- Threat scoring

**Models Used:**
- **CyberBERT**: Cybersecurity domain-specific BERT
- **DistilBERT**: Lighter, faster classification
- **spaCy**: NER and linguistic features

**Analysis Pipeline:**
```
1. Text Preprocessing
   ├─ Remove HTML tags
   ├─ Normalize whitespace
   ├─ Detect language
   └─ Tokenize sentences

2. Feature Extraction
   ├─ Tokenize with BERT tokenizer
   ├─ Generate embeddings
   ├─ Apply attention mechanisms
   └─ Pool representations

3. Classification Tasks
   ├─ Threat level (critical/high/medium/low)
   ├─ Category (malware/drugs/fraud/etc.)
   ├─ Sentiment (positive/negative/neutral)
   └─ Urgency score

4. Entity Recognition
   ├─ Extract persons, organizations
   ├─ Identify locations
   ├─ Detect emails, URLs, IPs
   ├─ Find cryptocurrency addresses
   └─ Extract phone numbers

5. Contextual Analysis
   ├─ Identify key phrases
   ├─ Extract relationships
   ├─ Detect anomalies
   └─ Generate summary

6. Store Results
   ├─ Save entities to database
   ├─ Update finding classifications
   └─ Enrich metadata
```

### 3. Task Scheduler

**Location:** `backend/crawler/tasks.py`

**Responsibilities:**
- Schedule periodic crawls
- Manage task queues
- Handle task retries
- Monitor task health

**Celery Beat Configuration:**
```python
from celery.schedules import crontab

celery_app.conf.beat_schedule = {
    'schedule-crawls-every-5-minutes': {
        'task': 'crawler.schedule_crawls',
        'schedule': crontab(minute='*/5'),  # Every 5 minutes
    },
    'health-check-every-minute': {
        'task': 'crawler.health_check',
        'schedule': crontab(minute='*/1'),  # Every minute
    },
    'cleanup-old-data-daily': {
        'task': 'crawler.cleanup_old_data',
        'schedule': crontab(hour=2, minute=0),  # Daily at 2 AM
    },
}
```

**Scheduling Logic:**
```python
@celery_app.task(name='crawler.schedule_crawls')
def schedule_crawls():
    """Check which targets need crawling and queue them"""
    db = SessionLocal()
    now = datetime.now(timezone.utc)
    
    targets = db.query(MonitoringTarget).filter(
        MonitoringTarget.is_active == True
    ).all()
    
    for target in targets:
        # Check if crawl is due
        if target.last_crawled_at:
            time_since_last = (now - target.last_crawled_at).total_seconds()
            if time_since_last < target.crawl_frequency:
                continue  # Not yet due
        
        # Schedule crawl with random delay (avoid bursts)
        delay = random.randint(0, 60)
        crawl_target.apply_async(args=[target.id], countdown=delay)
```

### 4. Alert System

**Location:** `backend/notifications/`

**Responsibilities:**
- Monitor findings for alerts
- Multi-channel notifications (email, SMS, Slack, webhook)
- Alert deduplication
- Priority-based routing

**Notification Channels:**
- **Email**: SendGrid API
- **SMS**: Twilio API
- **Slack**: Webhook integration
- **Webhook**: Custom HTTP endpoints

**Alert Flow:**
```
1. Finding Created
   └─ Trigger: New match detected

2. Evaluate Alert Rules
   ├─ Check finding against watchlist
   ├─ Determine alert priority
   └─ Check if alert already sent (dedupe)

3. Prepare Alert
   ├─ Format message
   ├─ Attach screenshot
   ├─ Include context and metadata
   └─ Generate dashboard link

4. Dispatch Notification
   ├─ Select channels based on priority
   ├─ Send to configured recipients
   └─ Log notification status

5. Track Delivery
   ├─ Record in alerts table
   ├─ Monitor delivery status
   └─ Retry if failed
```

---

## Data Flow & Processing Pipeline

### End-to-End Flow

```
┌─────────────────────────────────────────────────────────────────┐
│ 1. SCHEDULER (Celery Beat)                                      │
│    - Runs every 5 minutes                                       │
│    - Checks which targets are due for crawling                  │
│    - Queues crawl tasks                                         │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│ 2. TASK QUEUE (Redis)                                           │
│    - Stores pending tasks                                       │
│    - Maintains task priorities                                  │
│    - Provides task to workers                                   │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│ 3. CRAWLER WORKER                                               │
│    Step 1: Initialize                                           │
│    ├─ Get target details from database                         │
│    ├─ Start Tor browser                                        │
│    └─ Verify Tor connection                                    │
│                                                                 │
│    Step 2: Navigate & Extract                                  │
│    ├─ Load .onion URL                                          │
│    ├─ Wait for page render                                     │
│    ├─ Extract HTML content                                     │
│    └─ Parse with BeautifulSoup                                 │
│                                                                 │
│    Step 3: Pattern Matching                                    │
│    ├─ Load watchlist patterns                                  │
│    ├─ Run Aho-Corasick search                                  │
│    ├─ Run regex patterns                                       │
│    └─ Record matches with context                              │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│ 4. CONDITIONAL BRANCHING                                        │
│    IF matches found:                                            │
│    ├─ Capture full-page screenshot                             │
│    ├─ Save HTML archive                                        │
│    ├─ Upload to MinIO                                          │
│    └─ Queue NLP analysis task                                  │
│                                                                 │
│    ELSE:                                                        │
│    └─ Log "no matches" and complete                            │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│ 5. STORAGE (PostgreSQL + MinIO)                                │
│    PostgreSQL:                                                  │
│    ├─ Insert finding records                                   │
│    ├─ Update crawl log                                         │
│    └─ Link to target                                           │
│                                                                 │
│    MinIO:                                                       │
│    ├─ Store screenshot PNG                                     │
│    └─ Store HTML archive                                       │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│ 6. NLP WORKER (if matches found)                               │
│    ├─ Load text content                                        │
│    ├─ Preprocess text                                          │
│    ├─ Run through CyberBERT model                              │
│    ├─ Extract entities (NER)                                   │
│    ├─ Classify threat level                                    │
│    ├─ Calculate confidence scores                              │
│    └─ Update findings with enriched data                       │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│ 7. ALERT EVALUATION                                             │
│    ├─ Check alert rules                                        │
│    ├─ Determine if notification needed                         │
│    ├─ Select channels (email/SMS/Slack)                        │
│    └─ Send notifications                                       │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│ 8. DASHBOARD UPDATE (WebSocket)                                │
│    ├─ Push real-time updates to connected clients              │
│    ├─ Update statistics                                        │
│    └─ Refresh visualizations                                   │
└─────────────────────────────────────────────────────────────────┘
```

---

## Security & Privacy

### Anonymity Measures

#### Tor Integration
- **Circuit Rotation**: New circuit every 10 minutes
- **Exit Node Verification**: Confirm Tor connectivity
- **SOCKS5 Proxy**: All traffic routed through Tor
- **No DNS Leaks**: DNS queries through Tor

#### User Agent Rotation
```python
USER_AGENTS = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:91.0) Gecko/20100101 Firefox/91.0',
    'Mozilla/5.0 (X11; Linux x86_64; rv:91.0) Gecko/20100101 Firefox/91.0',
    # ... rotating list
]
```

#### Request Timing
- **Random Delays**: 2-10 seconds between requests
- **Throttling**: Respect crawl-delay directives
- **Rate Limiting**: Max requests per target per hour

### Data Security

#### Encryption
- **At Rest**: Database encryption (PostgreSQL SSL)
- **In Transit**: TLS/SSL for all connections
- **Credentials**: Encrypted with Fernet (cryptography library)
- **API Keys**: Environment variables, never hardcoded

#### Authentication
- **JWT Tokens**: Stateless authentication
- **Password Hashing**: bcrypt with salt
- **Role-Based Access**: Admin/Analyst/Viewer roles
- **API Key Management**: Per-user API keys

#### Secure Storage
- **MinIO**: TLS encryption, access policies
- **PostgreSQL**: Row-level security (RLS)
- **Redis**: Password-protected, no external access

### Compliance

#### Data Retention
- Configurable retention periods
- Automatic cleanup of old data
- Audit logs for all operations

#### Legal Considerations
- Research/law enforcement use only
- No illegal content storage
- Evidence chain of custody
- GDPR-compliant data handling

---

## Scalability & Performance

### Horizontal Scaling

#### Add More Workers
```bash
# Scale crawler workers
docker-compose up --scale celery_crawler=10 -d

# Scale NLP workers
docker-compose up --scale celery_nlp=5 -d
```

#### Load Balancing
- Nginx reverse proxy
- Round-robin task distribution
- Worker auto-discovery

### Performance Optimizations

#### Caching
- Redis caching for repeated queries
- Page content caching (24-hour TTL)
- API response caching

#### Database Indexing
```sql
-- Index on frequently queried columns
CREATE INDEX idx_findings_target ON findings(target_id);
CREATE INDEX idx_findings_discovered ON findings(discovered_at);
CREATE INDEX idx_crawl_logs_target_status ON crawl_logs(target_id, status);
```

#### Async I/O
- AsyncIO for concurrent operations
- Non-blocking database queries
- Parallel HTTP requests

### Monitoring

#### Metrics Tracked
- Task completion rate
- Average task duration
- Worker CPU/memory usage
- Database query performance
- Tor circuit health
- Storage usage

#### Alerts
- Worker failures
- Database connection issues
- High error rates
- Disk space warnings

---

## Implementation Details

### Configuration Management

**File:** `backend/config.py`

Uses Pydantic Settings for type-safe configuration:
```python
class Settings(BaseSettings):
    # Loads from .env file or environment variables
    DATABASE_URL: str
    REDIS_URL: str
    TOR_SOCKS_PORT: int = 9050
    CELERY_BROKER_URL: str
    
    class Config:
        env_file = ".env"
```

### Tor Circuit Management

**File:** `backend/tor/controller.py`

```python
import stem
from stem.control import Controller

class TorController:
    def __init__(self):
        self.controller = Controller.from_port(port=9051)
        self.controller.authenticate(password="your_password")
    
    def renew_circuit(self):
        """Request new Tor circuit"""
        self.controller.signal(stem.Signal.NEWNYM)
        time.sleep(10)  # Wait for new circuit
    
    def get_exit_ip(self):
        """Get current Tor exit IP"""
        response = requests.get(
            "https://check.torproject.org/api/ip",
            proxies={'http': 'socks5h://127.0.0.1:9050'}
        )
        return response.json()['IP']
```

### Pattern Matching Engine

**File:** `backend/crawler/pattern_matcher.py`

```python
import ahocorasick
import re

def match_patterns(text: str, watchlist: List[Pattern]) -> List[Match]:
    """Multi-pattern matching with context extraction"""
    matches = []
    
    # Build Aho-Corasick automaton
    automaton = ahocorasick.Automaton()
    for pattern in watchlist:
        if pattern.type == 'keyword':
            automaton.add_word(pattern.value.lower(), pattern)
    automaton.make_automaton()
    
    # Search for keyword matches
    for end_index, pattern in automaton.iter(text.lower()):
        start_index = end_index - len(pattern.value) + 1
        context = extract_context(text, start_index, end_index)
        matches.append(Match(
            pattern=pattern,
            start=start_index,
            end=end_index,
            context=context
        ))
    
    # Search for regex matches
    for pattern in watchlist:
        if pattern.type == 'regex':
            for match in re.finditer(pattern.value, text, re.IGNORECASE):
                context = extract_context(text, match.start(), match.end())
                matches.append(Match(
                    pattern=pattern,
                    start=match.start(),
                    end=match.end(),
                    context=context
                ))
    
    return matches
```

### Object Storage Handler

**File:** `backend/storage/object_store.py`

```python
import boto3
from botocore.client import Config

class ObjectStorage:
    def __init__(self):
        self.client = boto3.client(
            's3',
            endpoint_url='http://localhost:9000',
            aws_access_key_id='minioadmin',
            aws_secret_access_key='minioadmin',
            config=Config(signature_version='s3v4')
        )
    
    def save_screenshot(self, screenshot_data: bytes, target_id: int) -> str:
        """Save screenshot to MinIO and return URL"""
        filename = f"target_{target_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        
        self.client.put_object(
            Bucket='screenshots',
            Key=filename,
            Body=screenshot_data,
            ContentType='image/png'
        )
        
        return f"minio://screenshots/{filename}"
```

---

## Database Schema

### Key Tables

#### `monitoring_targets`
Stores sites to monitor.

```sql
CREATE TABLE monitoring_targets (
    id SERIAL PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    url VARCHAR(500) UNIQUE NOT NULL,
    target_type VARCHAR(50) NOT NULL,  -- marketplace, forum, etc.
    description TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    crawl_frequency INTEGER DEFAULT 3600,  -- seconds
    last_crawled_at TIMESTAMPTZ,
    last_successful_crawl TIMESTAMPTZ,
    crawl_error_count INTEGER DEFAULT 0,
    requires_login BOOLEAN DEFAULT FALSE,
    login_credentials JSONB,
    metadata JSONB,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_targets_active ON monitoring_targets(is_active);
CREATE INDEX idx_targets_last_crawled ON monitoring_targets(last_crawled_at);
```

#### `findings`
Stores detected matches.

```sql
CREATE TABLE findings (
    id SERIAL PRIMARY KEY,
    target_id INTEGER REFERENCES monitoring_targets(id),
    watchlist_id INTEGER REFERENCES watchlists(id),
    matched_patterns JSONB NOT NULL,
    page_url TEXT,
    page_title VARCHAR(500),
    discovered_at TIMESTAMPTZ DEFAULT NOW(),
    threat_level VARCHAR(50),
    confidence_score FLOAT,
    context TEXT,
    metadata JSONB,
    screenshot_url TEXT,
    html_archive_url TEXT,
    nlp_analysis JSONB,
    status VARCHAR(50) DEFAULT 'new'
);

CREATE INDEX idx_findings_target ON findings(target_id);
CREATE INDEX idx_findings_discovered ON findings(discovered_at DESC);
CREATE INDEX idx_findings_threat ON findings(threat_level);
CREATE INDEX idx_findings_status ON findings(status);
```

#### `crawl_logs`
Logs every crawl execution.

```sql
CREATE TABLE crawl_logs (
    id SERIAL PRIMARY KEY,
    target_id INTEGER REFERENCES monitoring_targets(id),
    status VARCHAR(50) NOT NULL,  -- success, failed, partial
    pages_crawled INTEGER DEFAULT 0,
    findings_count INTEGER DEFAULT 0,
    error_message TEXT,
    tor_circuit_id VARCHAR(100),
    started_at TIMESTAMPTZ NOT NULL,
    completed_at TIMESTAMPTZ,
    duration_seconds INTEGER
);

CREATE INDEX idx_crawl_target_status ON crawl_logs(target_id, status);
CREATE INDEX idx_crawl_started ON crawl_logs(started_at DESC);
```

---

## API Design

### REST Endpoints

#### Authentication
```
POST   /api/v1/auth/login
POST   /api/v1/auth/register
POST   /api/v1/auth/refresh
DELETE /api/v1/auth/logout
```

#### Targets
```
GET    /api/v1/targets              # List all targets
POST   /api/v1/targets              # Create target
GET    /api/v1/targets/{id}         # Get target details
PUT    /api/v1/targets/{id}         # Update target
DELETE /api/v1/targets/{id}         # Delete target
POST   /api/v1/targets/{id}/crawl   # Trigger manual crawl
```

#### Findings
```
GET    /api/v1/findings             # List findings (paginated)
GET    /api/v1/findings/{id}        # Get finding details
PUT    /api/v1/findings/{id}        # Update finding status
DELETE /api/v1/findings/{id}        # Delete finding
GET    /api/v1/findings/search      # Search findings
```

#### Monitoring
```
GET    /api/v1/stats                # System statistics
GET    /api/v1/health               # Health check
GET    /api/v1/workers              # Worker status
```

### WebSocket Endpoints

```
WS /ws/live-updates              # Real-time dashboard updates
WS /ws/task-status/{task_id}    # Track specific task progress
```

---

## Deployment Architecture

### Docker Compose Deployment

All services orchestrated via `docker-compose.yml`:

1. **PostgreSQL**: Port 5432
2. **Redis**: Port 6379
3. **MinIO**: Ports 9000 (API), 9001 (Console)
4. **Tor**: Ports 9050 (SOCKS), 9051 (Control)
5. **FastAPI**: Port 8000
6. **Celery Workers**: No exposed ports
7. **Celery Beat**: No exposed ports
8. **Flower**: Port 5555
9. **Frontend**: Port 3000 (if enabled)

### Environment Variables

Key variables in `.env`:
```env
DATABASE_URL=postgresql://user:pass@postgres:5432/darkweb_intel
REDIS_URL=redis://redis:6379/0
CELERY_BROKER_URL=redis://redis:6379/1
CELERY_RESULT_BACKEND=redis://redis:6379/2
TOR_SOCKS_HOST=tor
TOR_SOCKS_PORT=9050
MINIO_ENDPOINT=minio:9000
SECRET_KEY=<random-secret-key>
```

### Production Considerations

1. **HTTPS**: Use Nginx with Let's Encrypt
2. **Database Backups**: Automated pg_dump
3. **Log Rotation**: Logrotate configuration
4. **Resource Limits**: Docker resource constraints
5. **Monitoring**: Prometheus + Grafana
6. **Secrets Management**: HashiCorp Vault or AWS Secrets Manager

---

## Conclusion

This Dark Web Intelligence System represents a sophisticated, enterprise-grade solution for monitoring and analyzing dark web content. The architecture leverages modern technologies and best practices to provide:

- **Scalability**: Distributed workers, horizontal scaling
- **Reliability**: Task retries, error handling, monitoring
- **Security**: Tor anonymity, encryption, access control
- **Performance**: Async processing, caching, optimized queries
- **Maintainability**: Clean architecture, comprehensive logging
- **Extensibility**: Modular design, plugin-ready

The system is production-ready and can be deployed in various environments, from standalone Windows installations to cloud-based Kubernetes clusters.

---

**End of Technical Documentation**

*Last Updated: October 20, 2025*  
*Version: 1.0.0*  
*For operational procedures, see: OPERATIONS_MANUAL.md*
