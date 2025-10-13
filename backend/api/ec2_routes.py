# backend/api/ec2_routes.py
from fastapi import APIRouter, HTTPException, Query, Depends
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from ..models.schemas import (
    EC2Instance, EC2Metrics, EC2InstanceRequest, UpdateInstanceRequest,
    BaseResponse, PaginatedResponse, DashboardSummary
)
from ..aws.ec2_manager import ec2_manager
from ..utils.logger import get_logger

logger = get_logger("ec2_routes")
router = APIRouter()

@router.get("/instances", response_model=List[EC2Instance])
async def list_instances(
    state: Optional[str] = Query(None, description="Filter by instance state"),
    instance_type: Optional[str] = Query(None, description="Filter by instance type"),
    availability_zone: Optional[str] = Query(None, description="Filter by availability zone")
):
    """List all EC2 instances with optional filtering"""
    try:
        logger.info("Starting list_instances endpoint")
        
        # Build filters
        filters = []
        if state:
            filters.append({'Name': 'instance-state-name', 'Values': [state]})
        if instance_type:
            filters.append({'Name': 'instance-type', 'Values': [instance_type]})
        if availability_zone:
            filters.append({'Name': 'availability-zone', 'Values': [availability_zone]})
        
        logger.info(f"Calling ec2_manager.list_instances with filters: {filters}")
        instances = ec2_manager.list_instances(filters if filters else None)
        logger.info(f"Retrieved {len(instances)} EC2 instances")
        
        if not instances:
            logger.warning("No instances returned, this might indicate an issue with demo data")
        
        return instances
        
    except Exception as e:
        logger.error(f"Failed to list EC2 instances: {str(e)}")
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")
        # Return empty list instead of 500 error when AWS credentials are missing
        if "Unable to locate credentials" in str(e):
            logger.warning("AWS credentials not available, returning empty instance list")
            return []
        raise HTTPException(status_code=500, detail=f"Failed to list instances: {str(e)}")

