# Dark Web Intelligence & Monitoring System

## Overview
A research-grade, scalable dark web intelligence platform for continuous monitoring of marketplaces, forums, and data dump sites. Features advanced NLP classification, automated threat detection, and real-time analyst workflows.

## Key Features

### 🔍 Multi-Source Monitoring
- Concurrent crawling of multiple .onion marketplaces and forums
- Distributed architecture supporting hundreds of sources
- Automated Tor circuit renewal for anonymity

### 🎯 Advanced Pattern Matching
- User-configurable watchlists (keywords, wildcards, regex)
- Efficient Aho-Corasick multi-pattern matching
- Per-user and team-based watchlist management

### 🤖 AI-Powered Classification
- NLP-based threat categorization using BERT/RoBERTa
- Sentiment analysis and urgency scoring
- Multi-label classification (credential leaks, exploits, ransomware, etc.)

### 📸 Evidence Capture
- Full-page screenshots with headless browsers
- Raw HTML archival for forensic analysis
- Comprehensive metadata extraction (author, timestamp, crypto addresses)

### 🚨 Real-Time Alerting
- Multi-channel notifications (Email, SMS, Webhook)
- SIEM integration (Splunk, ServiceNow)
- Analyst triage queue with validation workflows

### 📊 Interactive Dashboard
- Live WebSocket-based alert streaming
- Advanced filtering and evidence viewers
- Analytics: threat heatmaps, timelines, word clouds

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Frontend Dashboard                       │
│            (React + WebSocket + Analytics)                   │
└────────────────────────┬────────────────────────────────────┘
                         │
┌────────────────────────┴────────────────────────────────────┐
│                      API Gateway                             │
│              (FastAPI + Authentication)                      │
└────────────────────────┬────────────────────────────────────┘
                         │
         ┌───────────────┼───────────────┐
         │               │               │
┌────────┴────────┐ ┌───┴────────┐ ┌───┴──────────┐
│  Crawler Pool   │ │ NLP Engine │ │Alert Service │
│(Celery Workers) │ │  (ONNX)    │ │(Multi-channel)│
└────────┬────────┘ └───┬────────┘ └───┬──────────┘
         │              │               │
         └──────────────┼───────────────┘
                        │
         ┌──────────────┴──────────────┐
         │                             │
    ┌────┴─────┐              ┌────────┴────────┐
    │PostgreSQL│              │  Object Storage │
    │  (TDE)   │              │ (S3/MinIO)      │
    └──────────┘              └─────────────────┘
```

## Technology Stack

### Backend
- **Python 3.12+**: Core language
- **FastAPI**: REST API framework
- **Celery**: Distributed task queue
- **Redis**: Message broker and caching
- **Stem**: Tor control library
- **Selenium/Playwright**: Headless browser automation
- **BeautifulSoup4**: HTML parsing
- **Transformers**: HuggingFace NLP models
- **ONNX Runtime**: Efficient model inference

### Storage
- **PostgreSQL**: Encrypted metadata storage (TDE)
- **MinIO/S3**: Object storage for screenshots/HTML
- **Redis**: Task queue and session cache

### Frontend
- **React.js**: UI framework
- **Socket.io**: Real-time WebSocket communication
- **Chart.js/D3.js**: Analytics visualization
- **Material-UI**: Component library

### Infrastructure
- **Docker/Kubernetes**: Container orchestration
- **Nginx**: Reverse proxy and load balancing
- **Tor**: Anonymity network
- **Prometheus/Grafana**: Monitoring

## Installation

### Prerequisites
```bash
- Python 3.12+
- Docker & Docker Compose
- PostgreSQL 15+
- Redis 7+
- Tor Browser/Service
- Node.js 18+ (for frontend)
```

### Quick Start

1. **Clone the repository**
```bash
git clone <repository-url>
cd "Dark Web"
```

2. **Configure environment variables**
```bash
cp .env.example .env
# Edit .env with your configuration
```

3. **Start services with Docker Compose**
```bash
docker-compose up -d
```

4. **Initialize the database**
```bash
python scripts/init_db.py
```

5. **Start the application**
```bash
# Backend
python -m uvicorn backend.main:app --reload

# Celery workers
celery -A backend.crawler.tasks worker --loglevel=info

# Frontend
cd frontend
npm install
npm start
```

## Configuration

### Tor Setup
Edit `config/tor.conf`:
```
ControlPort 9051
CookieAuthentication 1
SocksPort 9050
```

### Database Configuration
Configure PostgreSQL with encryption in `.env`:
```
DATABASE_URL=postgresql://user:pass@localhost:5432/darkweb_intel
POSTGRES_ENCRYPTION=AES256
```

### NLP Models
Download pretrained models:
```bash
python scripts/download_models.py
```

## Usage

### Adding Monitoring Targets
```python
from backend.models import MonitoringTarget

target = MonitoringTarget(
    url="http://darkmarketonion/",
    target_type="marketplace",
    crawl_frequency=300  # seconds
)
```

### Creating Watchlists
```python
from backend.watchlist import Watchlist

watchlist = Watchlist(
    user_id=1,
    patterns=[
        {"type": "keyword", "value": "vpn credentials"},
        {"type": "regex", "value": r"\b[\w\.-]+@[\w\.-]+\.edu\b"},
        {"type": "wildcard", "value": "internaldocs*"}
    ]
)
```

### Configuring Alerts
```python
from backend.alerts import AlertRule

rule = AlertRule(
    watchlist_id=1,
    channels=["email", "webhook"],
    severity_threshold="medium",
    recipients=["analyst@org.com"]
)
```

## API Documentation

Once running, access interactive API docs at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Security & Compliance

- ✅ Role-based access control (RBAC)
- ✅ Encryption at rest (TDE) and in transit (TLS)
- ✅ Comprehensive audit logging
- ✅ Data retention policies
- ✅ GDPR/compliance ready

## Testing

```bash
# Run unit tests
pytest tests/unit

# Run integration tests
pytest tests/integration

# Run load tests
locust -f tests/load/locustfile.py
```

## Monitoring & Observability

- Crawler metrics: `http://localhost:9090` (Prometheus)
- System dashboards: `http://localhost:3001` (Grafana)
- Logs: Centralized via ELK stack

## Contributing

This is a research project. Contributions are welcome via pull requests.

## Legal & Ethical Notice

⚠️ **WARNING**: This tool is designed for authorized cybersecurity research, threat intelligence, and defensive operations only.

- Only use on systems you own or have explicit permission to monitor
- Comply with all applicable laws and regulations
- Respect terms of service and ethical boundaries
- DO NOT use for illegal activities, harassment, or unauthorized access

## License

[Specify your license - MIT, Apache 2.0, or Proprietary]

## Support

For questions or issues, contact: [your-contact]

## Roadmap

- [ ] Machine learning model fine-tuning on cybercrime corpus
- [ ] Automated entity extraction (threat actors, tools, TTPs)
- [ ] Graph database integration for relationship mapping
- [ ] Dark web search engine integration
- [ ] Mobile app for analyst alerts
- [ ] Blockchain transaction tracing
- [ ] Advanced CAPTCHA solving (2Captcha/Anti-Captcha integration)

---

**Built for MTech Research & Advanced Cyber Defense**
