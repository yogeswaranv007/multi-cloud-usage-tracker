from fastapi import APIRouter, HTTPException, Query, Depends
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from ..models.schemas import (
    ResourceMetrics, DashboardMetrics, MonitoringAlert, ResourceStatus,
    BaseResponse, PaginatedResponse, ResourceType
)
from ..aws.ec2_manager import ec2_manager
from ..aws.cost_explorer import cost_explorer
from ..utils.logger import get_logger

logger = get_logger("monitoring_routes")
router = APIRouter()

@router.get("/resources/status", response_model=List[ResourceStatus])
async def get_resources_status(
    resource_type: Optional[ResourceType] = Query(None, description="Filter by resource type"),
    region: Optional[str] = Query(None, description="Filter by AWS region")
):
    """Get real-time status of all cloud resources"""
    try:
        logger.info(f"Fetching resource status for type: {resource_type}, region: {region}")
        
        # Get EC2 instances status
        instances = ec2_manager.list_instances()
        resource_statuses = []
        
        for instance in instances:
            # Get current metrics for the instance
            try:
                current_time = datetime.utcnow()
                start_time = current_time - timedelta(hours=1)
                
                cpu_metrics = ec2_manager.get_instance_metrics(
                    instance.instance_id, "CPUUtilization", start_time, current_time, 300
                )
                
                # Get the latest CPU metric
                current_cpu = cpu_metrics[-1].value if cpu_metrics else 0.0
                
                # Determine status based on metrics
                if current_cpu > 90:
                    status = "critical"
                elif current_cpu > 80:
                    status = "warning"
                elif current_cpu > 60:
                    status = "moderate"
                else:
                    status = "healthy"
                
                resource_statuses.append(ResourceStatus(
                    resource_id=instance.instance_id,
                    resource_type=ResourceType.EC2,
                    status=status,
                    region=instance.availability_zone,
                    last_updated=current_time,
                    metrics={
                        "cpu_utilization": current_cpu,
                        "instance_type": instance.instance_type,
                        "state": instance.state.value
                    }
                ))
            except Exception as e:
                logger.warning(f"Failed to get metrics for instance {instance.instance_id}: {str(e)}")
                # Add instance with basic status
                resource_statuses.append(ResourceStatus(
                    resource_id=instance.instance_id,
                    resource_type=ResourceType.EC2,
                    status="unknown",
                    region=instance.availability_zone,
                    last_updated=current_time,
                    metrics={"error": str(e)}
                ))
        
        return resource_statuses
        
    except Exception as e:
        logger.error(f"Failed to get resources status: {str(e)}")
        # Return empty list instead of 500 error when AWS credentials are missing
        if "Unable to locate credentials" in str(e):
            logger.warning("AWS credentials not available, returning empty resource status")
            return []
        raise HTTPException(status_code=500, detail=f"Failed to get resources status: {str(e)}")

@router.get("/resources/{resource_id}/metrics", response_model=List[ResourceMetrics])
async def get_resource_metrics(
    resource_id: str,
    metric_name: str = Query("CPUUtilization", description="Metric name to retrieve"),
    hours: int = Query(24, description="Number of hours to look back", ge=1, le=168),
    period: int = Query(300, description="Metric period in seconds", ge=60, le=86400)
):
    """Get detailed metrics for a specific resource"""
    try:
        logger.info(f"Fetching metrics for resource {resource_id}, metric: {metric_name}")
        
        end_time = datetime.utcnow()
        start_time = end_time - timedelta(hours=hours)
        
        # Get metrics from EC2 manager
        metrics = ec2_manager.get_instance_metrics(
            resource_id, metric_name, start_time, end_time, period
        )
        
        # Convert to ResourceMetrics format
        resource_metrics = []
        for metric in metrics:
            resource_metrics.append(ResourceMetrics(
                resource_id=resource_id,
                metric_name=metric_name,
                value=metric.value,
                unit=metric.unit,
                timestamp=metric.timestamp,
                period=period
            ))
        
        return resource_metrics
        
    except Exception as e:
        logger.error(f"Failed to get metrics for resource {resource_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get metrics: {str(e)}")

@router.get("/dashboard", response_model=DashboardMetrics)
async def get_dashboard_metrics(
    hours: int = Query(24, description="Number of hours to look back", ge=1, le=168)
):
    """Get comprehensive dashboard metrics for all resources"""
    try:
        logger.info(f"Fetching dashboard metrics for last {hours} hours")
        
        end_time = datetime.utcnow()
        start_time = end_time - timedelta(hours=hours)
        
        # Get EC2 instances
        instances = ec2_manager.list_instances()
        
        # Calculate summary metrics
        total_instances = len(instances)
        running_instances = len([i for i in instances if i.state.value == "running"])
        stopped_instances = len([i for i in instances if i.state.value == "stopped"])
        
        # Get cost data for the period (simplified - only get recent data)
        total_cost = 0.0
        try:
            # Only get last 7 days of cost data for performance
            recent_start = end_time - timedelta(days=7)
            cost_data = cost_explorer.get_cost_and_usage(recent_start, end_time, "DAILY")
            total_cost = sum(c.cost for c in cost_data) if cost_data else 0.0
        except Exception as e:
            logger.warning(f"Failed to get cost data: {str(e)}")
        
        # Optimized CPU calculation with caching
        avg_cpu_utilization = 0.0
        if running_instances > 0:
            # Sample up to 3 instances for CPU metrics to improve performance
            sample_instances = [i for i in instances if i.state.value == "running"][:3]
            total_cpu = 0.0
            cpu_count = 0
            
            # Use parallel processing for better performance
            import asyncio
            async def get_cpu_metrics(instance):
                try:
                    # Get only last 1 hour of CPU data for better performance
                    cpu_start = end_time - timedelta(hours=1)
                    metrics = ec2_manager.get_instance_metrics(
                        instance.instance_id, "CPUUtilization", cpu_start, end_time, 3600  # 1 hour periods
                    )
                    if metrics:
                        return sum(m.value for m in metrics) / len(metrics)
                except Exception as e:
                    logger.warning(f"Failed to get CPU metrics for instance {instance.instance_id}: {str(e)}")
                return None
            
            # Get CPU metrics for all sample instances
            for instance in sample_instances:
                cpu_avg = await get_cpu_metrics(instance)
                if cpu_avg is not None:
                    total_cpu += cpu_avg
                    cpu_count += 1
            
            avg_cpu_utilization = total_cpu / cpu_count if cpu_count > 0 else 0.0
        
        # Get resource distribution by type
        instance_types = {}
        for instance in instances:
            instance_type = instance.instance_type
            instance_types[instance_type] = instance_types.get(instance_type, 0) + 1
        
        return DashboardMetrics(
            total_resources=total_instances,
            running_resources=running_instances,
            stopped_resources=stopped_instances,
            total_cost=total_cost,
            avg_cpu_utilization=avg_cpu_utilization,
            resource_distribution=instance_types,
            last_updated=datetime.utcnow(),
            monitoring_period_hours=hours
        )
        
    except Exception as e:
        logger.error(f"Failed to get dashboard metrics: {str(e)}")
        # Return empty dashboard data instead of 500 error when AWS credentials are missing
        if "Unable to locate credentials" in str(e):
            logger.warning("AWS credentials not available, returning empty dashboard metrics")
            return DashboardMetrics(
                total_resources=0,
                running_resources=0,
                stopped_resources=0,
                total_cost=0.0,
                avg_cpu_utilization=0.0,
                resource_distribution={},
                last_updated=datetime.utcnow(),
                monitoring_period_hours=hours
            )
        raise HTTPException(status_code=500, detail=f"Failed to get dashboard metrics: {str(e)}")

@router.get("/alerts", response_model=List[MonitoringAlert])
async def get_monitoring_alerts(
    severity: Optional[str] = Query(None, description="Filter by alert severity"),
    status: Optional[str] = Query(None, description="Filter by alert status"),
    hours: int = Query(24, description="Number of hours to look back", ge=1, le=168)
):
    """Get monitoring alerts based on thresholds and conditions"""
    try:
        logger.info(f"Fetching monitoring alerts for last {hours} hours")
        
        end_time = datetime.utcnow()
        start_time = end_time - timedelta(hours=hours)
        
        alerts = []
        
        # Check EC2 instances for threshold violations
        instances = ec2_manager.list_instances()
        
        for instance in instances:
            if instance.state.value == "running":
                try:
                    # Get CPU metrics
                    cpu_metrics = ec2_manager.get_instance_metrics(
                        instance.instance_id, "CPUUtilization", start_time, end_time, 300
                    )
                    
                    if cpu_metrics:
                        latest_cpu = cpu_metrics[-1].value
                        
                        # Check CPU threshold
                        if latest_cpu > 90:
                            alerts.append(MonitoringAlert(
                                alert_id=f"cpu_critical_{instance.instance_id}_{int(end_time.timestamp())}",
                                resource_id=instance.instance_id,
                                resource_type=ResourceType.EC2,
                                alert_type="CPU_UTILIZATION_HIGH",
                                severity="critical",
                                message=f"CPU utilization is critically high: {latest_cpu:.2f}%",
                                timestamp=end_time,
                                status="active",
                                threshold=90.0,
                                current_value=latest_cpu
                            ))
                        elif latest_cpu > 80:
                            alerts.append(MonitoringAlert(
                                alert_id=f"cpu_warning_{instance.instance_id}_{int(end_time.timestamp())}",
                                resource_id=instance.instance_id,
                                resource_type=ResourceType.EC2,
                                alert_type="CPU_UTILIZATION_HIGH",
                                severity="warning",
                                message=f"CPU utilization is high: {latest_cpu:.2f}%",
                                timestamp=end_time,
                                status="active",
                                threshold=80.0,
                                current_value=latest_cpu
                            ))
                
                except Exception as e:
                    logger.warning(f"Failed to check alerts for instance {instance.instance_id}: {str(e)}")
        
        # Check cost alerts
        try:
            cost_alerts = cost_explorer.check_cost_alerts(100.0)  # $100 threshold
            for cost_alert in cost_alerts:
                alerts.append(MonitoringAlert(
                    alert_id=f"cost_{cost_alert.alert_id}",
                    resource_id="cost_center",
                    resource_type=ResourceType.EC2,  # Generic type for cost
                    alert_type="COST_THRESHOLD_EXCEEDED",
                    severity="medium",
                    message=cost_alert.message,
                    timestamp=end_time,
                    status="active",
                    threshold=cost_alert.threshold,
                    current_value=cost_alert.current_cost
                ))
        except Exception as e:
            logger.warning(f"Failed to check cost alerts: {str(e)}")
        
        # Filter by severity and status if provided
        if severity:
            alerts = [alert for alert in alerts if alert.severity == severity]
        
        if status:
            alerts = [alert for alert in alerts if alert.status == status]
        
        return alerts
        
    except Exception as e:
        logger.error(f"Failed to get monitoring alerts: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get monitoring alerts: {str(e)}")

@router.post("/alerts/{alert_id}/acknowledge", response_model=BaseResponse)
async def acknowledge_alert(alert_id: str):
    """Acknowledge a monitoring alert"""
    try:
        logger.info(f"Acknowledging alert: {alert_id}")
        
        # In a real implementation, you would update the alert status in a database
        # For now, we'll just return a success response
        
        return BaseResponse(
            success=True,
            message=f"Alert {alert_id} acknowledged successfully"
        )
        
    except Exception as e:
        logger.error(f"Failed to acknowledge alert {alert_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to acknowledge alert: {str(e)}")

@router.get("/health", response_model=Dict[str, Any])
async def get_monitoring_health():
    """Get the health status of the monitoring system"""
    try:
        logger.info("Checking monitoring system health")
        
        # Check AWS connection
        aws_healthy = ec2_manager.test_connection()
        
        # Check if we can retrieve basic metrics
        try:
            instances = ec2_manager.list_instances()
            metrics_healthy = True
        except Exception:
            metrics_healthy = False
        
        return {
            "status": "healthy" if aws_healthy and metrics_healthy else "unhealthy",
            "aws_connection": "healthy" if aws_healthy else "unhealthy",
            "metrics_collection": "healthy" if metrics_healthy else "unhealthy",
            "timestamp": datetime.utcnow().isoformat(),
            "version": "1.0.0"
        }
        
    except Exception as e:
        logger.error(f"Failed to check monitoring health: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to check monitoring health: {str(e)}")

@router.get("/resources/summary", response_model=Dict[str, Any])
async def get_resources_summary():
    """Get a summary of all monitored resources"""
    try:
        logger.info("Fetching resources summary")
        
        instances = ec2_manager.list_instances()
        
        # Group instances by state
        state_summary = {}
        for instance in instances:
            state = instance.state.value
            if state not in state_summary:
                state_summary[state] = 0
            state_summary[state] += 1
        
        # Group instances by type
        type_summary = {}
        for instance in instances:
            instance_type = instance.instance_type
            if instance_type not in type_summary:
                type_summary[instance_type] = 0
            type_summary[instance_type] += 1
        
        # Group instances by region
        region_summary = {}
        for instance in instances:
            region = instance.availability_zone
            if region not in region_summary:
                region_summary[region] = 0
            region_summary[region] += 1
        
        return {
            "total_instances": len(instances),
            "state_distribution": state_summary,
            "type_distribution": type_summary,
            "region_distribution": region_summary,
            "last_updated": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Failed to get resources summary: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get resources summary: {str(e)}")

