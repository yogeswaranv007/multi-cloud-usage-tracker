# backend/api/multi_cloud_routes.py
"""
Multi-Cloud API Routes
Provides unified endpoints that work across AWS and Azure providers
"""
from fastapi import APIRouter, HTTPException, Query
from typing import List, Dict, Any, Optional
from datetime import datetime

from ..utils.cloud_provider_factory import cloud_factory, CloudProvider
from ..utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/multi-cloud", tags=["Multi-Cloud Management"])

@router.get("/providers", response_model=Dict[str, Any])
async def get_available_providers():
    """
    Get list of available cloud providers and their status
    """
    try:
        logger.info("Fetching available cloud providers")
        
        health_status = cloud_factory.get_multi_cloud_health_status()
        available_providers = cloud_factory.get_available_providers()
        
        return {
            "available_providers": [provider.value for provider in available_providers],
            "health_status": health_status,
            "primary_provider": cloud_factory.get_primary_provider().get_provider_name() if cloud_factory.get_primary_provider() else None,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Failed to get available providers: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve providers: {str(e)}")

@router.get("/compute-resources", response_model=List[Dict[str, Any]])
async def list_all_compute_resources():
    """
    List compute resources from all available cloud providers
    Combines AWS EC2 instances and Azure VMs
    """
    try:
        logger.info("Fetching compute resources from all cloud providers")
        
        resources = cloud_factory.list_all_compute_resources()
        
        # Add summary information
        provider_counts = {}
        for resource in resources:
            provider = resource.get("provider", "unknown")
            provider_counts[provider] = provider_counts.get(provider, 0) + 1
        
        return resources
        
    except Exception as e:
        logger.error(f"Failed to list multi-cloud compute resources: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve compute resources: {str(e)}")

@router.get("/compute-summary", response_model=Dict[str, Any])
async def get_compute_resources_summary():
    """
    Get summary of compute resources across all providers
    """
    try:
        logger.info("Fetching compute resources summary")
        
        resources = cloud_factory.list_all_compute_resources()
        
        # Calculate summary statistics
        summary = {
            "total_resources": len(resources),
            "by_provider": {},
            "by_state": {},
            "by_type": {},
            "by_region": {}
        }
        
        for resource in resources:
            provider = resource.get("provider", "unknown")
            state = resource.get("state", "unknown")
            resource_type = resource.get("type", "unknown")
            region = resource.get("region", "unknown")
            
            # Count by provider
            summary["by_provider"][provider] = summary["by_provider"].get(provider, 0) + 1
            
            # Count by state
            summary["by_state"][state] = summary["by_state"].get(state, 0) + 1
            
            # Count by type
            summary["by_type"][resource_type] = summary["by_type"].get(resource_type, 0) + 1
            
            # Count by region
            summary["by_region"][region] = summary["by_region"].get(region, 0) + 1
        
        summary["generated_at"] = datetime.now().isoformat()
        
        return summary
        
    except Exception as e:
        logger.error(f"Failed to get compute summary: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve compute summary: {str(e)}")

@router.get("/costs-summary", response_model=Dict[str, Any])
async def get_multi_cloud_costs_summary(days: int = Query(30, description="Number of days for cost analysis", ge=1, le=90)):
    """
    Get cost summary across all cloud providers
    Combines AWS and Azure cost data
    """
    try:
        logger.info(f"Fetching multi-cloud cost summary for {days} days")
        
        cost_summary = cloud_factory.get_multi_cloud_cost_summary(days)
        
        # Add additional analysis
        if cost_summary["total_cost"] > 0:
            for provider, provider_data in cost_summary["providers"].items():
                if provider_data.get("total", 0) > 0:
                    provider_data["percentage"] = round((provider_data["total"] / cost_summary["total_cost"]) * 100, 1)
                else:
                    provider_data["percentage"] = 0.0
        
        days_value = days if isinstance(days, int) else 30
        cost_summary["daily_average"] = round(cost_summary["total_cost"] / days_value, 2)
        cost_summary["monthly_projection"] = round(cost_summary["total_cost"] * (30 / days_value), 2)
        cost_summary["generated_at"] = datetime.now().isoformat()
        
        return cost_summary
        
    except Exception as e:
        logger.error(f"Failed to get multi-cloud cost summary: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve cost summary: {str(e)}")

@router.get("/resource-metrics/{provider}/{resource_id}")
async def get_resource_metrics(
    provider: str,
    resource_id: str,
    hours: int = Query(1, description="Number of hours of metrics data", ge=1, le=24)
):
    """
    Get metrics for a specific resource from any provider
    """
    try:
        logger.info(f"Fetching metrics for {provider} resource: {resource_id}")
        
        # Get provider instance
        provider_enum = CloudProvider(provider.lower())
        provider_instance = cloud_factory.get_provider(provider_enum)
        
        if not provider_instance:
            raise HTTPException(status_code=404, detail=f"Provider {provider} not available")
        
        if not provider_instance.is_available():
            raise HTTPException(status_code=503, detail=f"Provider {provider} is not available")
        
        metrics = provider_instance.get_compute_metrics(resource_id, hours)
        
        return metrics
        
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid provider: {provider}")
    except Exception as e:
        logger.error(f"Failed to get resource metrics: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve resource metrics: {str(e)}")

@router.post("/alert", response_model=Dict[str, Any])
async def send_multi_cloud_alert(
    subject: str,
    message: str,
    severity: str = "Medium",
    resource_id: Optional[str] = None,
    providers: Optional[List[str]] = None
):
    """
    Send alert to multiple cloud providers
    """
    try:
        logger.info(f"Sending multi-cloud alert: {subject}")
        
        alert_data = {
            "subject": subject,
            "message": message,
            "severity": severity,
            "resource_id": resource_id or "multi-cloud",
            "timestamp": datetime.now().isoformat()
        }
        
        # Convert provider strings to enums
        provider_enums = []
        if providers:
            for provider in providers:
                try:
                    provider_enums.append(CloudProvider(provider.lower()))
                except ValueError:
                    logger.warning(f"Invalid provider specified: {provider}")
        
        results = cloud_factory.send_multi_cloud_alert(alert_data, provider_enums)
        
        success_count = sum(1 for success in results.values() if success)
        total_count = len(results)
        
        return {
            "success": success_count > 0,
            "results": results,
            "summary": {
                "successful": success_count,
                "total": total_count,
                "success_rate": round((success_count / total_count * 100), 1) if total_count > 0 else 0
            },
            "alert_data": alert_data,
            "sent_at": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Failed to send multi-cloud alert: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to send alert: {str(e)}")

@router.get("/health", response_model=Dict[str, Any])
async def get_multi_cloud_health():
    """
    Get comprehensive health status of all cloud providers
    """
    try:
        logger.info("Fetching multi-cloud health status")
        
        health_status = cloud_factory.get_multi_cloud_health_status()
        
        # Add additional health metrics
        health_status["availability_percentage"] = round(
            (health_status["available_count"] / health_status["total_count"] * 100), 1
        ) if health_status["total_count"] > 0 else 0
        
        health_status["timestamp"] = datetime.now().isoformat()
        
        return health_status
        
    except Exception as e:
        logger.error(f"Failed to get multi-cloud health: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve health status: {str(e)}")

@router.get("/dashboard", response_model=Dict[str, Any])
async def get_multi_cloud_dashboard():
    """
    Get comprehensive multi-cloud dashboard data
    """
    try:
        logger.info("Fetching multi-cloud dashboard data")
        
        # Get all dashboard components
        resources_summary = await get_compute_resources_summary()
        cost_summary = await get_multi_cloud_costs_summary()
        health_status = await get_multi_cloud_health()
        
        # Get recent resources from each provider for display
        recent_resources = cloud_factory.list_all_compute_resources()
        
        dashboard = {
            "summary": {
                "total_resources": resources_summary["total_resources"],
                "total_cost": cost_summary["total_cost"],
                "available_providers": health_status["available_count"],
                "overall_health": health_status["overall_status"]
            },
            "resources": {
                "summary": resources_summary,
                "recent": recent_resources[:10]  # Latest 10 resources
            },
            "costs": cost_summary,
            "health": health_status,
            "providers_detail": {},
            "generated_at": datetime.now().isoformat()
        }
        
        # Add provider-specific details
        available_providers = cloud_factory.get_available_providers()
        for provider_enum in available_providers:
            provider_instance = cloud_factory.get_provider(provider_enum)
            if provider_instance:
                dashboard["providers_detail"][provider_enum.value] = {
                    "name": provider_instance.get_provider_name(),
                    "available": provider_instance.is_available(),
                    "health": provider_instance.get_health_status()
                }
        
        return dashboard
        
    except Exception as e:
        logger.error(f"Failed to get multi-cloud dashboard: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve dashboard data: {str(e)}")

@router.get("/comparison", response_model=Dict[str, Any])
async def get_provider_comparison():
    """
    Compare capabilities and costs between cloud providers
    """
    try:
        logger.info("Generating cloud provider comparison")
        
        comparison = {
            "providers": {},
            "summary": {
                "total_resources": 0,
                "total_cost": 0.0,
                "cost_leader": None,
                "resource_leader": None
            },
            "generated_at": datetime.now().isoformat()
        }
        
        available_providers = cloud_factory.get_available_providers()
        
        for provider_enum in available_providers:
            provider_instance = cloud_factory.get_provider(provider_enum)
            if provider_instance:
                try:
                    resources = provider_instance.list_compute_resources()
                    costs = provider_instance.get_cost_data(30)
                    total_cost = sum(cost["amount"] for cost in costs)
                    
                    comparison["providers"][provider_enum.value] = {
                        "name": provider_instance.get_provider_name(),
                        "resource_count": len(resources),
                        "monthly_cost": total_cost,
                        "available_services": len(provider_instance.get_health_status().get("services", {})),
                        "cost_per_resource": round(total_cost / len(resources), 2) if resources else 0,
                        "status": "available"
                    }
                    
                    comparison["summary"]["total_resources"] += len(resources)
                    comparison["summary"]["total_cost"] += total_cost
                    
                except Exception as e:
                    comparison["providers"][provider_enum.value] = {
                        "name": provider_instance.get_provider_name(),
                        "status": "error",
                        "error": str(e)
                    }
        
        # Determine leaders
        if comparison["providers"]:
            # Cost leader (lowest cost)
            cost_leader = min(
                (p for p in comparison["providers"].items() if p[1].get("monthly_cost") is not None),
                key=lambda x: x[1]["monthly_cost"],
                default=(None, None)
            )
            comparison["summary"]["cost_leader"] = cost_leader[0] if cost_leader[0] else None
            
            # Resource leader (most resources)
            resource_leader = max(
                (p for p in comparison["providers"].items() if p[1].get("resource_count") is not None),
                key=lambda x: x[1]["resource_count"],
                default=(None, None)
            )
            comparison["summary"]["resource_leader"] = resource_leader[0] if resource_leader[0] else None
        
        return comparison
        
    except Exception as e:
        logger.error(f"Failed to generate provider comparison: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to generate comparison: {str(e)}")

# Health check endpoint
@router.get("/status")
async def health_check():
    """Health check for multi-cloud integration"""
    try:
        health = cloud_factory.get_multi_cloud_health_status()
        
        return {
            "status": health["overall_status"],
            "service": "Multi-Cloud Manager",
            "available_providers": health["available_count"],
            "total_providers": health["total_count"],
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "service": "Multi-Cloud Manager",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }