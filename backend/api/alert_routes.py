from fastapi import APIRouter, HTTPException, Query, Depends, BackgroundTasks
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from ..models.schemas import (
    Alert, AlertRule, AlertNotification, BaseResponse, PaginatedResponse,
    AlertSeverity, AlertStatus, ResourceType
)
from ..utils.logger import get_logger
from ..utils.config import settings
import smtplib
import json
import httpx
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

logger = get_logger("alert_routes")
router = APIRouter()

# In-memory storage for alerts (in production, use a database)
alerts_db: List[Alert] = []
alert_rules_db: List[AlertRule] = []

class AlertManager:
    """Manages alert creation, notification, and delivery"""
    
    def __init__(self):
        self.email_enabled = bool(settings.smtp_server and settings.smtp_username and settings.smtp_password)
        self.slack_enabled = bool(settings.slack_webhook_url)
        
        if self.email_enabled:
            logger.info("Email notifications enabled")
        if self.slack_enabled:
            logger.info("Slack notifications enabled")
    
    def create_alert(self, alert: Alert) -> Alert:
        """Create a new alert and store it"""
        alert.alert_id = f"alert_{int(datetime.utcnow().timestamp())}_{len(alerts_db)}"
        alert.timestamp = datetime.utcnow()
        alert.status = AlertStatus.ACTIVE
        
        alerts_db.append(alert)
        logger.info(f"Created alert: {alert.alert_id} - {alert.message}")
        
        return alert
    
    def send_email_notification(self, alert: Alert, recipients: List[str]) -> bool:
        """Send email notification for an alert"""
        if not self.email_enabled:
            logger.warning("Email notifications not configured")
            return False
        
        try:
            msg = MIMEMultipart()
            msg['From'] = settings.smtp_username
            msg['To'] = ', '.join(recipients)
            sev_text = (alert.severity.value if hasattr(alert.severity, 'value') else str(alert.severity)).upper()
            msg['Subject'] = f"[{sev_text}] Cloud Monitor Alert: {alert.alert_type}"
            
            # Create email body
            body = f"""
            Cloud Monitor Alert
            
            Alert ID: {alert.alert_id}
            Severity: {alert.severity}
            Type: {alert.alert_type}
            Resource: {alert.resource_id}
            Message: {alert.message}
            Timestamp: {alert.timestamp}
            
            Please take appropriate action.
            """
            
            msg.attach(MIMEText(body, 'plain'))
            
            # Send email: STARTTLS on 587 or SSL on 465
            if settings.smtp_use_ssl or settings.smtp_port == 465:
                with smtplib.SMTP_SSL(settings.smtp_server, settings.smtp_port, timeout=15) as server:
                    if settings.smtp_debug:
                        server.set_debuglevel(1)
                    server.login(settings.smtp_username, settings.smtp_password)
                    server.send_message(msg)
            else:
                with smtplib.SMTP(settings.smtp_server, settings.smtp_port, timeout=15) as server:
                    if settings.smtp_debug:
                        server.set_debuglevel(1)
                    server.ehlo()
                    server.starttls()
                    server.ehlo()
                    server.login(settings.smtp_username, settings.smtp_password)
                    server.send_message(msg)
            
            logger.info(f"Email notification sent for alert {alert.alert_id}")
            return True
            
        except smtplib.SMTPAuthenticationError as e:
            logger.exception(f"SMTP authentication failed for user {settings.smtp_username}: {e}")
            return False
        except Exception as e:
            logger.exception(f"Failed to send email notification for alert {alert.alert_id}: {e!r}")
            return False
    
    def send_slack_notification(self, alert: Alert, channel: Optional[str] = None) -> bool:
        """Send Slack notification for an alert"""
        if not self.slack_enabled:
            logger.warning("Slack notifications not configured")
            return False
        
        try:
            # Prepare Slack message
            color_map = {
                AlertSeverity.LOW: "#36a64f",      # Green
                AlertSeverity.MEDIUM: "#ffa500",   # Orange
                AlertSeverity.HIGH: "#ff8c00",     # Dark Orange
                AlertSeverity.CRITICAL: "#ff0000"  # Red
            }
            
            slack_message = {
                "attachments": [
                    {
                        "color": color_map.get(alert.severity, "#000000"),
                        "title": f"🚨 Cloud Monitor Alert: {alert.alert_type}",
                        "fields": [
                            {
                                "title": "Alert ID",
                                "value": alert.alert_id,
                                "short": True
                            },
                            {
                                "title": "Severity",
                                "value": alert.severity.upper(),
                                "short": True
                            },
                            {
                                "title": "Resource",
                                "value": alert.resource_id,
                                "short": True
                            },
                            {
                                "title": "Timestamp",
                                "value": alert.timestamp.strftime("%Y-%m-%d %H:%M:%S UTC"),
                                "short": True
                            },
                            {
                                "title": "Message",
                                "value": alert.message,
                                "short": False
                            }
                        ],
                        "footer": "Cloud Monitor",
                        "ts": int(alert.timestamp.timestamp())
                    }
                ]
            }
            
            # Send to Slack
            webhook_url = settings.slack_webhook_url
            if channel and settings.slack_channel:
                # Note: This is a simplified approach. In production, you might need to use Slack's API
                webhook_url = webhook_url.replace("hooks.slack.com", f"hooks.slack.com/services/{channel}")
            
            async def send_slack():
                async with httpx.AsyncClient() as client:
                    response = await client.post(
                        webhook_url,
                        json=slack_message,
                        timeout=10.0
                    )
                    if response.status_code == 200:
                        logger.info(f"Slack notification sent for alert {alert.alert_id}")
                    else:
                        logger.error(f"Failed to send Slack notification: {response.status_code}")
            
            # Run in background
            import asyncio
            asyncio.create_task(send_slack())
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to send Slack notification for alert {alert.alert_id}: {str(e)}")
            return False
    
    def process_alert(self, alert: Alert, background_tasks: BackgroundTasks) -> Alert:
        """Process an alert and send notifications"""
        # Store the alert
        stored_alert = self.create_alert(alert)
        
        # Send notifications based on severity
        if alert.severity in [AlertSeverity.HIGH, AlertSeverity.CRITICAL]:
            # Send both email and Slack for high/critical alerts
            if self.email_enabled:
                background_tasks.add_task(
                    self.send_email_notification, 
                    stored_alert, 
                    ["admin@company.com"]  # Default recipients
                )
            
            if self.slack_enabled:
                background_tasks.add_task(
                    self.send_slack_notification, 
                    stored_alert, 
                    settings.slack_channel
                )
        
        elif alert.severity == AlertSeverity.MEDIUM:
            # Send Slack notification for medium alerts
            if self.slack_enabled:
                background_tasks.add_task(
                    self.send_slack_notification, 
                    stored_alert, 
                    settings.slack_channel
                )
        
        # Low severity alerts are just logged
        
        return stored_alert

# Global alert manager instance
alert_manager = AlertManager()

@router.post("/rules", response_model=AlertRule)
async def create_alert_rule(rule: AlertRule):
    """Create a new alert rule"""
    try:
        logger.info(f"Creating alert rule: {rule.name}")
        
        # Validate rule
        if rule.threshold <= 0:
            raise HTTPException(status_code=400, detail="Threshold must be greater than 0")
        
        if rule.resource_type not in ResourceType:
            raise HTTPException(status_code=400, detail="Invalid resource type")
        
        # Generate rule ID
        rule.rule_id = f"rule_{int(datetime.utcnow().timestamp())}_{len(alert_rules_db)}"
        rule.created_at = datetime.utcnow()
        rule.is_active = True
        
        # Store rule
        alert_rules_db.append(rule)
        
        logger.info(f"Alert rule created: {rule.rule_id}")
        return rule
        
    except Exception as e:
        logger.error(f"Failed to create alert rule: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to create alert rule: {str(e)}")

@router.get("/rules", response_model=List[AlertRule])
async def list_alert_rules(
    resource_type: Optional[ResourceType] = Query(None, description="Filter by resource type"),
    is_active: Optional[bool] = Query(None, description="Filter by active status")
):
    """List all alert rules with optional filtering"""
    try:
        logger.info("Listing alert rules")
        
        rules = alert_rules_db
        
        # Apply filters
        if resource_type:
            rules = [rule for rule in rules if rule.resource_type == resource_type]
        
        if is_active is not None:
            rules = [rule for rule in rules if rule.is_active == is_active]
        
        return rules
        
    except Exception as e:
        logger.error(f"Failed to list alert rules: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to list alert rules: {str(e)}")

@router.put("/rules/{rule_id}", response_model=AlertRule)
async def update_alert_rule(rule_id: str, updated_rule: AlertRule):
    """Update an existing alert rule"""
    try:
        logger.info(f"Updating alert rule: {rule_id}")
        
        # Find the rule
        rule_index = None
        for i, rule in enumerate(alert_rules_db):
            if rule.rule_id == rule_id:
                rule_index = i
                break
        
        if rule_index is None:
            raise HTTPException(status_code=404, detail="Alert rule not found")
        
        # Update the rule
        updated_rule.rule_id = rule_id
        updated_rule.updated_at = datetime.utcnow()
        updated_rule.created_at = alert_rules_db[rule_index].created_at
        
        alert_rules_db[rule_index] = updated_rule
        
        logger.info(f"Alert rule updated: {rule_id}")
        return updated_rule
        
    except Exception as e:
        logger.error(f"Failed to update alert rule {rule_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to update alert rule: {str(e)}")

