# backend/api/azure_monitor_routes.py
"""
Azure Monitor API Routes
Provides monitoring, alerts, and metrics endpoints for Azure resources
"""
from fastapi import APIRouter, HTTPException, Query
from typing import List, Dict, Any, Optional
from datetime import datetime

from ..azure.monitor_client import azure_monitor_client
from ..utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/azure/monitor", tags=["Azure Monitor"])

@router.get("/vm-cpu/{resource_group}/{vm_name}", response_model=List[Dict[str, Any]])
async def get_vm_cpu_metrics(
    resource_group: str,
    vm_name: str,
    hours: int = Query(1, description="Number of hours of data to retrieve", ge=1, le=24)
):
    """
    Get CPU utilization metrics for an Azure VM
    Similar to AWS CloudWatch EC2 CPU metrics
    """
    try:
        logger.info(f"Fetching CPU metrics for Azure VM: {resource_group}/{vm_name}")
        
        cpu_data = azure_monitor_client.get_vm_cpu_utilization(resource_group, vm_name, hours)
        
        return cpu_data
        
    except Exception as e:
        logger.error(f"Failed to get Azure VM CPU metrics: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve CPU metrics: {str(e)}")

@router.get("/vm-memory/{resource_group}/{vm_name}", response_model=List[Dict[str, Any]])
async def get_vm_memory_metrics(
    resource_group: str,
    vm_name: str,
    hours: int = Query(1, description="Number of hours of data to retrieve", ge=1, le=24)
):
    """
    Get memory utilization metrics for an Azure VM
    """
    try:
        logger.info(f"Fetching memory metrics for Azure VM: {resource_group}/{vm_name}")
        
        memory_data = azure_monitor_client.get_vm_memory_utilization(resource_group, vm_name, hours)
        
        return memory_data
        
    except Exception as e:
        logger.error(f"Failed to get Azure VM memory metrics: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve memory metrics: {str(e)}")

@router.get("/vm-network/{resource_group}/{vm_name}", response_model=Dict[str, List[Dict[str, Any]]])
async def get_vm_network_metrics(
    resource_group: str,
    vm_name: str,
    hours: int = Query(1, description="Number of hours of data to retrieve", ge=1, le=24)
):
    """
    Get network in/out metrics for an Azure VM
    """
    try:
        logger.info(f"Fetching network metrics for Azure VM: {resource_group}/{vm_name}")
        
        network_data = azure_monitor_client.get_vm_network_metrics(resource_group, vm_name, hours)
        
        return network_data
        
    except Exception as e:
        logger.error(f"Failed to get Azure VM network metrics: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve network metrics: {str(e)}")

@router.get("/vm-overview/{resource_group}/{vm_name}", response_model=Dict[str, Any])
async def get_vm_metrics_overview(
    resource_group: str,
    vm_name: str,
    hours: int = Query(1, description="Number of hours of data to retrieve", ge=1, le=6)
):
    """
    Get comprehensive metrics overview for an Azure VM
    Combines CPU, memory, and network metrics in one call
    """
    try:
        logger.info(f"Fetching metrics overview for Azure VM: {resource_group}/{vm_name}")
        
        # Get all metrics in parallel (in real implementation)
        cpu_data = azure_monitor_client.get_vm_cpu_utilization(resource_group, vm_name, hours)
        memory_data = azure_monitor_client.get_vm_memory_utilization(resource_group, vm_name, hours)
        network_data = azure_monitor_client.get_vm_network_metrics(resource_group, vm_name, hours)
        
        # Calculate summary statistics
        cpu_values = [point['Average'] for point in cpu_data if 'Average' in point]
        memory_values = [point['Average'] for point in memory_data if 'Average' in point]
        
        cpu_stats = {
            "current": cpu_values[-1] if cpu_values else 0,
            "average": round(sum(cpu_values) / len(cpu_values), 2) if cpu_values else 0,
            "max": max(cpu_values) if cpu_values else 0,
            "min": min(cpu_values) if cpu_values else 0
        }
        
        memory_stats = {
            "current": memory_values[-1] if memory_values else 0,
            "average": round(sum(memory_values) / len(memory_values), 2) if memory_values else 0,
            "max": max(memory_values) if memory_values else 0,
            "min": min(memory_values) if memory_values else 0
        }
        
        # Calculate network totals
        network_in_total = sum(point['Total'] for point in network_data.get('NetworkIn', []) if 'Total' in point)
        network_out_total = sum(point['Total'] for point in network_data.get('NetworkOut', []) if 'Total' in point)
        
        return {
            "vm_name": vm_name,
            "resource_group": resource_group,
            "time_range": f"{hours} hour(s)",
            "metrics": {
                "cpu": {
                    "stats": cpu_stats,
                    "unit": "Percent",
                    "data_points": len(cpu_data)
                },
                "memory": {
                    "stats": memory_stats, 
                    "unit": "Percent",
                    "data_points": len(memory_data)
                },
                "network": {
                    "network_in_total": network_in_total,
                    "network_out_total": network_out_total,
                    "unit": "Bytes",
                    "data_points": len(network_data.get('NetworkIn', []))
                }
            },
            "data": {
                "cpu": cpu_data,
                "memory": memory_data,
                "network": network_data
            },
            "generated_at": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Failed to get Azure VM metrics overview: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve VM metrics overview: {str(e)}")

@router.get("/alerts", response_model=List[Dict[str, Any]])
async def list_metric_alerts(resource_group: Optional[str] = Query(None, description="Filter by resource group")):
    """
    List Azure Monitor metric alerts
    Similar to AWS CloudWatch alarms
    """
    try:
        logger.info(f"Fetching Azure Monitor alerts{f' for resource group: {resource_group}' if resource_group else ''}")
        
        alerts = azure_monitor_client.list_metric_alerts(resource_group)
        
        return [
            {
                "alert_id": alert.alert_id,
                "name": alert.name,
                "description": alert.description,
                "severity": alert.severity,
                "state": alert.state,
                "target_resource": alert.target_resource,
                "condition": alert.condition,
                "threshold": alert.threshold,
                "enabled": alert.enabled,
                "created_time": alert.created_time.isoformat() if alert.created_time else None,
                "last_updated": alert.last_updated.isoformat() if alert.last_updated else None
            }
            for alert in alerts
        ]
        
    except Exception as e:
        logger.error(f"Failed to list Azure Monitor alerts: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve alerts: {str(e)}")

@router.post("/alerts/cpu", response_model=Dict[str, Any])
async def create_cpu_alert(
    resource_group: str = Query(..., description="Resource group containing the VM"),
    vm_name: str = Query(..., description="Name of the VM to monitor"),
    threshold: float = Query(80.0, description="CPU percentage threshold", ge=0, le=100)
):
    """
    Create a CPU utilization alert for an Azure VM
    """
    try:
        logger.info(f"Creating CPU alert for VM: {resource_group}/{vm_name} with threshold {threshold}%")
        
        success = azure_monitor_client.create_cpu_alert(resource_group, vm_name, threshold)
        
        if success:
            return {
                "success": True,
                "message": f"CPU alert created for {vm_name}",
                "alert_name": f"cpu-alert-{vm_name}",
                "threshold": threshold,
                "resource_group": resource_group,
                "vm_name": vm_name,
                "created_at": datetime.now().isoformat()
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to create CPU alert")
        
    except Exception as e:
        logger.error(f"Failed to create Azure CPU alert: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to create CPU alert: {str(e)}")

@router.get("/activity-logs", response_model=List[Dict[str, Any]])
async def get_activity_logs(
    resource_group: Optional[str] = Query(None, description="Filter by resource group"),
    hours: int = Query(24, description="Number of hours of logs to retrieve", ge=1, le=168)
):
    """
    Get Azure activity logs (similar to AWS CloudTrail)
    """
    try:
        logger.info(f"Fetching Azure activity logs for {hours} hours{f' in resource group: {resource_group}' if resource_group else ''}")
        
        logs = azure_monitor_client.get_activity_logs(resource_group, hours)
        
        return logs
        
    except Exception as e:
        logger.error(f"Failed to get Azure activity logs: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve activity logs: {str(e)}")

@router.get("/metrics-summary", response_model=Dict[str, Any])
async def get_metrics_summary():
    """
    Get a summary of Azure Monitor metrics and alerts
    """
    try:
        logger.info("Fetching Azure Monitor summary")
        
        # Get alerts summary
        alerts = azure_monitor_client.list_metric_alerts()
        enabled_alerts = [alert for alert in alerts if alert.enabled]
        critical_alerts = [alert for alert in alerts if alert.severity in ["0", "1", "2"]]
        
        # Get recent activity
        recent_logs = azure_monitor_client.get_activity_logs(hours=1)
        
        return {
            "alerts": {
                "total": len(alerts),
                "enabled": len(enabled_alerts),
                "critical": len(critical_alerts),
                "recent_activities": len(recent_logs)
            },
            "services": {
                "monitor_status": "operational",
                "demo_mode": not azure_monitor_client.monitor_client,
                "features_available": [
                    "VM Metrics (CPU, Memory, Network)",
                    "Metric Alerts",
                    "Activity Logs",
                    "Performance Monitoring"
                ]
            },
            "last_updated": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Failed to get Azure Monitor summary: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve monitor summary: {str(e)}")

@router.get("/performance-dashboard", response_model=Dict[str, Any])
async def get_performance_dashboard():
    """
    Get Azure performance dashboard data
    Aggregated view of key metrics across resources
    """
    try:
        logger.info("Fetching Azure performance dashboard data")
        
        # In a real implementation, this would aggregate data across multiple VMs/resources
        # For demo, we'll show sample performance data
        
        dashboard_data = {
            "overview": {
                "monitored_resources": 5,
                "active_alerts": 2,
                "healthy_resources": 4,
                "warning_resources": 1,
                "critical_resources": 0
            },
            "top_cpu_consumers": [
                {"resource": "demo-web-vm-01", "cpu_avg": 78.5},
                {"resource": "demo-db-vm-01", "cpu_avg": 65.2},
                {"resource": "demo-app-vm-02", "cpu_avg": 45.8}
            ],
            "top_memory_consumers": [
                {"resource": "demo-db-vm-01", "memory_avg": 82.3},
                {"resource": "demo-web-vm-01", "memory_avg": 67.1},
                {"resource": "demo-cache-vm-01", "memory_avg": 58.9}
            ],
            "network_activity": {
                "total_ingress_gb": 156.7,
                "total_egress_gb": 89.4,
                "peak_bandwidth_mbps": 450.2
            },
            "recent_events": len(azure_monitor_client.get_activity_logs(hours=24)),
            "generated_at": datetime.now().isoformat()
        }
        
        return dashboard_data
        
    except Exception as e:
        logger.error(f"Failed to get Azure performance dashboard: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve performance dashboard: {str(e)}")

# Health check endpoint
@router.get("/health")
async def health_check():
    """Health check for Azure Monitor integration"""
    try:
        # Test if Azure Monitor client is working
        alerts = azure_monitor_client.list_metric_alerts()
        
        return {
            "status": "healthy",
            "service": "Azure Monitor",
            "timestamp": datetime.now().isoformat(),
            "demo_mode": not azure_monitor_client.monitor_client,
            "alerts_count": len(alerts)
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "service": "Azure Monitor", 
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }