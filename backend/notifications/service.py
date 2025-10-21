"""
Multi-channel notification service
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import List, Dict, Any
import requests
import asyncio

from backend.config import settings
from backend.utils.logger import setup_logger
from backend.models import Alert, Notification
from backend.database import SessionLocal

logger = setup_logger(__name__)


class NotificationService:
    """
    Multi-channel notification delivery
    """
    
    def __init__(self):
        self.email_enabled = settings.ALERT_EMAIL_ENABLED
        self.sms_enabled = settings.ALERT_SMS_ENABLED
        self.webhook_enabled = settings.ALERT_WEBHOOK_ENABLED
        self.slack_enabled = settings.ALERT_SLACK_ENABLED
    
    async def send_alert(self, alert: Alert, recipients: List[str], channels: List[str]):
        """
        Send alert via multiple channels
        
        Args:
            alert: Alert object
            recipients: List of recipient addresses
            channels: List of channels to use
        """
        tasks = []
        
        for channel in channels:
            if channel == 'email' and self.email_enabled:
                for recipient in recipients:
                    tasks.append(self.send_email(alert, recipient))
            
            elif channel == 'sms' and self.sms_enabled:
                for recipient in recipients:
                    tasks.append(self.send_sms(alert, recipient))
            
            elif channel == 'webhook' and self.webhook_enabled:
                tasks.append(self.send_webhook(alert))
            
            elif channel == 'slack' and self.slack_enabled:
                tasks.append(self.send_slack(alert))
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        return results
    
    async def send_email(self, alert: Alert, recipient: str) -> bool:
        """
        Send email notification
        
        Args:
            alert: Alert object
            recipient: Email address
            
        Returns:
            True if successful
        """
        try:
            # Create message
            msg = MIMEMultipart('alternative')
            msg['Subject'] = f"[{alert.severity.upper()}] {alert.title}"
            msg['From'] = f"{settings.EMAIL_FROM_NAME} <{settings.EMAIL_FROM}>"
            msg['To'] = recipient
            
            # Email body
            text = self._create_email_text(alert)
            html = self._create_email_html(alert)
            
            msg.attach(MIMEText(text, 'plain'))
            msg.attach(MIMEText(html, 'html'))
            
            # Send via SMTP
            if settings.SENDGRID_API_KEY:
                # Use SendGrid API
                await self._send_via_sendgrid(msg, recipient)
            else:
                # Use SMTP
                await self._send_via_smtp(msg)
            
            # Log notification
            self._log_notification(alert.id, 'email', recipient, 'sent')
            
            logger.info(f"Email sent to {recipient} for alert #{alert.id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email: {e}")
            self._log_notification(alert.id, 'email', recipient, 'failed', str(e))
            return False
    
    async def _send_via_smtp(self, msg: MIMEMultipart):
        """Send email via SMTP"""
        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
            if settings.SMTP_TLS:
                server.starttls()
            
            if settings.SMTP_USER and settings.SMTP_PASSWORD:
                server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            
            server.send_message(msg)
    
    async def _send_via_sendgrid(self, msg: MIMEMultipart, recipient: str):
        """Send email via SendGrid API"""
        # TODO: Implement SendGrid API integration
        pass
    
    async def send_sms(self, alert: Alert, phone_number: str) -> bool:
        """
        Send SMS notification via Twilio
        
        Args:
            alert: Alert object
            phone_number: Phone number
            
        Returns:
            True if successful
        """
        try:
            if not settings.TWILIO_ACCOUNT_SID or not settings.TWILIO_AUTH_TOKEN:
                logger.warning("Twilio credentials not configured")
                return False
            
            from twilio.rest import Client
            
            client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
            
            message_body = (
                f"🚨 ALERT [{alert.severity.upper()}]\n"
                f"{alert.title}\n"
                f"Finding ID: {alert.finding_id}\n"
                f"View: {settings.FRONTEND_URL}/alerts/{alert.id}"
            )
            
            message = client.messages.create(
                body=message_body,
                from_=settings.TWILIO_FROM_NUMBER,
                to=phone_number
            )
            
            self._log_notification(alert.id, 'sms', phone_number, 'sent')
            
            logger.info(f"SMS sent to {phone_number}: {message.sid}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send SMS: {e}")
            self._log_notification(alert.id, 'sms', phone_number, 'failed', str(e))
            return False
    
    async def send_webhook(self, alert: Alert) -> bool:
        """
        Send webhook notification
        
        Args:
            alert: Alert object
            
        Returns:
            True if successful
        """
        try:
            endpoints = settings.WEBHOOK_ENDPOINTS.split(',')
            
            payload = {
                'alert_id': alert.id,
                'severity': alert.severity,
                'title': alert.title,
                'description': alert.description,
                'finding_id': alert.finding_id,
                'watchlist_id': alert.watchlist_id,
                'status': alert.status,
                'created_at': alert.created_at.isoformat(),
                'url': f"{settings.FRONTEND_URL}/alerts/{alert.id}"
            }
            
            for endpoint in endpoints:
                endpoint = endpoint.strip()
                if not endpoint:
                    continue
                
                response = requests.post(
                    endpoint,
                    json=payload,
                    timeout=settings.WEBHOOK_TIMEOUT
                )
                
                if response.status_code == 200:
                    self._log_notification(alert.id, 'webhook', endpoint, 'sent')
                    logger.info(f"Webhook sent to {endpoint}")
                else:
                    self._log_notification(
                        alert.id, 'webhook', endpoint, 'failed',
                        f"HTTP {response.status_code}"
                    )
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to send webhook: {e}")
            return False
    
    async def send_slack(self, alert: Alert) -> bool:
        """
        Send Slack notification
        
        Args:
            alert: Alert object
            
        Returns:
            True if successful
        """
        try:
            if not settings.SLACK_BOT_TOKEN:
                logger.warning("Slack bot token not configured")
                return False
            
            from slack_sdk import WebClient
            
            client = WebClient(token=settings.SLACK_BOT_TOKEN)
            
            # Format severity emoji
            emoji_map = {
                'critical': '🔴',
                'high': '🟠',
                'medium': '🟡',
                'low': '🔵',
                'info': '⚪'
            }
            
            emoji = emoji_map.get(alert.severity, '⚠️')
            
            message = {
                'channel': settings.SLACK_CHANNEL,
                'blocks': [
                    {
                        'type': 'header',
                        'text': {
                            'type': 'plain_text',
                            'text': f'{emoji} {alert.title}'
                        }
                    },
                    {
                        'type': 'section',
                        'fields': [
                            {
                                'type': 'mrkdwn',
                                'text': f'*Severity:*\n{alert.severity.upper()}'
                            },
                            {
                                'type': 'mrkdwn',
                                'text': f'*Alert ID:*\n#{alert.id}'
                            },
                            {
                                'type': 'mrkdwn',
                                'text': f'*Finding ID:*\n#{alert.finding_id}'
                            },
                            {
                                'type': 'mrkdwn',
                                'text': f'*Status:*\n{alert.status}'
                            }
                        ]
                    },
                    {
                        'type': 'section',
                        'text': {
                            'type': 'mrkdwn',
                            'text': f'*Description:*\n{alert.description}'
                        }
                    },
                    {
                        'type': 'actions',
                        'elements': [
                            {
                                'type': 'button',
                                'text': {
                                    'type': 'plain_text',
                                    'text': 'View Alert'
                                },
                                'url': f"{settings.FRONTEND_URL}/alerts/{alert.id}",
                                'style': 'primary' if alert.severity in ['critical', 'high'] else 'default'
                            }
                        ]
                    }
                ]
            }
            
            response = client.chat_postMessage(**message)
            
            self._log_notification(
                alert.id, 'slack', settings.SLACK_CHANNEL, 'sent'
            )
            
            logger.info(f"Slack message sent to {settings.SLACK_CHANNEL}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send Slack notification: {e}")
            self._log_notification(
                alert.id, 'slack', settings.SLACK_CHANNEL, 'failed', str(e)
            )
            return False
    
    def _create_email_text(self, alert: Alert) -> str:
        """Create plain text email body"""
        return f"""
