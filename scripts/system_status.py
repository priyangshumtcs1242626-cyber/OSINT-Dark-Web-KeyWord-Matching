"""
System Status Dashboard - Check if monitoring is running
Shows real-time status of all components
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import requests
import subprocess
from datetime import datetime, timedelta
from backend.database import SessionLocal
from backend.models import CrawlLog, Finding, MonitoringTarget
from sqlalchemy import desc


def check_backend_api():
    """Check if FastAPI backend is running"""
    try:
        response = requests.get('http://localhost:8001/health', timeout=5)
        if response.status_code == 200:
            data = response.json()
            return True, data
        return False, None
    except:
        return False, None


def check_celery_workers():
    """Check if Celery workers are running"""
    try:
        from celery import Celery
        from backend.config import settings
        
        celery_app = Celery(broker=settings.CELERY_BROKER_URL)
        inspect = celery_app.control.inspect()
        
        active = inspect.active() or {}
        stats = inspect.stats() or {}
        
        return True, {
            'worker_count': len(stats),
            'active_tasks': sum(len(tasks) for tasks in active.values()),
            'workers': list(stats.keys())
        }
    except:
        return False, None


def check_database_activity(db):
    """Check recent database activity"""
    
    # Count total findings
    total_findings = db.query(Finding).count()
    
    # Recent findings (last 24 hours)
    yesterday = datetime.utcnow() - timedelta(hours=24)
    recent_findings = db.query(Finding).filter(
        Finding.discovered_at >= yesterday
    ).count()
    
    # Recent crawls
    recent_crawls = db.query(CrawlLog).filter(
        CrawlLog.started_at >= yesterday
    ).all()
    
    successful = sum(1 for c in recent_crawls if c.status == 'success')
    failed = sum(1 for c in recent_crawls if c.status == 'failed')
    running = sum(1 for c in recent_crawls if c.status == 'running')
    
    # Last crawl
    last_crawl = db.query(CrawlLog).order_by(desc(CrawlLog.started_at)).first()
    
    # Active targets
    active_targets = db.query(MonitoringTarget).filter(
        MonitoringTarget.is_active == True
    ).count()
    
    return {
        'total_findings': total_findings,
        'findings_24h': recent_findings,
        'active_targets': active_targets,
        'crawls_24h': len(recent_crawls),
        'successful_crawls': successful,
        'failed_crawls': failed,
        'running_crawls': running,
        'last_crawl': last_crawl.started_at.isoformat() if last_crawl else None
    }


def check_tor_status():
    """Check if Tor is running"""
    try:
        from backend.tor.controller import get_tor_controller
        tor = get_tor_controller()
        if tor.connect():
            circuit = tor.get_circuit_info()
            current_ip = tor.get_current_ip()
            return True, {
                'circuit_status': circuit.get('status'),
                'exit_ip': current_ip
            }
        return False, None
    except:
        return False, None


def display_status():
    """Display comprehensive system status"""
    
    print("\n" + "=" * 80)
    print("DARK WEB MONITORING SYSTEM - STATUS DASHBOARD")
    print("=" * 80)
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)
    
    # 1. Backend API
    print("\n1️⃣  BACKEND API (FastAPI)")
    print("-" * 80)
    api_running, api_data = check_backend_api()
    if api_running:
        print("   Status: ✅ RUNNING")
        print(f"   Health: {api_data.get('status', 'unknown')}")
        print(f"   Database: {api_data.get('components', {}).get('database', 'unknown')}")
        print(f"   Redis: {api_data.get('components', {}).get('redis', 'unknown')}")
        print("   URL: http://localhost:8001")
    else:
        print("   Status: ❌ NOT RUNNING")
        print("   ⚠️  Start with: python -m uvicorn backend.main:app --port 8001")
    
    # 2. Celery Workers
    print("\n2️⃣  CELERY WORKERS")
    print("-" * 80)
    workers_running, worker_data = check_celery_workers()
    if workers_running:
        print("   Status: ✅ RUNNING")
        print(f"   Active Workers: {worker_data['worker_count']}")
        print(f"   Active Tasks: {worker_data['active_tasks']}")
        if worker_data['workers']:
            for worker in worker_data['workers']:
                print(f"     • {worker}")
    else:
        print("   Status: ❌ NOT RUNNING")
        print("   ⚠️  Start crawler worker:")
        print("      celery -A backend.crawler.tasks worker -Q crawler")
        print("   ⚠️  Start NLP worker:")
        print("      celery -A backend.nlp.tasks worker -Q nlp")
    
    # 3. Tor Network
    print("\n3️⃣  TOR NETWORK")
    print("-" * 80)
    tor_running, tor_data = check_tor_status()
    if tor_running:
        print("   Status: ✅ CONNECTED")
        print(f"   Circuit: {tor_data['circuit_status']}")
        print(f"   Exit IP: {tor_data['exit_ip']}")
    else:
        print("   Status: ❌ NOT CONNECTED")
        print("   ⚠️  Check Tor service and configuration")
        print("   ⚠️  Test with: python scripts/test_tor_connection.py")
    
    # 4. Database Activity
    print("\n4️⃣  DATABASE ACTIVITY")
    print("-" * 80)
    db = SessionLocal()
    try:
        db_stats = check_database_activity(db)
        print(f"   Total Findings: {db_stats['total_findings']}")
        print(f"   Findings (24h): {db_stats['findings_24h']}")
        print(f"   Active Targets: {db_stats['active_targets']}")
        print(f"   Crawls (24h): {db_stats['crawls_24h']}")
        print(f"     ✓ Successful: {db_stats['successful_crawls']}")
        print(f"     ✗ Failed: {db_stats['failed_crawls']}")
        print(f"     ⏳ Running: {db_stats['running_crawls']}")
        if db_stats['last_crawl']:
            print(f"   Last Crawl: {db_stats['last_crawl']}")
        else:
            print("   Last Crawl: Never")
    finally:
        db.close()
    
    # 5. Dashboard Access
    print("\n5️⃣  DASHBOARDS & UIs")
    print("-" * 80)
    print("   Main Dashboard:  http://localhost:8001/dashboard")
    print("   API Docs:        http://localhost:8001/docs")
    print("   Metrics:         http://localhost:8001/metrics/dashboard")
    print("   Flower:          http://localhost:5555")
    print("   MinIO Console:   http://localhost:9000")
    
    # Summary
    print("\n" + "=" * 80)
    print("SYSTEM HEALTH SUMMARY")
    print("=" * 80)
    
    all_good = api_running and workers_running and tor_running
    
    if all_good:
        print("✅ All systems operational - Monitoring is ACTIVE")
        print("\n🎯 Your system is continuously monitoring dark web targets!")
        print("   View live results: http://localhost:8001/dashboard")
    else:
        print("⚠️  Some components need attention:")
        if not api_running:
            print("   • Start Backend API")
        if not workers_running:
            print("   • Start Celery Workers")
        if not tor_running:
            print("   • Fix Tor Connection")
        print("\n📖 See PRODUCTION_SETUP.md for startup commands")
    
    print("=" * 80 + "\n")


if __name__ == "__main__":
    display_status()