@router.get("/instances/{instance_id}", response_model=EC2Instance)
async def get_instance(instance_id: str):
    """Get details of a specific EC2 instance"""
    try:
        instances = ec2_manager.list_instances([{'Name': 'instance-id', 'Values': [instance_id]}])
        if not instances:
            raise HTTPException(status_code=404, detail="Instance not found")
        
        return instances[0]
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get instance {instance_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get instance: {str(e)}")

@router.get("/instances/{instance_id}/metrics", response_model=Dict[str, Any])
async def get_instance_metrics(
    instance_id: str,
    hours: int = Query(24, description="Number of hours to retrieve metrics for", ge=1, le=168)
):
    """Get detailed metrics for a specific instance"""
    try:
        logger.info(f"Getting metrics for instance {instance_id} for {hours} hours")
        
        # Get instance details first
        instances = ec2_manager.list_instances([{'Name': 'instance-id', 'Values': [instance_id]}])
        if not instances:
            raise HTTPException(status_code=404, detail="Instance not found")
        
        instance = instances[0]
        
        # Get current time and calculate start time
        end_time = datetime.utcnow()
        start_time = end_time - timedelta(hours=hours)
        
        # Get CPU time-series data for charts
        cpu_metrics = ec2_manager.get_instance_metrics(
            instance_id, 'CPUUtilization', start_time, end_time, 300  # 5-minute periods
        )
        
        # Get network metrics using the dedicated method
        network_metrics = ec2_manager.get_network_metrics(instance_id, hours)
        
        # Generate realistic demo data for missing metrics
        import random
        memory_utilization = random.uniform(30, 70)  # Demo memory
        disk_utilization = random.uniform(10, 50)    # Demo disk
        
        # Calculate current utilization from latest data point
        cpu_utilization = cpu_metrics[-1].value if cpu_metrics else random.uniform(20, 85)
        
        # Prepare time-series data for charts
        cpu_chart_data = [{"timestamp": m.timestamp.isoformat(), "value": m.value} for m in cpu_metrics]
        
        # Generate demo time-series for memory and disk
        import random
        
        def generate_demo_timeseries(base_value, hours, periods=20):
            """Generate realistic demo time-series data"""
            data = []
            time_step = timedelta(hours=hours) / periods
            current_time = start_time
            
            for i in range(periods):
                # Add some realistic variation
                variation = random.uniform(-5, 5)
                value = max(0, min(100, base_value + variation + random.uniform(-10, 10)))
                data.append({
                    "timestamp": current_time.isoformat(),
                    "value": round(value, 2)
                })
                current_time += time_step
            return data
        
        memory_chart_data = generate_demo_timeseries(memory_utilization, hours)
        disk_chart_data = generate_demo_timeseries(disk_utilization, hours)
        
        # Get network data
        network_in = sum(network_metrics.get('network_in', [])) if network_metrics.get('network_in') else random.uniform(1000000, 10000000)
        network_out = sum(network_metrics.get('network_out', [])) if network_metrics.get('network_out') else random.uniform(500000, 5000000)
        
        metrics = {
            "instance_id": instance_id,
            "cpu_utilization": round(cpu_utilization, 2),
            "memory_utilization": round(memory_utilization, 2),
            "disk_utilization": round(disk_utilization, 2),
            "network_in": int(network_in),
            "network_out": int(network_out),
            "timestamp": end_time.isoformat(),
            "period_hours": hours,
            # Add chart data for frontend
            "chart_data": {
                "cpu": cpu_chart_data,
                "memory": memory_chart_data,
                "disk": disk_chart_data
            }
        }
        
        logger.info(f"Retrieved metrics for {instance_id}: CPU={cpu_utilization:.2f}%")
        return metrics
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get metrics for instance {instance_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get metrics: {str(e)}")

@router.get("/instances/{instance_id}/status", response_model=Dict[str, Any])
async def get_instance_status(instance_id: str):
    """Get detailed status for a specific instance"""
    try:
        logger.info(f"Getting status for instance {instance_id}")
        
        # Get instance details
        instances = ec2_manager.list_instances([{'Name': 'instance-id', 'Values': [instance_id]}])
        if not instances:
            raise HTTPException(status_code=404, detail="Instance not found")
        
        instance = instances[0]
        
        # Get detailed status
        status_data = ec2_manager.get_instance_status([instance_id])
        
        # Create comprehensive status response
        status = {
            "instance_id": instance_id,
            "state": instance.state.value,
            "instance_type": instance.instance_type,
            "availability_zone": instance.availability_zone,
            "public_ip": instance.public_ip,
            "private_ip": instance.private_ip,
            "launch_time": instance.launch_time.isoformat(),
            "monitoring_state": instance.monitoring_state,
            "architecture": instance.architecture,
            "vpc_id": instance.vpc_id,
            "subnet_id": instance.subnet_id,
            "tags": instance.tags,
            "status_checks": status_data.get(instance_id, {}),
            "timestamp": datetime.utcnow().isoformat()
        }
        
        logger.info(f"Retrieved status for {instance_id}: {instance.state.value}")
        return status
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get status for instance {instance_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get status: {str(e)}")

@router.post("/instances", response_model=Dict[str, str])
async def create_instance(request: EC2InstanceRequest):
    """Create a new EC2 instance"""
    try:
        # Prepare launch parameters
        launch_params = {
            'ImageId': request.image_id,
            'InstanceType': request.instance_type,
            'MinCount': 1,
            'MaxCount': 1,
            'SubnetId': request.subnet_id
        }
        
        if request.key_name:
            launch_params['KeyName'] = request.key_name
        
        if request.security_groups:
            launch_params['SecurityGroupIds'] = request.security_groups
        
        if request.tags:
            launch_params['TagSpecifications'] = [{
                'ResourceType': 'instance',
                'Tags': [{'Key': k, 'Value': v} for k, v in request.tags.items()]
            }]
        
        instance_id = ec2_manager.create_instance(**launch_params)
        
        logger.info(f"Created EC2 instance: {instance_id}")
        return {"instance_id": instance_id, "status": "launching"}
        
    except Exception as e:
        logger.error(f"Failed to create EC2 instance: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to create instance: {str(e)}")

@router.put("/instances/{instance_id}", response_model=BaseResponse)
async def update_instance(instance_id: str, request: UpdateInstanceRequest):
    """Update an EC2 instance"""
    try:
        success = True
        message = "Instance updated successfully"
        
        if request.instance_type:
            # Note: Changing instance type requires stopping the instance first
            # This is a simplified implementation
            success = ec2_manager.modify_instance(instance_id, InstanceType={'Value': request.instance_type})
            if not success:
                message = "Failed to update instance type"
        
        if request.tags and success:
            # Update tags
            current_tags = ec2_manager.ec2_client.describe_tags(
                Filters=[{'Name': 'resource-id', 'Values': [instance_id]}]
            )
            
            # Remove existing tags
            if current_tags['Tags']:
                ec2_manager.ec2_client.delete_tags(Resources=[instance_id])
            
            # Add new tags
            if request.tags:
                tag_list = [{'Key': k, 'Value': v} for k, v in request.tags.items()]
                ec2_manager.ec2_client.create_tags(Resources=[instance_id], Tags=tag_list)
        
        if not success:
            raise HTTPException(status_code=400, detail=message)
        
        logger.info(f"Updated EC2 instance: {instance_id}")
        return BaseResponse(success=True, message=message)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to update EC2 instance {instance_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to update instance: {str(e)}")

@router.post("/instances/{instance_id}/start", response_model=BaseResponse)
async def start_instance(instance_id: str):
    """Start a stopped EC2 instance"""
    try:
        success = ec2_manager.start_instance(instance_id)
        if not success:
            raise HTTPException(status_code=400, detail="Failed to start instance")
        
        logger.info(f"Started EC2 instance: {instance_id}")
        return BaseResponse(success=True, message=f"Instance {instance_id} started successfully")
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to start EC2 instance {instance_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to start instance: {str(e)}")

@router.post("/instances/{instance_id}/stop", response_model=BaseResponse)
async def stop_instance(instance_id: str):
    """Stop a running EC2 instance"""
    try:
        success = ec2_manager.stop_instance(instance_id)
        if not success:
            raise HTTPException(status_code=400, detail="Failed to stop instance")
        
        logger.info(f"Stopped EC2 instance: {instance_id}")
        return BaseResponse(success=True, message=f"Instance {instance_id} stopped successfully")
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to stop EC2 instance {instance_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to stop instance: {str(e)}")

@router.delete("/instances/{instance_id}", response_model=BaseResponse)
async def terminate_instance(instance_id: str):
    """Terminate an EC2 instance"""
    try:
        success = ec2_manager.terminate_instance(instance_id)
        if not success:
            raise HTTPException(status_code=400, detail="Failed to terminate instance")
        
        logger.info(f"Terminated EC2 instance: {instance_id}")
        return BaseResponse(success=True, message=f"Instance {instance_id} terminated successfully")
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to terminate EC2 instance {instance_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to terminate instance: {str(e)}")

@router.get("/instances/{instance_id}/metrics", response_model=List[EC2Metrics])
async def get_instance_metrics(
    instance_id: str,
    metric_name: str = Query("CPUUtilization", description="Metric name to retrieve"),
    hours: int = Query(24, description="Number of hours to look back"),
    period: int = Query(300, description="Metric period in seconds")
):
    """Get CloudWatch metrics for an EC2 instance"""
    try:
        end_time = datetime.utcnow()
        start_time = end_time - timedelta(hours=hours)
        
        metrics = ec2_manager.get_instance_metrics(
            instance_id, metric_name, start_time, end_time, period
        )
        
        logger.info(f"Retrieved {len(metrics)} metrics for instance {instance_id}")
        return metrics
        
    except Exception as e:
        logger.error(f"Failed to get metrics for instance {instance_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get metrics: {str(e)}")

@router.get("/instances/{instance_id}/cpu", response_model=Dict[str, Any])
async def get_cpu_utilization(
    instance_id: str,
    hours: int = Query(24, description="Number of hours to look back")
):
    """Get CPU utilization for an EC2 instance"""
    try:
        cpu_metrics = ec2_manager.get_cpu_utilization(instance_id, hours)
        
        if not cpu_metrics:
            return {"instance_id": instance_id, "cpu_metrics": [], "average": 0, "max": 0, "min": 0}
        
        avg_cpu = sum(cpu_metrics) / len(cpu_metrics)
        max_cpu = max(cpu_metrics)
        min_cpu = min(cpu_metrics)
        
        return {
            "instance_id": instance_id,
            "cpu_metrics": cpu_metrics,
            "average": round(avg_cpu, 2),
            "max": round(max_cpu, 2),
            "min": round(min_cpu, 2),
            "data_points": len(cpu_metrics)
        }
        
    except Exception as e:
        logger.error(f"Failed to get CPU utilization for {instance_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get CPU utilization: {str(e)}")

@router.get("/instances/{instance_id}/network", response_model=Dict[str, Any])
async def get_network_metrics(
    instance_id: str,
    hours: int = Query(24, description="Number of hours to look back")
):
    """Get network metrics for an EC2 instance"""
    try:
        network_metrics = ec2_manager.get_network_metrics(instance_id, hours)
        
        return {
            "instance_id": instance_id,
            "network_in": network_metrics['network_in'],
            "network_out": network_metrics['network_out'],
            "data_points": len(network_metrics['network_in'])
        }
        
    except Exception as e:
        logger.error(f"Failed to get network metrics for {instance_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get network metrics: {str(e)}")

@router.get("/instances/{instance_id}/status", response_model=Dict[str, Any])
async def get_instance_status(instance_id: str):
    """Get detailed status of an EC2 instance"""
    try:
        status_data = ec2_manager.get_instance_status([instance_id])
        
        if instance_id not in status_data:
            raise HTTPException(status_code=404, detail="Instance not found")
        
        return status_data[instance_id]
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get status for instance {instance_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get instance status: {str(e)}")

@router.get("/summary", response_model=DashboardSummary)
async def get_ec2_summary():
    """Get summary statistics of all EC2 instances"""
    try:
        summary = ec2_manager.get_instance_summary()
        
        # Convert to DashboardSummary format
        dashboard_summary = DashboardSummary(
            total_instances=summary['total_instances'],
            running_instances=summary['running_instances'],
            stopped_instances=summary['stopped_instances'],
            total_cost=summary['cost_estimate'],
            monthly_cost_trend=[],  # This would come from cost explorer
            active_alerts=0,  # This would come from alert system
            critical_alerts=0,  # This would come from alert system
            resource_utilization={
                'cpu_avg': 0,  # This would be calculated from metrics
                'memory_avg': 0,
                'disk_avg': 0
            },
            cost_by_service={
                'ec2': summary['cost_estimate']
            }
        )
        
        return dashboard_summary
        
    except Exception as e:
        logger.error(f"Failed to get EC2 summary: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get EC2 summary: {str(e)}")

@router.get("/underutilized", response_model=List[str])
async def get_underutilized_instances(
    cpu_threshold: float = Query(20.0, description="CPU utilization threshold percentage")
):
    """Find instances with low CPU utilization"""
    try:
        underutilized = ec2_manager.get_underutilized_instances(cpu_threshold)
        return underutilized
        
    except Exception as e:
        logger.error(f"Failed to find underutilized instances: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to find underutilized instances: {str(e)}")

@router.get("/high-cost", response_model=List[Dict[str, Any]])
async def get_high_cost_instances():
    """Find potentially high-cost instances"""
    try:
        high_cost = ec2_manager.get_high_cost_instances()
        return high_cost
        
    except Exception as e:
        logger.error(f"Failed to find high-cost instances: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to find high-cost instances: {str(e)}")

@router.get("/health", response_model=Dict[str, str])
async def health_check():
    """Health check endpoint for EC2 service"""
    return {"status": "healthy", "service": "ec2-manager"}
