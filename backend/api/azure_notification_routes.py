# backend/api/azure_notification_routes.py
"""
Azure Notification API Routes
Provides notification, alerting, and communication endpoints for Azure resources
"""
from fastapi import APIRouter, HTTPException, Query
from typing import List, Dict, Any, Optional
from datetime import datetime

from ..azure.notification_client import azure_notification_client, AlertNotification
from ..utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/azure/notifications", tags=["Azure Notifications"])

@router.post("/send-alert", response_model=Dict[str, Any])
async def send_alert_notification(
    alert_name: str,
    resource_id: str,
    severity: str,
    condition: str,
    description: str,
    channels: Optional[List[str]] = None
):
    """
    Send alert notification through Azure notification channels
    Similar to AWS SNS publish message
    """
    try:
        logger.info(f"Sending Azure alert notification: {alert_name}")
        
        # Create alert notification
        alert = AlertNotification(
            alert_id=f"alert-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            resource_id=resource_id,
            alert_name=alert_name,
            severity=severity,
            condition=condition,
            description=description,
            timestamp=datetime.now(),
            status="Triggered",
            notification_channels=channels or ["email", "service_bus"]
        )
        
        success = azure_notification_client.send_alert_notification(alert, channels)
        
        if success:
            return {
                "success": True,
                "message": f"Alert notification sent successfully",
                "alert_id": alert.alert_id,
                "channels": alert.notification_channels,
                "sent_at": datetime.now().isoformat()
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to send alert notification")
        
    except Exception as e:
        logger.error(f"Failed to send Azure alert notification: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to send alert notification: {str(e)}")

@router.post("/send-cost-alert", response_model=Dict[str, Any])
async def send_cost_alert_notification(
    current_cost: float,
    threshold: float,
    currency: str = "USD",
    period: str = "monthly"
):
    """
    Send cost threshold alert notification
    """
    try:
        logger.info(f"Sending Azure cost alert: ${current_cost:.2f} exceeds ${threshold:.2f}")
        
        cost_data = {
            "current_cost": current_cost,
            "threshold": threshold,
            "currency": currency,
            "period": period,
            "percentage_over": ((current_cost - threshold) / threshold * 100) if threshold > 0 else 0
        }
        
        success = azure_notification_client.send_cost_alert(cost_data)
        
        if success:
            return {
                "success": True,
                "message": f"Cost alert sent successfully",
                "cost_data": cost_data,
                "sent_at": datetime.now().isoformat()
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to send cost alert")
        
    except Exception as e:
        logger.error(f"Failed to send Azure cost alert: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to send cost alert: {str(e)}")

@router.post("/send-performance-alert", response_model=Dict[str, Any])
async def send_performance_alert_notification(
    resource_id: str,
    metric_name: str,
    condition: str,
    threshold: float,
    current_value: float,
    severity: str = "Medium"
):
    """
    Send performance threshold alert notification
    """
    try:
        logger.info(f"Sending Azure performance alert: {metric_name} {condition} {threshold}")
        
        performance_data = {
            "resource_id": resource_id,
            "metric_name": metric_name,
            "condition": condition,
            "threshold": threshold,
            "current_value": current_value,
            "severity": severity,
            "description": f"{metric_name} is {current_value} which {condition} threshold of {threshold}"
        }
        
        success = azure_notification_client.send_performance_alert(performance_data)
        
        if success:
            return {
                "success": True,
                "message": f"Performance alert sent successfully",
                "performance_data": performance_data,
                "sent_at": datetime.now().isoformat()
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to send performance alert")
        
    except Exception as e:
        logger.error(f"Failed to send Azure performance alert: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to send performance alert: {str(e)}")

@router.get("/history", response_model=List[Dict[str, Any]])
async def get_notification_history(hours: int = Query(24, description="Number of hours of history", ge=1, le=168)):
    """
    Get Azure notification history
    Similar to AWS SNS message history
    """
    try:
        logger.info(f"Fetching Azure notification history for {hours} hours")
        
        notifications = azure_notification_client.get_notification_history(hours)
        
        return [
            {
                "message_id": notif.message_id,
                "subject": notif.subject,
                "body": notif.body,
                "priority": notif.priority,
                "recipient": notif.recipient,
                "notification_type": notif.notification_type,
                "created_at": notif.created_at.isoformat(),
                "sent_at": notif.sent_at.isoformat() if notif.sent_at else None,
                "status": notif.status
            }
            for notif in notifications
        ]
        
    except Exception as e:
        logger.error(f"Failed to get Azure notification history: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve notification history: {str(e)}")

@router.post("/subscriptions", response_model=Dict[str, Any])
async def create_notification_subscription(
    topic_name: str,
    endpoint: str,
    protocol: str = "https"
):
    """
    Create notification subscription
    Similar to AWS SNS subscription creation
    """
    try:
        logger.info(f"Creating Azure notification subscription for {topic_name}")
        
        success = azure_notification_client.create_notification_subscription(
            topic_name, endpoint, protocol
        )
        
        if success:
            return {
                "success": True,
                "message": f"Notification subscription created successfully",
                "subscription": {
                    "topic": topic_name,
                    "endpoint": endpoint,
                    "protocol": protocol,
                    "created_at": datetime.now().isoformat()
                }
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to create notification subscription")
        
    except Exception as e:
        logger.error(f"Failed to create Azure notification subscription: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to create subscription: {str(e)}")

@router.get("/channels/test", response_model=Dict[str, Any])
async def test_notification_channels():
    """
    Test all configured Azure notification channels
    """
    try:
        logger.info("Testing Azure notification channels")
        
        test_results = azure_notification_client.test_notification_channels()
        
        # Calculate overall health
        total_channels = len(test_results)
        working_channels = sum(1 for result in test_results.values() if result)
        health_percentage = (working_channels / total_channels * 100) if total_channels > 0 else 0
        
        return {
            "test_results": test_results,
            "summary": {
                "total_channels": total_channels,
                "working_channels": working_channels,
                "health_percentage": round(health_percentage, 1),
                "overall_status": "healthy" if health_percentage >= 75 else "degraded" if health_percentage >= 50 else "unhealthy"
            },
            "tested_at": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Failed to test Azure notification channels: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to test notification channels: {str(e)}")

@router.get("/channels/status", response_model=Dict[str, Any])
async def get_notification_channels_status():
    """
    Get status of all Azure notification channels
    """
    try:
        logger.info("Checking Azure notification channels status")
        
        # Check channel configurations
        channels_status = {
            "email": {
                "configured": bool(azure_notification_client.email_client or azure_notification_client.email_connection_string),
                "status": "configured" if azure_notification_client.email_client else "demo_mode",
                "description": "Azure Communication Services Email"
            },
            "service_bus": {
                "configured": bool(azure_notification_client.service_bus_client or azure_notification_client.service_bus_connection_string),
                "status": "configured" if azure_notification_client.service_bus_client else "demo_mode",
                "description": "Azure Service Bus Messaging"
            },
            "event_grid": {
                "configured": bool(azure_notification_client.event_grid_client or azure_notification_client.event_grid_endpoint),
                "status": "configured" if azure_notification_client.event_grid_client else "demo_mode",
                "description": "Azure Event Grid Events"
            },
            "webhook": {
                "configured": True,  # Webhook is always available
                "status": "available",
                "description": "Custom HTTP Webhooks"
            }
        }
        
        # Count configured channels
        configured_count = sum(1 for channel in channels_status.values() if channel['configured'])
        total_count = len(channels_status)
        
        return {
            "channels": channels_status,
            "summary": {
                "total_channels": total_count,
                "configured_channels": configured_count,
                "demo_mode": configured_count == 0,
                "configuration_percentage": round((configured_count / total_count * 100), 1)
            },
            "checked_at": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Failed to get notification channels status: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get channels status: {str(e)}")

@router.get("/templates", response_model=List[Dict[str, Any]])
async def get_notification_templates():
    """
    Get available notification templates
    """
    try:
        templates = [
            {
                "id": "cost_alert_template",
                "name": "Cost Alert Template",
                "type": "cost_alert",
                "subject": "Azure Cost Alert - Budget Threshold Exceeded",
                "description": "Template for cost threshold alerts",
                "variables": ["current_cost", "threshold", "percentage_over", "period"]
            },
            {
                "id": "performance_alert_template",
                "name": "Performance Alert Template", 
                "type": "performance_alert",
                "subject": "Azure Performance Alert - {metric_name} Threshold Exceeded",
                "description": "Template for performance metric alerts",
                "variables": ["resource_id", "metric_name", "condition", "threshold", "current_value"]
            },
            {
                "id": "security_alert_template",
                "name": "Security Alert Template",
                "type": "security_alert", 
                "subject": "Azure Security Alert - {alert_type}",
                "description": "Template for security-related alerts",
                "variables": ["alert_type", "resource_id", "severity", "description"]
            },
            {
                "id": "maintenance_alert_template",
                "name": "Maintenance Alert Template",
                "type": "maintenance_alert",
                "subject": "Azure Maintenance Notification - {maintenance_type}",
                "description": "Template for maintenance and operational alerts",
                "variables": ["maintenance_type", "scheduled_time", "affected_resources", "duration"]
            }
        ]
        
        return templates
        
    except Exception as e:
        logger.error(f"Failed to get notification templates: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get notification templates: {str(e)}")

# Health check endpoint
@router.get("/health")
async def health_check():
    """Health check for Azure Notifications integration"""
    try:
        # Get a quick status check
        channels_status = {
            "email": bool(azure_notification_client.email_client),
            "service_bus": bool(azure_notification_client.service_bus_client),
            "event_grid": bool(azure_notification_client.event_grid_client),
            "webhook": True
        }
        
        configured_channels = sum(1 for status in channels_status.values() if status)
        
        return {
            "status": "healthy",
            "service": "Azure Notifications",
            "timestamp": datetime.now().isoformat(),
            "demo_mode": configured_channels == 1,  # Only webhook is always true
            "configured_channels": configured_channels,
            "available_channels": list(channels_status.keys())
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "service": "Azure Notifications",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }