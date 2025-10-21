# Project Structure

```
Dark Web/
│
├── backend/                          # Backend Python application
│   ├── __init__.py
│   ├── main.py                       # FastAPI application entry point
│   ├── config.py                     # Configuration management
│   ├── database.py                   # Database connection & session
│   ├── models.py                     # SQLAlchemy ORM models
│   │
│   ├── routers/                      # API route handlers
│   │   ├── __init__.py
│   │   ├── auth.py                   # Authentication endpoints
│   │   ├── watchlists.py             # Watchlist management
│   │   ├── targets.py                # Monitoring targets
│   │   ├── alerts.py                 # Alert management
│   │   ├── evidence.py               # Evidence retrieval
│   │   ├── analytics.py              # Analytics & reporting
│   │   └── admin.py                  # Admin functions
│   │
│   ├── crawler/                      # Web crawling engine
│   │   ├── __init__.py
│   │   ├── engine.py                 # Main crawler with Selenium/Playwright
│   │   ├── pattern_matcher.py        # Aho-Corasick pattern matching
│   │   ├── tasks.py                  # Celery crawler tasks
│   │   └── watchlist_manager.py      # Watchlist compilation
│   │
│   ├── tor/                          # Tor network integration
│   │   ├── __init__.py
│   │   └── controller.py             # Stem-based Tor controller
│   │
│   ├── nlp/                          # NLP classification engine
│   │   ├── __init__.py
│   │   ├── classifier.py             # BERT/RoBERTa classifier
│   │   └── tasks.py                  # Celery NLP tasks
│   │
│   ├── notifications/                # Multi-channel notifications
│   │   ├── __init__.py
│   │   ├── service.py                # Notification service
│   │   └── tasks.py                  # Alert tasks
│   │
│   ├── storage/                      # Object storage
│   │   ├── __init__.py
│   │   └── object_store.py           # MinIO/S3 integration
│   │
│   ├── middleware/                   # Custom middleware
│   │   ├── __init__.py
│   │   ├── logging.py                # Request logging
│   │   └── rate_limit.py             # Rate limiting
│   │
│   ├── utils/                        # Utility modules
│   │   ├── __init__.py
│   │   ├── logger.py                 # Logging setup
│   │   └── redis_client.py           # Redis wrapper
│   │
│   └── Dockerfile                    # Backend container definition
│
├── frontend/                         # React dashboard (to be implemented)
│   ├── src/
│   ├── public/
│   ├── package.json
│   └── Dockerfile
│
├── scripts/                          # Utility scripts
│   ├── init_db.py                    # Database initialization
│   ├── download_models.py            # NLP model downloader
│   └── quickstart.py                 # Quick setup script
│
├── monitoring/                       # Monitoring configuration
│   ├── prometheus.yml                # Prometheus config
│   └── grafana/
│       ├── dashboards/
│       └── datasources/
│
├── nginx/                            # Nginx reverse proxy
│   └── nginx.conf
│
├── models/                           # NLP model storage
│   └── cyberbert/                    # Downloaded models
│
├── logs/                             # Application logs
│   ├── darkweb_intel.log
│   ├── audit.log
│   └── celery.log
│
├── data/                             # Data files
│   └── example.json
│
├── tests/                            # Test suite
│   ├── unit/
│   └── integration/
│
├── docker-compose.yml                # Docker Compose orchestration
├── requirements.txt                  # Python dependencies
├── .env.example                      # Environment variables template
├── .gitignore                        # Git ignore rules
├── README.md                         # Main documentation
├── USAGE_GUIDE.md                    # Detailed usage instructions
├── LEGAL_NOTICE.md                   # Legal and ethical guidelines
└── PROJECT_STRUCTURE.md              # This file
```

## Key Components

### Backend Services

1. **FastAPI Application** (`backend/main.py`)
   - REST API endpoints
   - WebSocket support for real-time updates
   - Authentication & authorization
   - Swagger/ReDoc documentation

2. **Crawler Engine** (`backend/crawler/`)
   - Tor-enabled headless browser (Selenium/Playwright)
   - Multi-target concurrent crawling
   - CAPTCHA detection
   - Screenshot & HTML capture
   - Anti-detection measures

3. **Pattern Matching** (`backend/crawler/pattern_matcher.py`)
   - Aho-Corasick multi-string search
   - Regex pattern support
   - Wildcard patterns
   - Efficient compilation

4. **Tor Controller** (`backend/tor/controller.py`)
   - Circuit renewal automation
   - IP rotation
   - Connection verification
   - Bandwidth monitoring

5. **NLP Classifier** (`backend/nlp/classifier.py`)
   - BERT/RoBERTa models
   - ONNX Runtime optimization
   - Threat type classification
   - Sentiment analysis
   - Entity extraction

6. **Notification Service** (`backend/notifications/`)
   - Email (SMTP/SendGrid)
   - SMS (Twilio)
   - Webhooks
   - Slack integration

7. **Storage** (`backend/storage/object_store.py`)
   - MinIO/S3 integration
   - Screenshot archival
   - HTML archival
   - Presigned URL generation

### Database Models

- **User**: User accounts and authentication
- **MonitoringTarget**: Dark web sites to monitor
- **Watchlist**: User-defined search patterns
- **WatchlistPattern**: Individual patterns
- **Finding**: Discovered matches
- **ThreatClassification**: NLP classification results
- **Alert**: Generated alerts
- **Notification**: Notification delivery log
- **CrawlLog**: Crawler execution history
- **AuditLog**: Security audit trail

### Task Queues

**Celery Queues:**
- `crawler_queue`: Web crawling tasks
- `nlp_queue`: NLP classification tasks
- `alert_queue`: Alert generation and notifications

**Scheduled Tasks:**
- Periodic target crawling (every 5 minutes)
- Health checks (every minute)
- Evidence cleanup (daily)

### Infrastructure

**Docker Compose Services:**
- PostgreSQL: Primary database
- Redis: Message broker & cache
- MinIO: Object storage
- Tor: Anonymity network
- Backend: FastAPI application
- Celery Workers: Distributed task processing
- Celery Beat: Task scheduler
- Flower: Celery monitoring
- Frontend: React dashboard
- Nginx: Reverse proxy
- Prometheus: Metrics collection
- Grafana: Visualization dashboards

## Data Flow

```
User Request → API Gateway (FastAPI)
                     ↓
              Authentication
                     ↓
              Route Handler
                     ↓
           ┌─────────┴─────────┐
           ↓                   ↓
    Database Query      Celery Task Queue
           ↓                   ↓
    Return Response    Worker Processing
                              ↓
                       ┌──────┴──────┐
                       ↓             ↓
                 Crawler          NLP
                       ↓             ↓
                  Finding      Classification
                       ↓             ↓
                   Storage       Alert
                                    ↓
                              Notification
```

## Security Layers

1. **Authentication**: JWT tokens
2. **Authorization**: Role-based access control (RBAC)
3. **Network**: Tor anonymity layer
4. **Data**: Encryption at rest (PostgreSQL TDE)
5. **Transport**: TLS/SSL in production
6. **Audit**: Comprehensive logging
7. **Rate Limiting**: Request throttling
8. **Input Validation**: Pydantic schemas

## Scalability

- **Horizontal Scaling**: Add more Celery workers
- **Load Balancing**: Nginx reverse proxy
- **Caching**: Redis for session & data caching
- **Queue Management**: Celery task distribution
- **Database**: PostgreSQL connection pooling
- **Storage**: Distributed object storage (S3/MinIO)

## Monitoring & Observability

- **Logs**: Structured JSON logging
- **Metrics**: Prometheus exposition
- **Dashboards**: Grafana visualizations
- **Task Monitoring**: Flower web UI
- **Health Checks**: Automated service checks
- **Audit Trail**: Compliance logging
