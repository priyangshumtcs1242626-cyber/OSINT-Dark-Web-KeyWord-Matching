"""
Alerting Celery tasks
"""

from datetime import datetime

from backend.crawler.tasks import celery_app
from backend.models import Finding, Alert, Watchlist, ThreatClassification
from backend.database import SessionLocal
from backend.notifications.service import notification_service
from backend.utils.logger import setup_logger

logger = setup_logger(__name__)


@celery_app.task(name='notifications.create_alert', queue='alert_queue')
def create_alert(finding_id: int):
    """
    Create alert for a finding
    
    Args:
        finding_id: Database ID of finding
    """
    db = SessionLocal()
    
    try:
        finding = db.query(Finding).filter(Finding.id == finding_id).first()
        
        if not finding:
            logger.error(f"Finding {finding_id} not found")
            return {'success': False}
        
        # Get classification
        classification = db.query(ThreatClassification).filter(
            ThreatClassification.finding_id == finding_id
        ).first()
        
        if not classification:
            logger.warning(f"No classification for finding {finding_id}")
            severity = 'medium'
            title = f"Match found in {finding.url}"
        else:
            severity = classification.threat_level
            title = f"{classification.threat_type.replace('_', ' ').title()} detected"
        
        # Create alert
        alert = Alert(
            finding_id=finding_id,
            watchlist_id=1,  # TODO: Get from matched watchlist
            severity=severity,
            title=title,
            description=finding.content[:500],
            status='new'
        )
        
        db.add(alert)
        db.commit()
        db.refresh(alert)
        
        logger.info(f"Alert created: #{alert.id}")
        
        # Send notifications asynchronously
        send_alert_notifications.delay(alert.id)
        
        return {'success': True, 'alert_id': alert.id}
        
    except Exception as e:
        logger.error(f"Failed to create alert: {e}", exc_info=True)
        return {'success': False, 'error': str(e)}
        
    finally:
        db.close()


@celery_app.task(name='notifications.send_alert_notifications', queue='alert_queue')
def send_alert_notifications(alert_id: int):
    """
    Send notifications for an alert
    
    Args:
        alert_id: Database ID of alert
    """
    db = SessionLocal()
    
    try:
        alert = db.query(Alert).filter(Alert.id == alert_id).first()
        
        if not alert:
            logger.error(f"Alert {alert_id} not found")
            return
        
        # Determine recipients (simplified - should query from watchlist/user settings)
        recipients = ['analyst@example.com']  # TODO: Get from configuration
        
        # Determine channels based on severity
        channels = ['email']
        
        if alert.severity in ['critical', 'high']:
            if notification_service.webhook_enabled:
                channels.append('webhook')
            if notification_service.slack_enabled:
                channels.append('slack')
        
        # Send notifications
        import asyncio
        asyncio.run(notification_service.send_alert(alert, recipients, channels))
        
        # Update alert
        alert.notified_at = datetime.utcnow()
        db.commit()
        
        logger.info(f"Notifications sent for alert #{alert_id}")
        
    except Exception as e:
        logger.error(f"Failed to send notifications: {e}", exc_info=True)
        
    finally:
        db.close()