Dark Web Intelligence Alert

Severity: {alert.severity.upper()}
Alert ID: #{alert.id}
Finding ID: #{alert.finding_id}

{alert.title}

{alert.description}

View full details: {settings.FRONTEND_URL}/alerts/{alert.id}

---
This is an automated alert from the Dark Web Intelligence & Monitoring System.
        """.strip()
    
    def _create_email_html(self, alert: Alert) -> str:
        """Create HTML email body"""
        severity_colors = {
            'critical': '#DC2626',
            'high': '#EA580C',
            'medium': '#CA8A04',
            'low': '#2563EB',
            'info': '#6B7280'
        }
        
        color = severity_colors.get(alert.severity, '#6B7280')
        
        return f"""
<!DOCTYPE html>
<html>
<head>
    <style>
        body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
        .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
        .header {{ background-color: {color}; color: white; padding: 20px; border-radius: 5px 5px 0 0; }}
        .content {{ background-color: #f9fafb; padding: 20px; border: 1px solid #e5e7eb; }}
        .button {{ display: inline-block; background-color: {color}; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px; margin-top: 15px; }}
        .footer {{ text-align: center; margin-top: 20px; color: #6b7280; font-size: 12px; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h2>🚨 Dark Web Intelligence Alert</h2>
            <p><strong>Severity: {alert.severity.upper()}</strong></p>
        </div>
        <div class="content">
            <h3>{alert.title}</h3>
            <p>{alert.description}</p>
            <p><strong>Alert ID:</strong> #{alert.id}</p>
            <p><strong>Finding ID:</strong> #{alert.finding_id}</p>
            <p><strong>Status:</strong> {alert.status}</p>
            <a href="{settings.FRONTEND_URL}/alerts/{alert.id}" class="button">View Full Alert</a>
        </div>
        <div class="footer">
            <p>This is an automated alert from the Dark Web Intelligence & Monitoring System.</p>
        </div>
    </div>
</body>
</html>
        """.strip()
    
    def _log_notification(
        self,
        alert_id: int,
        channel: str,
        recipient: str,
        status: str,
        error_message: str = None
    ):
        """Log notification to database"""
        try:
            db = SessionLocal()
            
            notification = Notification(
                alert_id=alert_id,
                channel=channel,
                recipient=recipient,
                status=status,
                error_message=error_message
            )
            
            db.add(notification)
            db.commit()
            db.close()
            
        except Exception as e:
            logger.error(f"Failed to log notification: {e}")


# Global notification service instance
notification_service = NotificationService()


def send_notification(
    title: str,
    message: str,
    severity: str = "info",
    channels: List[str] = None,
    recipients: List[str] = None
):
    """
    Simple wrapper to send notifications
    
    Args:
        title: Notification title
        message: Notification message
        severity: Severity level (info, warning, critical)
        channels: List of channels (email, slack, webhook)
        recipients: List of recipient addresses
    """
    if channels is None:
        channels = ['email'] if notification_service.email_enabled else []
    
    if recipients is None:
        recipients = []
    
    # For now, just log the notification
    # In production, you'd want to actually send via channels
    logger.info(f"Notification [{severity.upper()}]: {title} - {message}")
    
    # Store notification in database
    try:
        from backend.models import Notification
        from backend.database import SessionLocal
        
        db = SessionLocal()
        notification = Notification(
            title=title,
            message=message,
            severity=severity,
            channels=channels,
            status="sent"
        )
        db.add(notification)
        db.commit()
        db.close()
    except Exception as e:
        logger.error(f"Failed to store notification: {e}")
