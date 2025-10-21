"""
NLP Celery tasks
"""

from celery import Celery
from datetime import datetime

from backend.config import settings
from backend.nlp.classifier import get_classifier
from backend.models import Finding, ThreatClassification
from backend.database import SessionLocal
from backend.utils.logger import setup_logger

logger = setup_logger(__name__)

# Use the same Celery app
from backend.crawler.tasks import celery_app


@celery_app.task(name='nlp.classify_finding', queue='nlp_queue')
def classify_finding(finding_id: int):
    """
    Classify a finding using NLP
    
    Args:
        finding_id: Database ID of finding
    """
    db = SessionLocal()
    
    try:
        finding = db.query(Finding).filter(Finding.id == finding_id).first()
        
        if not finding:
            logger.error(f"Finding {finding_id} not found")
            return {'success': False, 'error': 'Finding not found'}
        
        logger.info(f"Classifying finding #{finding_id}")
        
        # Get classifier and classify
        classifier = get_classifier()
        result = classifier.classify(finding.content)
        
        # Save classification to database
        classification = ThreatClassification(
            finding_id=finding_id,
            threat_type=result['threat_type'],
            threat_level=result['threat_level'],
            sentiment=result['sentiment'],
            confidence_score=result['confidence_score'],
            key_phrases=result['key_phrases'],
            entities=result['entities'],
            classification_details=result,
            model_version=result['model_version']
        )
        
        db.add(classification)
        db.commit()
        
        logger.info(
            f"Finding #{finding_id} classified as {result['threat_type']} "
            f"(level: {result['threat_level']}, confidence: {result['confidence_score']:.2f})"
        )
        
        # Trigger alert if high severity
        if result['threat_level'] in ['critical', 'high']:
            from backend.notifications.tasks import create_alert
            create_alert.delay(finding_id)
        
        return {'success': True, 'classification': result}
        
    except Exception as e:
        logger.error(f"Classification error for finding {finding_id}: {e}", exc_info=True)
        return {'success': False, 'error': str(e)}
        
    finally:
        db.close()