@router.delete("/rules/{rule_id}", response_model=BaseResponse)
async def delete_alert_rule(rule_id: str):
    """Delete an alert rule"""
    try:
        logger.info(f"Deleting alert rule: {rule_id}")
        
        # Find and remove the rule
        for i, rule in enumerate(alert_rules_db):
            if rule.rule_id == rule_id:
                del alert_rules_db[i]
                logger.info(f"Alert rule deleted: {rule_id}")
                return BaseResponse(
                    success=True,
                    message=f"Alert rule {rule_id} deleted successfully"
                )
        
        raise HTTPException(status_code=404, detail="Alert rule not found")
        
    except Exception as e:
        logger.error(f"Failed to delete alert rule {rule_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to delete alert rule: {str(e)}")

@router.post("/", response_model=Alert)
async def create_alert(alert: Alert, background_tasks: BackgroundTasks):
    """Create a new alert and send notifications"""
    try:
        logger.info(f"Creating alert: {alert.alert_type}")
        
        # Process the alert (store and send notifications)
        created_alert = alert_manager.process_alert(alert, background_tasks)
        
        return created_alert
        
    except Exception as e:
        logger.error(f"Failed to create alert: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to create alert: {str(e)}")

@router.get("/", response_model=List[Alert])
async def list_alerts(
    severity: Optional[AlertSeverity] = Query(None, description="Filter by severity"),
    status: Optional[AlertStatus] = Query(None, description="Filter by status"),
    resource_type: Optional[ResourceType] = Query(None, description="Filter by resource type"),
    hours: int = Query(24, description="Number of hours to look back", ge=1, le=168)
):
    """List all alerts with optional filtering"""
    try:
        logger.info("Listing alerts")
        
        end_time = datetime.utcnow()
        start_time = end_time - timedelta(hours=hours)
        
        # Filter alerts by time
        filtered_alerts = [
            alert for alert in alerts_db 
            if alert.timestamp >= start_time
        ]
        
        # Apply additional filters
        if severity:
            filtered_alerts = [alert for alert in filtered_alerts if alert.severity == severity]
        
        if status:
            filtered_alerts = [alert for alert in filtered_alerts if alert.status == status]
        
        if resource_type:
            filtered_alerts = [alert for alert in filtered_alerts if alert.resource_type == resource_type]
        
        # Sort by timestamp (newest first)
        filtered_alerts.sort(key=lambda x: x.timestamp, reverse=True)
        
        return filtered_alerts
        
    except Exception as e:
        logger.error(f"Failed to list alerts: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to list alerts: {str(e)}")

@router.get("/{alert_id}", response_model=Alert)
async def get_alert(alert_id: str):
    """Get a specific alert by ID"""
    try:
        logger.info(f"Getting alert: {alert_id}")
        
        for alert in alerts_db:
            if alert.alert_id == alert_id:
                return alert
        
        raise HTTPException(status_code=404, detail="Alert not found")
        
    except Exception as e:
        logger.error(f"Failed to get alert {alert_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get alert: {str(e)}")

@router.put("/{alert_id}/status", response_model=Alert)
async def update_alert_status(alert_id: str, status: AlertStatus):
    """Update the status of an alert"""
    try:
        logger.info(f"Updating alert {alert_id} status to {status}")
        
        for alert in alerts_db:
            if alert.alert_id == alert_id:
                alert.status = status
                alert.updated_at = datetime.utcnow()
                logger.info(f"Alert {alert_id} status updated to {status}")
                return alert
        
        raise HTTPException(status_code=404, detail="Alert not found")
        
    except Exception as e:
        logger.error(f"Failed to update alert {alert_id} status: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to update alert status: {str(e)}")

@router.post("/{alert_id}/acknowledge", response_model=BaseResponse)
async def acknowledge_alert(alert_id: str):
    """Acknowledge an alert"""
    try:
        logger.info(f"Acknowledging alert: {alert_id}")
        
        for alert in alerts_db:
            if alert.alert_id == alert_id:
                alert.status = AlertStatus.ACKNOWLEDGED
                alert.acknowledged_at = datetime.utcnow()
                logger.info(f"Alert {alert_id} acknowledged")
                return BaseResponse(
                    success=True,
                    message=f"Alert {alert_id} acknowledged successfully"
                )
        
        raise HTTPException(status_code=404, detail="Alert not found")
        
    except Exception as e:
        logger.error(f"Failed to acknowledge alert {alert_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to acknowledge alert: {str(e)}")

@router.post("/{alert_id}/resolve", response_model=BaseResponse)
async def resolve_alert(alert_id: str):
    """Resolve an alert"""
    try:
        logger.info(f"Resolving alert: {alert_id}")
        
        for alert in alerts_db:
            if alert.alert_id == alert_id:
                alert.status = AlertStatus.RESOLVED
                alert.resolved_at = datetime.utcnow()
                logger.info(f"Alert {alert_id} resolved")
                return BaseResponse(
                    success=True,
                    message=f"Alert {alert_id} resolved successfully"
                )
        
        raise HTTPException(status_code=404, detail="Alert not found")
        
    except Exception as e:
        logger.error(f"Failed to resolve alert {alert_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to resolve alert: {str(e)}")

@router.get("/summary/stats", response_model=Dict[str, Any])
async def get_alerts_summary():
    """Get summary statistics for alerts"""
    try:
        logger.info("Getting alerts summary")
        
        total_alerts = len(alerts_db)
        active_alerts = len([alert for alert in alerts_db if alert.status == AlertStatus.ACTIVE])
        acknowledged_alerts = len([alert for alert in alerts_db if alert.status == AlertStatus.ACKNOWLEDGED])
        resolved_alerts = len([alert for alert in alerts_db if alert.status == AlertStatus.RESOLVED])
        
        # Count by severity
        severity_counts = {}
        for alert in alerts_db:
            severity = alert.severity.value
            severity_counts[severity] = severity_counts.get(severity, 0) + 1
        
        # Count by resource type
        resource_counts = {}
        for alert in alerts_db:
            resource_type = alert.resource_type.value
            resource_counts[resource_type] = resource_counts.get(resource_type, 0) + 1
        
        return {
            "total_alerts": total_alerts,
            "active_alerts": active_alerts,
            "acknowledged_alerts": acknowledged_alerts,
            "resolved_alerts": resolved_alerts,
            "severity_distribution": severity_counts,
            "resource_type_distribution": resource_counts,
            "last_updated": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Failed to get alerts summary: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get alerts summary: {str(e)}")

@router.post("/test/email", response_model=BaseResponse)
async def test_email_notification(
    email: str = Query(..., description="Email address to send test notification to")
):
    """Send a test email notification"""
    try:
        logger.info(f"Sending test email to: {email}")
        
        if not alert_manager.email_enabled:
            raise HTTPException(status_code=400, detail="Email notifications not configured")
        
        # Create a test alert
        test_alert = Alert(
            alert_id="test_email",
            resource_id="test_resource",
            resource_type=ResourceType.EC2,
            alert_type="TEST_NOTIFICATION",
            severity=AlertSeverity.MEDIUM,
            message="This is a test email notification from Cloud Monitor",
            timestamp=datetime.utcnow()
        )
        
        # Send test email
        success = alert_manager.send_email_notification(test_alert, [email])
        
        if success:
            return BaseResponse(
                success=True,
                message=f"Test email sent successfully to {email}"
            )
        else:
            raise HTTPException(status_code=500, detail="Failed to send test email")
        
    except Exception as e:
        logger.error(f"Failed to send test email: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to send test email: {str(e)}")

@router.post("/test/slack", response_model=BaseResponse)
async def test_slack_notification():
    """Send a test Slack notification"""
    try:
        logger.info("Sending test Slack notification")
        
        if not alert_manager.slack_enabled:
            raise HTTPException(status_code=400, detail="Slack notifications not configured")
        
        # Create a test alert
        test_alert = Alert(
            alert_id="test_slack",
            resource_id="test_resource",
            resource_type=ResourceType.EC2,
            alert_type="TEST_NOTIFICATION",
            severity=AlertSeverity.MEDIUM,
            message="This is a test Slack notification from Cloud Monitor",
            timestamp=datetime.utcnow()
        )
        
        # Send test Slack notification
        success = alert_manager.send_slack_notification(test_alert)
        
        if success:
            return BaseResponse(
                success=True,
                message="Test Slack notification sent successfully"
            )
        else:
            raise HTTPException(status_code=500, detail="Failed to send test Slack notification")
        
    except Exception as e:
        logger.error(f"Failed to send test Slack notification: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to send test Slack notification: {str(e)}")



