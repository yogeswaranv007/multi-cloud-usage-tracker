"""
Enhanced Alert Routes with SNS Integration
"""
from fastapi import APIRouter, HTTPException, Query, Depends, BackgroundTasks
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta

from ..models.schemas import (
    Alert, AlertRule, AlertNotification, BaseResponse, PaginatedResponse,
    AlertSeverity, AlertStatus, ResourceType, AlertType
)
from ..utils.logger import get_logger
from ..aws.sns_manager import SNSManager
from ..aws.alert_manager import AlertManager
from ..aws.ec2_manager import EC2Manager
from ..aws.cost_explorer import CostExplorer

logger = get_logger("enhanced_alert_routes")
router = APIRouter()

# Initialize managers
sns_manager = SNSManager()
ec2_manager = EC2Manager()
cost_explorer = CostExplorer()
alert_manager = AlertManager(sns_manager, ec2_manager, cost_explorer)

@router.post("/sns/setup", response_model=BaseResponse)
async def setup_sns_topic(
    topic_name: str = Query(..., description="SNS topic name"),
    email: Optional[str] = Query(None, description="Email to subscribe to the topic")
):
    """Setup SNS topic and optionally subscribe an email"""
    try:
        logger.info(f"Setting up SNS topic: {topic_name}")
        
        # Create SNS topic
        topic_arn = sns_manager.create_topic(topic_name)
        
        # Subscribe email if provided
        if email:
            subscription_arn = sns_manager.subscribe_email(email, topic_arn)
            logger.info(f"Subscribed {email} to topic: {subscription_arn}")
        
        return BaseResponse(
            success=True,
            message=f"SNS topic '{topic_name}' created successfully. Topic ARN: {topic_arn}"
        )
        
    except Exception as e:
        logger.error(f"Failed to setup SNS topic: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to setup SNS topic: {str(e)}")

@router.get("/sns/topics", response_model=List[Dict[str, Any]])
async def list_sns_topics():
    """List all SNS topics"""
    try:
        logger.info("Listing SNS topics")
        topics = sns_manager.list_topics()
        return topics
    except Exception as e:
        logger.error(f"Failed to list SNS topics: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to list SNS topics: {str(e)}")

@router.post("/sns/test", response_model=BaseResponse)
async def test_sns_notification(
    subject: str = Query("Test Alert", description="Alert subject"),
    message: str = Query("This is a test alert from Cloud Monitor", description="Alert message")
):
    """Send a test SNS notification"""
    try:
        logger.info("Sending test SNS notification")
        
        message_id = sns_manager.send_alert(subject, message)
        
        return BaseResponse(
            success=True,
            message=f"Test notification sent successfully. Message ID: {message_id}"
        )
        
    except Exception as e:
        logger.error(f"Failed to send test SNS notification: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to send test SNS notification: {str(e)}")

@router.get("/", response_model=List[Alert])
async def list_alerts(
    status: Optional[str] = Query(None, description="Filter by status"),
    severity: Optional[AlertSeverity] = Query(None, description="Filter by severity"),
    resource_id: Optional[str] = Query(None, description="Filter by resource ID"),
    limit: int = Query(50, description="Maximum number of alerts to return", ge=1, le=100)
):
    """List all alerts with optional filtering"""
    try:
        logger.info("Listing alerts")
        
        alerts = alert_manager.get_alerts(
            status=status,
            severity=severity,
            resource_id=resource_id,
            limit=limit
        )
        
        return alerts
        
    except Exception as e:
        logger.error(f"Failed to list alerts: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to list alerts: {str(e)}")

@router.get("/{alert_id}", response_model=Alert)
async def get_alert(alert_id: str):
    """Get a specific alert by ID"""
    try:
        logger.info(f"Getting alert: {alert_id}")
        
        alert = alert_manager.get_alert(alert_id)
        if not alert:
            raise HTTPException(status_code=404, detail="Alert not found")
        
        return alert
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get alert {alert_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get alert: {str(e)}")

@router.post("/{alert_id}/acknowledge", response_model=BaseResponse)
async def acknowledge_alert(alert_id: str):
    """Acknowledge an alert"""
    try:
        logger.info(f"Acknowledging alert: {alert_id}")
        
        success = alert_manager.acknowledge_alert(alert_id)
        if not success:
            raise HTTPException(status_code=404, detail="Alert not found")
        
        return BaseResponse(
            success=True,
            message=f"Alert {alert_id} acknowledged successfully"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to acknowledge alert {alert_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to acknowledge alert: {str(e)}")

@router.post("/{alert_id}/resolve", response_model=BaseResponse)
async def resolve_alert(alert_id: str):
    """Resolve an alert"""
    try:
        logger.info(f"Resolving alert: {alert_id}")
        
        success = alert_manager.resolve_alert(alert_id)
        if not success:
            raise HTTPException(status_code=404, detail="Alert not found")
        
        return BaseResponse(
            success=True,
            message=f"Alert {alert_id} resolved successfully"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to resolve alert {alert_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to resolve alert: {str(e)}")

@router.get("/stats/summary", response_model=Dict[str, Any])
async def get_alert_stats():
    """Get alert statistics"""
    try:
        logger.info("Getting alert statistics")
        
        stats = alert_manager.get_alert_stats()
        return stats
        
    except Exception as e:
        logger.error(f"Failed to get alert statistics: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get alert statistics: {str(e)}")

@router.post("/monitor/start", response_model=BaseResponse)
async def start_monitoring(
    background_tasks: BackgroundTasks,
    cpu_threshold: float = Query(80.0, description="CPU utilization threshold"),
    network_threshold: float = Query(1000000, description="Network usage threshold"),
    anomaly_threshold: float = Query(0.7, description="Anomaly detection threshold")
):
    """Start monitoring for alerts"""
    try:
        logger.info("Starting monitoring for alerts")
        
        # Update alert rules
        alert_manager.alert_rules.update({
            'cpu_threshold': cpu_threshold,
            'network_threshold': network_threshold,
            'anomaly_threshold': anomaly_threshold
        })
        
        # Start background monitoring task
        background_tasks.add_task(_monitor_resources, alert_manager)
        
        return BaseResponse(
            success=True,
            message="Monitoring started successfully"
        )
        
    except Exception as e:
        logger.error(f"Failed to start monitoring: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to start monitoring: {str(e)}")

async def _monitor_resources(alert_manager: AlertManager):
    """Background task to monitor resources and create alerts"""
    try:
        logger.info("Starting resource monitoring")
        
        # Get all EC2 instances
        instances = ec2_manager.list_instances()
        
        for instance in instances:
            if instance.state.value == "running":
                try:
                    # Check CPU utilization
                    cpu_values = ec2_manager.get_cpu_utilization(instance.instance_id, 1)
                    if cpu_values:
                        max_cpu = max(cpu_values)
                        alert_manager.check_cpu_alerts(instance.instance_id, max_cpu)
                    
                    # Check network usage
                    network_metrics = ec2_manager.get_network_metrics(instance.instance_id, 1)
                    if network_metrics.get('network_in'):
                        total_network = sum(network_metrics['network_in'])
                        alert_manager.check_network_alerts(instance.instance_id, total_network)
                    
                except Exception as e:
                    logger.warning(f"Failed to monitor instance {instance.instance_id}: {str(e)}")
        
        logger.info("Resource monitoring completed")
        
    except Exception as e:
        logger.error(f"Failed to monitor resources: {str(e)}")

@router.post("/cleanup", response_model=BaseResponse)
async def cleanup_old_alerts(
    days: int = Query(30, description="Number of days to keep resolved alerts", ge=1, le=365)
):
    """Clean up old resolved alerts"""
    try:
        logger.info(f"Cleaning up alerts older than {days} days")
        
        removed_count = alert_manager.cleanup_old_alerts(days)
        
        return BaseResponse(
            success=True,
            message=f"Cleaned up {removed_count} old alerts"
        )
        
    except Exception as e:
        logger.error(f"Failed to cleanup old alerts: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to cleanup old alerts: {str(e)}")

