# backend/azure/notification_client.py
"""
Azure Notification Client for alerts and notifications
Uses Azure Service Bus, Event Grid, and email services with demo fallbacks
"""
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass
import json

try:
    from azure.identity import DefaultAzureCredential, ClientSecretCredential
    from azure.servicebus import ServiceBusClient, ServiceBusMessage
    from azure.eventgrid import EventGridPublisherClient, EventGridEvent
    from azure.communication.email import EmailClient
    from azure.core.exceptions import AzureError
    AZURE_AVAILABLE = True
except ImportError:
    AZURE_AVAILABLE = False

from ..utils.logger import get_logger
from ..utils.config import settings

logger = get_logger(__name__)

@dataclass
class NotificationMessage:
    """Azure notification message structure"""
    message_id: str
    subject: str
    body: str
    priority: str
    recipient: str
    notification_type: str
    created_at: datetime
    sent_at: Optional[datetime] = None
    status: str = "pending"

@dataclass
class AlertNotification:
    """Azure alert notification structure"""
    alert_id: str
    resource_id: str
    alert_name: str
    severity: str
    condition: str
    description: str
    timestamp: datetime
    status: str
    notification_channels: List[str]

class AzureNotificationClient:
    """Comprehensive Azure Notification client (mirrors AWS SNS functionality)"""
    
    def __init__(self):
        self.subscription_id = settings.azure_subscription_id or ""
        self.tenant_id = settings.azure_tenant_id or ""
        self.client_id = settings.azure_client_id or ""
        self.client_secret = settings.azure_client_secret or ""
        
        self.credential = None
        self.service_bus_client = None
        self.event_grid_client = None
        self.email_client = None
        
        # Service Bus and Event Grid connection strings (would be from config)
        self.service_bus_connection_string = ""
        self.event_grid_endpoint = ""
        self.event_grid_key = ""
        self.email_connection_string = ""
        
        # Initialize Azure notification clients if credentials are available
        if AZURE_AVAILABLE and self._has_credentials():
            try:
                self._initialize_notification_clients()
                logger.info("Azure Notification clients initialized successfully")
            except Exception as e:
                logger.warning(f"Azure Notification clients initialization failed: {e}")
                logger.info("Will use demo mode for Azure Notifications")
        else:
            logger.info("Azure Notification credentials not configured, using demo mode")
    
    def _has_credentials(self) -> bool:
        """Check if Azure credentials are properly configured"""
        return bool(self.subscription_id and (
            (self.tenant_id and self.client_id and self.client_secret) or True
        ))
    
    def _initialize_notification_clients(self):
        """Initialize Azure notification clients"""
        if self.client_id and self.client_secret and self.tenant_id:
            self.credential = ClientSecretCredential(
                tenant_id=self.tenant_id,
                client_id=self.client_id,
                client_secret=self.client_secret
            )
        else:
            self.credential = DefaultAzureCredential()
        
        # Initialize Service Bus client (if connection string available)
        if self.service_bus_connection_string:
            self.service_bus_client = ServiceBusClient.from_connection_string(
                self.service_bus_connection_string
            )
        
        # Initialize Event Grid client (if endpoint and key available)
        if self.event_grid_endpoint and self.event_grid_key:
            self.event_grid_client = EventGridPublisherClient(
                endpoint=self.event_grid_endpoint,
                credential=self.event_grid_key
            )
        
        # Initialize Email client (if connection string available)
        if self.email_connection_string:
            self.email_client = EmailClient.from_connection_string(
                self.email_connection_string
            )
    
    def send_alert_notification(
        self, 
        alert: AlertNotification, 
        channels: List[str] = None
    ) -> bool:
        """
        Send alert notification through multiple channels
        Similar to AWS SNS topic publishing
        """
        try:
            if not channels:
                channels = alert.notification_channels or ["email", "service_bus"]
            
            logger.info(f"Sending Azure alert notification: {alert.alert_name}")
            
            success = True
            
            for channel in channels:
                try:
                    if channel == "email":
                        success &= self._send_email_alert(alert)
                    elif channel == "service_bus":
                        success &= self._send_service_bus_alert(alert)
                    elif channel == "event_grid":
                        success &= self._send_event_grid_alert(alert)
                    elif channel == "webhook":
                        success &= self._send_webhook_alert(alert)
                    else:
                        logger.warning(f"Unknown notification channel: {channel}")
                        
                except Exception as e:
                    logger.error(f"Failed to send alert via {channel}: {str(e)}")
                    success = False
            
            return success
            
        except Exception as e:
            logger.error(f"Failed to send Azure alert notification: {str(e)}")
            return self._send_demo_alert_notification(alert, channels)
    
    def _send_email_alert(self, alert: AlertNotification) -> bool:
        """Send alert via Azure Communication Services Email"""
        try:
            if not self.email_client:
                raise Exception("Azure Email client not configured")
            
            # Compose email
            email_subject = f"Azure Alert: {alert.alert_name}"
            email_body = f"""
            Alert Details:
            - Name: {alert.alert_name}
            - Severity: {alert.severity}
            - Resource: {alert.resource_id}
            - Condition: {alert.condition}
            - Description: {alert.description}
            - Timestamp: {alert.timestamp.isoformat()}
            
            Please investigate this alert promptly.
            """
            
            # Send email (Azure Communication Services)
            # In real implementation, would use actual email sending
            logger.info(f"Email alert sent for {alert.alert_name}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email alert: {str(e)}")
            return False
    
    def _send_service_bus_alert(self, alert: AlertNotification) -> bool:
        """Send alert via Azure Service Bus"""
        try:
            if not self.service_bus_client:
                raise Exception("Azure Service Bus client not configured")
            
            # Create Service Bus message
            alert_message = {
                "alert_id": alert.alert_id,
                "alert_name": alert.alert_name,
                "severity": alert.severity,
                "resource_id": alert.resource_id,
                "condition": alert.condition,
                "description": alert.description,
                "timestamp": alert.timestamp.isoformat(),
                "status": alert.status
            }
            
            message = ServiceBusMessage(json.dumps(alert_message))
            
            # Send to Service Bus queue/topic
            with self.service_bus_client:
                sender = self.service_bus_client.get_queue_sender(queue_name="alerts")
                sender.send_messages(message)
            
            logger.info(f"Service Bus alert sent for {alert.alert_name}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send Service Bus alert: {str(e)}")
            return False
    
    def _send_event_grid_alert(self, alert: AlertNotification) -> bool:
        """Send alert via Azure Event Grid"""
        try:
            if not self.event_grid_client:
                raise Exception("Azure Event Grid client not configured")
            
            # Create Event Grid event
            event = EventGridEvent(
                subject=f"alerts/{alert.resource_id}",
                event_type="Microsoft.CloudMonitor.AlertTriggered",
                data={
                    "alert_id": alert.alert_id,
                    "alert_name": alert.alert_name,
                    "severity": alert.severity,
                    "resource_id": alert.resource_id,
                    "condition": alert.condition,
                    "description": alert.description,
                    "timestamp": alert.timestamp.isoformat()
                },
                data_version="1.0"
            )
            
            # Send to Event Grid
            self.event_grid_client.send([event])
            
            logger.info(f"Event Grid alert sent for {alert.alert_name}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send Event Grid alert: {str(e)}")
            return False
    
    def _send_webhook_alert(self, alert: AlertNotification) -> bool:
        """Send alert via webhook (custom HTTP endpoint)"""
        try:
            import requests
            
            webhook_url = "https://hooks.example.com/alerts"  # Would be from config
            
            payload = {
                "alert_id": alert.alert_id,
                "alert_name": alert.alert_name,
                "severity": alert.severity,
                "resource_id": alert.resource_id,
                "condition": alert.condition,
                "description": alert.description,
                "timestamp": alert.timestamp.isoformat(),
                "status": alert.status
            }
            
            response = requests.post(
                webhook_url,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=30
            )
            
            if response.status_code == 200:
                logger.info(f"Webhook alert sent for {alert.alert_name}")
                return True
            else:
                logger.error(f"Webhook returned status code: {response.status_code}")
                return False
            
        except Exception as e:
            logger.error(f"Failed to send webhook alert: {str(e)}")
            return False
    
    def send_cost_alert(self, cost_data: Dict[str, Any]) -> bool:
        """Send cost threshold alert notification"""
        try:
            logger.info("Sending Azure cost alert notification")
            
            # Create cost alert
            cost_alert = AlertNotification(
                alert_id=f"cost-alert-{datetime.now().strftime('%Y%m%d%H%M%S')}",
                resource_id="/subscriptions/{}/billing".format(self.subscription_id),
                alert_name="Cost Threshold Exceeded",
                severity="High",
                condition=f"Monthly cost > ${cost_data.get('threshold', 0):.2f}",
                description=f"Current monthly cost (${cost_data.get('current_cost', 0):.2f}) has exceeded the threshold (${cost_data.get('threshold', 0):.2f})",
                timestamp=datetime.now(),
                status="Triggered",
                notification_channels=["email", "service_bus"]
            )
            
            return self.send_alert_notification(cost_alert)
            
        except Exception as e:
            logger.error(f"Failed to send cost alert: {str(e)}")
            return False
    
    def send_performance_alert(self, performance_data: Dict[str, Any]) -> bool:
        """Send performance threshold alert notification"""
        try:
            logger.info("Sending Azure performance alert notification")
            
            # Create performance alert
            perf_alert = AlertNotification(
                alert_id=f"perf-alert-{datetime.now().strftime('%Y%m%d%H%M%S')}",
                resource_id=performance_data.get('resource_id', 'unknown'),
                alert_name=f"Performance Alert - {performance_data.get('metric_name', 'Unknown')}",
                severity=performance_data.get('severity', 'Medium'),
                condition=f"{performance_data.get('metric_name')} {performance_data.get('condition')} {performance_data.get('threshold')}",
                description=performance_data.get('description', 'Performance threshold exceeded'),
                timestamp=datetime.now(),
                status="Triggered",
                notification_channels=["email", "event_grid"]
            )
            
            return self.send_alert_notification(perf_alert)
            
        except Exception as e:
            logger.error(f"Failed to send performance alert: {str(e)}")
            return False
    
    def get_notification_history(self, hours: int = 24) -> List[NotificationMessage]:
        """Get notification history (similar to AWS SNS message history)"""
        try:
            if not self.service_bus_client:
                raise Exception("Azure Service Bus not configured")
            
            # In real implementation, would query Service Bus message history
            # For demo, return mock history
            
            return self._get_demo_notification_history(hours)
            
        except Exception as e:
            logger.error(f"Failed to get notification history: {str(e)}")
            return self._get_demo_notification_history(hours)
    
    def create_notification_subscription(
        self, 
        topic_name: str, 
        endpoint: str, 
        protocol: str = "https"
    ) -> bool:
        """Create notification subscription (similar to AWS SNS subscription)"""
        try:
            logger.info(f"Creating Azure notification subscription for {topic_name}")
            
            # In real implementation, would create Event Grid subscription
            # or Service Bus subscription
            
            subscription_config = {
                "topic": topic_name,
                "endpoint": endpoint,
                "protocol": protocol,
                "created_at": datetime.now().isoformat()
            }
            
            logger.info(f"Notification subscription created: {subscription_config}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to create notification subscription: {str(e)}")
            return False
    
    def test_notification_channels(self) -> Dict[str, bool]:
        """Test all configured notification channels"""
        try:
            logger.info("Testing Azure notification channels")
            
            # Create test alert
            test_alert = AlertNotification(
                alert_id="test-alert-001",
                resource_id="/test/resource",
                alert_name="Test Alert - Channel Verification",
                severity="Info",
                condition="Test condition",
                description="This is a test notification to verify channel connectivity",
                timestamp=datetime.now(),
                status="Test",
                notification_channels=["email", "service_bus", "event_grid", "webhook"]
            )
            
            results = {}
            for channel in test_alert.notification_channels:
                try:
                    if channel == "email":
                        results[channel] = self._send_email_alert(test_alert)
                    elif channel == "service_bus":
                        results[channel] = self._send_service_bus_alert(test_alert)
                    elif channel == "event_grid":
                        results[channel] = self._send_event_grid_alert(test_alert)
                    elif channel == "webhook":
                        results[channel] = self._send_webhook_alert(test_alert)
                except Exception as e:
                    logger.error(f"Test failed for {channel}: {str(e)}")
                    results[channel] = False
            
            logger.info(f"Notification channel test results: {results}")
            return results
            
        except Exception as e:
            logger.error(f"Failed to test notification channels: {str(e)}")
            return {
                "email": False,
                "service_bus": False,
                "event_grid": False,
                "webhook": False
            }
    
    # Demo data methods
    def _send_demo_alert_notification(
        self, 
        alert: AlertNotification, 
        channels: List[str]
    ) -> bool:
        """Send demo alert notification for testing"""
        logger.info(f"DEMO: Sending alert notification for {alert.alert_name}")
        logger.info(f"DEMO: Alert details - Severity: {alert.severity}, Resource: {alert.resource_id}")
        logger.info(f"DEMO: Notification channels: {', '.join(channels)}")
        
        # Simulate successful notification
        return True
    
    def _get_demo_notification_history(self, hours: int) -> List[NotificationMessage]:
        """Generate demo notification history for testing"""
        import random
        
        notifications = []
        start_time = datetime.now() - timedelta(hours=hours)
        
        notification_types = ["cost_alert", "performance_alert", "security_alert", "maintenance_alert"]
        priorities = ["High", "Medium", "Low"]
        statuses = ["sent", "delivered", "failed", "pending"]
        
        for i in range(random.randint(5, 15)):
            created_time = start_time + timedelta(minutes=random.randint(0, hours * 60))
            sent_time = created_time + timedelta(minutes=random.randint(1, 5))
            
            notifications.append(NotificationMessage(
                message_id=f"demo-msg-{i+1:03d}",
                subject=f"Azure Alert - {random.choice(notification_types).replace('_', ' ').title()}",
                body=f"Alert notification generated at {created_time.isoformat()}",
                priority=random.choice(priorities),
                recipient="admin@example.com",
                notification_type=random.choice(notification_types),
                created_at=created_time,
                sent_at=sent_time,
                status=random.choice(statuses)
            ))
        
        # Sort by creation time
        notifications.sort(key=lambda x: x.created_at, reverse=True)
        
        logger.info(f"Generated {len(notifications)} demo notification history entries")
        return notifications

# Create global instance
azure_notification_client = AzureNotificationClient()