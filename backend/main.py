"""
Main FastAPI application entry point for Dark Web Intelligence & Monitoring System
"""

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import logging
import sys

from backend.config import settings
from backend.database import engine, Base, get_db
from backend.routers import (
    auth,
    watchlists,
    targets,
    alerts,
    evidence,
    analytics,
    admin,
    marketplaces
)
from backend.middleware.rate_limit import RateLimitMiddleware
from backend.middleware.logging import LoggingMiddleware
from backend.utils.logger import setup_logger
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

# Setup logging
logger = setup_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events"""
    # Startup
    logger.info("Starting Dark Web Intelligence & Monitoring System")
    logger.info(f"Environment: {settings.ENVIRONMENT}")
    
    # Create database tables
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created successfully")
    except Exception as e:
        logger.error(f"Failed to create database tables: {e}")
        sys.exit(1)
    
    # Initialize storage buckets
    try:
        from backend.storage.object_store import storage
        await storage.initialize()
        logger.info("Object storage initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize object storage: {e}")
    
    yield
    
    # Shutdown
    logger.info("Shutting down Dark Web Intelligence & Monitoring System")


# Initialize FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    description="Research-grade Dark Web Intelligence & Monitoring Platform",
    version=settings.APP_VERSION,
    lifespan=lifespan,
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None,
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=settings.CORS_ALLOW_CREDENTIALS,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add security middleware
if not settings.DEBUG:
    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=["localhost", "127.0.0.1"]
    )

# Add custom middleware
app.add_middleware(LoggingMiddleware)
if settings.RATE_LIMIT_ENABLED:
    app.add_middleware(RateLimitMiddleware)


# Include routers
app.include_router(auth.router, prefix="/api/v1/auth", tags=["Authentication"])
app.include_router(watchlists.router, prefix="/api/v1/watchlists", tags=["Watchlists"])
app.include_router(targets.router, prefix="/api/v1/targets", tags=["Monitoring Targets"])
app.include_router(alerts.router, prefix="/api/v1/alerts", tags=["Alerts"])
app.include_router(evidence.router, prefix="/api/v1/evidence", tags=["Evidence"])
app.include_router(analytics.router, prefix="/api/v1/analytics", tags=["Analytics"])
app.include_router(admin.router, prefix="/api/v1/admin", tags=["Admin"])
app.include_router(marketplaces.router, tags=["Marketplace Management"])  # NEW: Mirror management

# Mount animated dashboard static files
app.mount("/dashboard/static", StaticFiles(directory="./frontend"), name="dashboard_static")


@app.get("/dashboard", include_in_schema=False)
async def dashboard():
    """Serve the animated dashboard"""
    return FileResponse("./frontend/index.html")


@app.get("/", tags=["Health"])
async def root():
    """Root endpoint"""
    return {
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "operational",
        "environment": settings.ENVIRONMENT
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint"""
    try:
        # Check database connection
        from backend.database import SessionLocal
        db = SessionLocal()
        # Use sqlalchemy.text() for raw SQL to avoid SQLAlchemy textual SQL warning/error
        from sqlalchemy import text
        db.execute(text("SELECT 1"))
        db.close()
        db_status = "healthy"
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        db_status = "unhealthy"
    
    try:
        # Check Redis connection
        from backend.utils.redis_client import redis_client
        redis_client.ping()
        redis_status = "healthy"
    except Exception as e:
        logger.error(f"Redis health check failed: {e}")
        redis_status = "unhealthy"
    
    overall_status = "healthy" if db_status == "healthy" and redis_status == "healthy" else "degraded"
    
    return {
        "status": overall_status,
        "components": {
            "database": db_status,
            "redis": redis_status
        }
    }


@app.get("/metrics", tags=["Monitoring"])
async def metrics():
    """Prometheus metrics endpoint"""
    from prometheus_client import generate_latest, CONTENT_TYPE_LATEST
    from fastapi.responses import Response
    
    return Response(
        content=generate_latest(),
        media_type=CONTENT_TYPE_LATEST
    )


@app.get("/metrics/dashboard", tags=["Monitoring"])
async def dashboard_metrics():
    """Real-time metrics for dashboard visualization"""
    from backend.database import SessionLocal
    from backend.models import Finding, CrawlLog, MonitoringTarget
    from backend.utils.redis_client import redis_client
    from datetime import datetime, timedelta
    from sqlalchemy import func, desc
    
    db = SessionLocal()
    
    try:
        # Get active targets
        active_targets = db.query(MonitoringTarget).filter(
            MonitoringTarget.is_active == True
        ).count()
        
        # Get recent findings (last 24 hours)
        yesterday = datetime.utcnow() - timedelta(hours=24)
        recent_findings = db.query(Finding).filter(
            Finding.discovered_at >= yesterday
        ).count()
        
        # Get crawl statistics
        recent_crawls = db.query(CrawlLog).filter(
            CrawlLog.started_at >= yesterday
        ).all()
        
        successful_crawls = sum(1 for c in recent_crawls if c.status == 'success')
        failed_crawls = sum(1 for c in recent_crawls if c.status == 'failed')
        running_crawls = sum(1 for c in recent_crawls if c.status == 'running')
        
        # Get most recent crawl
        last_crawl = db.query(CrawlLog).order_by(
            desc(CrawlLog.started_at)
        ).first()
        
        last_crawl_time = last_crawl.started_at.isoformat() if last_crawl else None
        
        # Try to get Celery worker stats from Redis
        try:
            # Get Celery inspect
            from celery import Celery
            celery_app = Celery(broker=settings.CELERY_BROKER_URL)
            inspect = celery_app.control.inspect()
            
            active_workers = inspect.active() or {}
            worker_count = len(active_workers)
            
            # Count queued tasks
            reserved_tasks = inspect.reserved() or {}
            queued_count = sum(len(tasks) for tasks in reserved_tasks.values())
        except:
            worker_count = 0
            queued_count = 0
        
        # Get Tor circuit info if available
        try:
            from backend.tor.controller import get_tor_controller
            tor_controller = get_tor_controller()
            if tor_controller.is_connected():
                circuit_info = tor_controller.get_circuit_info()
                tor_status = circuit_info.get('status', 'unknown')
                tor_circuit_id = circuit_info.get('id')
            else:
                tor_status = 'disconnected'
                tor_circuit_id = None
        except:
            tor_status = 'unknown'
            tor_circuit_id = None
        
        return {
            "status": "ok",
            "timestamp": datetime.utcnow().isoformat(),
            "monitoring": {
                "active_targets": active_targets,
                "findings_24h": recent_findings,
                "last_crawl": last_crawl_time
            },
            "crawling": {
                "total_crawls_24h": len(recent_crawls),
                "successful": successful_crawls,
                "failed": failed_crawls,
                "running": running_crawls
            },
            "workers": {
                "active_workers": worker_count,
                "queued_tasks": queued_count
            },
            "tor": {
                "status": tor_status,
                "circuit_id": tor_circuit_id
            }
        }
        
    except Exception as e:
        logger.error(f"Dashboard metrics error: {e}", exc_info=True)
        return {
            "status": "error",
            "error": str(e)
        }
    finally:
        db.close()


@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Custom HTTP exception handler"""
    logger.warning(f"HTTP {exc.status_code}: {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail}
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """General exception handler"""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Internal server error"}
    )


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "backend.main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.API_RELOAD,
        workers=settings.API_WORKERS if not settings.API_RELOAD else 1,
        log_level=settings.LOG_LEVEL.lower()
    )
