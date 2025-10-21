"""
Configuration management using Pydantic Settings
"""

from pydantic_settings import BaseSettings
from typing import List, Optional
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings"""
    
    # Application
    APP_NAME: str = "Dark Web Intelligence & Monitoring System"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    SECRET_KEY: str
    
    # API
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    API_WORKERS: int = 4
    API_RELOAD: bool = True
    
    # Database
    DATABASE_URL: str
    DATABASE_POOL_SIZE: int = 20
    DATABASE_MAX_OVERFLOW: int = 10
    DATABASE_ECHO: bool = False
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    REDIS_PASSWORD: Optional[str] = None
    REDIS_DB: int = 0
    
    # Celery
    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/2"
    CELERY_TASK_SERIALIZER: str = "json"
    CELERY_RESULT_SERIALIZER: str = "json"
    CELERY_ACCEPT_CONTENT: List[str] = ["json"]
    CELERY_TIMEZONE: str = "UTC"
    
    # Tor
    TOR_SOCKS_HOST: str = "127.0.0.1"
    TOR_SOCKS_PORT: int = 9050
    TOR_CONTROL_PORT: int = 9051
    TOR_CONTROL_PASSWORD: Optional[str] = None
    TOR_CIRCUIT_RENEWAL_INTERVAL: int = 600
    TOR_REQUEST_TIMEOUT: int = 60
    
    # Browser
    HEADLESS_BROWSER: bool = True
    BROWSER_TYPE: str = "firefox"
    BROWSER_TIMEOUT: int = 30
    SCREENSHOT_FORMAT: str = "png"
    SCREENSHOT_QUALITY: int = 90
    PAGE_LOAD_TIMEOUT: int = 30
    
    # Crawling
    CRAWL_DELAY_MIN: int = 2
    CRAWL_DELAY_MAX: int = 5
    CRAWL_MAX_RETRIES: int = 3
    CRAWL_RETRY_DELAY: int = 5
    CONCURRENT_CRAWLERS: int = 10
    USER_AGENT_ROTATION: bool = True
    
    # Storage
    STORAGE_TYPE: str = "minio"
    STORAGE_ENDPOINT: str = "localhost:9000"
    STORAGE_ACCESS_KEY: str = "minioadmin"
    STORAGE_SECRET_KEY: str = "minioadmin"
    STORAGE_BUCKET_SCREENSHOTS: str = "darkweb-screenshots"
    STORAGE_BUCKET_HTML: str = "darkweb-html"
    STORAGE_REGION: str = "us-east-1"
    STORAGE_SECURE: bool = False
    
    # AWS S3
    AWS_ACCESS_KEY_ID: Optional[str] = None
    AWS_SECRET_ACCESS_KEY: Optional[str] = None
    AWS_REGION: str = "us-east-1"
    AWS_S3_BUCKET_SCREENSHOTS: Optional[str] = None
    AWS_S3_BUCKET_HTML: Optional[str] = None
    
    # NLP
    NLP_MODEL_PATH: str = "models/cyberbert"
    NLP_MODEL_TYPE: str = "bert"
    NLP_MAX_LENGTH: int = 512
    NLP_BATCH_SIZE: int = 8
    NLP_USE_GPU: bool = False
    NLP_ONNX_RUNTIME: bool = True
    CLASSIFICATION_CONFIDENCE_THRESHOLD: float = 0.7
    
    # Alerts
    ALERT_EMAIL_ENABLED: bool = True
    ALERT_SMS_ENABLED: bool = False
    ALERT_WEBHOOK_ENABLED: bool = True
    ALERT_SLACK_ENABLED: bool = False
    
    # Email
    SENDGRID_API_KEY: Optional[str] = None
    EMAIL_FROM: str = "alerts@darkweb-intel.local"
    EMAIL_FROM_NAME: str = "Dark Web Intel System"
    
    # SMTP
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    SMTP_TLS: bool = True
    
    # Twilio
    TWILIO_ACCOUNT_SID: Optional[str] = None
    TWILIO_AUTH_TOKEN: Optional[str] = None
    TWILIO_FROM_NUMBER: Optional[str] = None
    
    # Webhook
    WEBHOOK_ENDPOINTS: str = ""
    WEBHOOK_TIMEOUT: int = 10
    WEBHOOK_RETRY_COUNT: int = 3
    
    # Slack
    SLACK_BOT_TOKEN: Optional[str] = None
    SLACK_CHANNEL: str = "#darkweb-alerts"
    
    # Auth
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    JWT_REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    PASSWORD_MIN_LENGTH: int = 12
    PASSWORD_REQUIRE_SPECIAL_CHARS: bool = True
    
    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:8000"]
    CORS_ALLOW_CREDENTIALS: bool = True
    
    # Rate Limiting
    RATE_LIMIT_ENABLED: bool = True
    RATE_LIMIT_PER_MINUTE: int = 60
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"
    LOG_FILE: str = "logs/darkweb_intel.log"
    LOG_MAX_BYTES: int = 10485760
    LOG_BACKUP_COUNT: int = 5
    
    # Monitoring
    PROMETHEUS_PORT: int = 9090
    METRICS_ENABLED: bool = True
    
    # Evidence
    EVIDENCE_RETENTION_DAYS: int = 365
    AUTO_CLEANUP_ENABLED: bool = True
    CLEANUP_SCHEDULE: str = "0 2 * * *"
    
    # CAPTCHA
    CAPTCHA_SOLVER: str = "none"
    CAPTCHA_API_KEY: Optional[str] = None
    CAPTCHA_TIMEOUT: int = 120
    
    # Watchlist
    WATCHLIST_MAX_PATTERNS: int = 1000
    WATCHLIST_REFRESH_INTERVAL: int = 300
    
    # Frontend
    FRONTEND_URL: str = "http://localhost:3000"
    WEBSOCKET_PORT: int = 8001
    
    # Audit
    AUDIT_LOG_ENABLED: bool = True
    AUDIT_LOG_PATH: str = "logs/audit.log"
    DATA_ENCRYPTION_KEY: str
    
    # Development
    RELOAD_ON_CHANGE: bool = True
    PROFILING_ENABLED: bool = False
    
    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()


settings = get_settings()
