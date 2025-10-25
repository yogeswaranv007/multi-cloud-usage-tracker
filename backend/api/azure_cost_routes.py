# backend/api/azure_cost_routes.py
"""
Azure Cost Management API Routes
Provides cost analysis, billing, and optimization endpoints for Azure resources
"""
from fastapi import APIRouter, HTTPException, Query
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta

from ..azure.cost_manager import azure_cost_manager
from ..utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/azure/cost", tags=["Azure Cost Management"])

@router.get("/monthly", response_model=List[Dict[str, Any]])
async def get_monthly_costs(months: int = Query(6, description="Number of months to retrieve", ge=1, le=24)):
    """
    Get Azure monthly cost breakdown
    Similar to AWS Cost Explorer monthly view
    """
    try:
        logger.info(f"Fetching Azure monthly costs for {months} months")
        
        costs = azure_cost_manager.get_monthly_costs(months)
        
        return [
            {
                "date": cost.date,
                "cost": cost.cost,
                "currency": cost.currency,
                "service": cost.service
            }
            for cost in costs
        ]
    except Exception as e:
        logger.error(f"Failed to get Azure monthly costs: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve monthly costs: {str(e)}")

@router.get("/daily", response_model=List[Dict[str, Any]])
async def get_daily_costs(days: int = Query(30, description="Number of days to retrieve", ge=1, le=90)):
    """
    Get Azure daily cost breakdown for recent period
    """
    try:
        logger.info(f"Fetching Azure daily costs for {days} days")
        
        costs = azure_cost_manager.get_daily_costs(days)
        
        return [
            {
                "date": cost.date,
                "cost": cost.cost,
                "currency": cost.currency
            }
            for cost in costs
        ]
    except Exception as e:
        logger.error(f"Failed to get Azure daily costs: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve daily costs: {str(e)}")

@router.get("/by-service", response_model=List[Dict[str, Any]])
async def get_costs_by_service(days: int = Query(30, description="Number of days for cost analysis", ge=1, le=90)):
    """
    Get Azure cost breakdown by service type (Compute, Storage, Network, etc.)
    Similar to AWS Cost Explorer service breakdown
    """
    try:
        logger.info(f"Fetching Azure costs by service for {days} days")
        
        service_costs = azure_cost_manager.get_cost_by_service(days)
        
        # Calculate total for percentage calculations
        total_cost = sum(item['cost'] for item in service_costs)
        
        # Add percentage calculations
        for item in service_costs:
            if total_cost > 0:
                item['percentage'] = round((item['cost'] / total_cost) * 100, 1)
            else:
                item['percentage'] = 0.0
        
        # Sort by cost descending
        service_costs.sort(key=lambda x: x['cost'], reverse=True)
        
        return service_costs
        
    except Exception as e:
        logger.error(f"Failed to get Azure costs by service: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve service costs: {str(e)}")

@router.get("/by-resource-group", response_model=List[Dict[str, Any]])
async def get_costs_by_resource_group(days: int = Query(30, description="Number of days for cost analysis", ge=1, le=90)):
    """
    Get Azure cost breakdown by resource group
    """
    try:
        logger.info(f"Fetching Azure costs by resource group for {days} days")
        
        rg_costs = azure_cost_manager.get_cost_by_resource_group(days)
        
        # Sort by cost descending
        rg_costs.sort(key=lambda x: x['cost'], reverse=True)
        
        return rg_costs
        
    except Exception as e:
        logger.error(f"Failed to get Azure costs by resource group: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve resource group costs: {str(e)}")

@router.get("/billing-summary", response_model=Dict[str, Any])
async def get_billing_summary():
    """
    Get current Azure billing period summary
    Similar to AWS billing dashboard
    """
    try:
        logger.info("Fetching Azure billing summary")
        
        billing_data = azure_cost_manager.get_billing_summary()
        
        return {
            "period": billing_data.period,
            "total_cost": billing_data.total_cost,
            "currency": billing_data.currency,
            "breakdown": billing_data.breakdown,
            "services_count": len(billing_data.breakdown),
            "generated_at": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Failed to get Azure billing summary: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve billing summary: {str(e)}")

@router.get("/optimization-recommendations", response_model=List[Dict[str, Any]])
async def get_cost_optimization_recommendations():
    """
    Get Azure Advisor cost optimization recommendations
    Similar to AWS Trusted Advisor cost recommendations
    """
    try:
        logger.info("Fetching Azure cost optimization recommendations")
        
        recommendations = azure_cost_manager.get_cost_optimization_recommendations()
        
        return [
            {
                "resource_id": rec.resource_id,
                "resource_type": rec.resource_type,
                "recommendation": rec.recommendation,
                "potential_savings": rec.potential_savings,
                "priority": rec.priority,
                "description": rec.description,
                "annual_savings": rec.potential_savings * 12  # Calculate annual savings
            }
            for rec in recommendations
        ]
        
    except Exception as e:
        logger.error(f"Failed to get Azure cost recommendations: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve cost recommendations: {str(e)}")

@router.get("/forecast", response_model=List[Dict[str, Any]])
async def get_cost_forecast(days: int = Query(30, description="Number of days to forecast", ge=1, le=90)):
    """
    Get Azure cost forecast for upcoming period
    """
    try:
        logger.info(f"Fetching Azure cost forecast for {days} days")
        
        forecast = azure_cost_manager.get_forecast_costs(days)
        
        return [
            {
                "date": cost.date,
                "forecasted_cost": cost.cost,
                "currency": cost.currency
            }
            for cost in forecast
        ]
        
    except Exception as e:
        logger.error(f"Failed to get Azure cost forecast: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve cost forecast: {str(e)}")

@router.get("/cost-trends", response_model=Dict[str, Any])
async def get_cost_trends():
    """
    Get Azure cost trends analysis combining historical and forecasted data
    """
    try:
        logger.info("Fetching Azure cost trends analysis")
        
        # Get historical data (last 3 months)
        historical = azure_cost_manager.get_monthly_costs(3)
        
        # Get forecast data (next month)
        forecast_daily = azure_cost_manager.get_forecast_costs(30)
        
        # Calculate monthly forecast from daily data
        next_month_forecast = sum(day.cost for day in forecast_daily)
        
        # Calculate trend
        if len(historical) >= 2:
            recent_cost = historical[-1].cost
            previous_cost = historical[-2].cost
            trend_percentage = ((recent_cost - previous_cost) / previous_cost) * 100 if previous_cost > 0 else 0
        else:
            trend_percentage = 0
        
        return {
            "historical_costs": [
                {
                    "month": cost.date,
                    "cost": cost.cost,
                    "currency": cost.currency
                }
                for cost in historical
            ],
            "next_month_forecast": {
                "cost": round(next_month_forecast, 2),
                "currency": "USD"
            },
            "trend": {
                "percentage": round(trend_percentage, 1),
                "direction": "increasing" if trend_percentage > 0 else "decreasing" if trend_percentage < 0 else "stable",
                "description": f"Costs are {'increasing' if trend_percentage > 0 else 'decreasing' if trend_percentage < 0 else 'stable'} by {abs(trend_percentage):.1f}% compared to previous month"
            },
            "summary": {
                "current_month_estimated": historical[-1].cost if historical else 0,
                "total_last_3_months": sum(cost.cost for cost in historical),
                "average_monthly": sum(cost.cost for cost in historical) / len(historical) if historical else 0
            }
        }
        
    except Exception as e:
        logger.error(f"Failed to get Azure cost trends: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve cost trends: {str(e)}")

@router.get("/cost-alerts", response_model=List[Dict[str, Any]])
async def get_cost_alerts():
    """
    Get Azure cost alerts and budget notifications
    """
    try:
        logger.info("Fetching Azure cost alerts")
        
        # In real implementation, would fetch from Azure Cost Management alerts
        # For now, return demo alerts based on cost thresholds
        
        billing_summary = azure_cost_manager.get_billing_summary()
        current_cost = billing_summary.total_cost
        
        alerts = []
        
        # Budget threshold alerts
        budget_limit = 1000.0  # Example monthly budget
        if current_cost > budget_limit * 0.8:
            alerts.append({
                "alert_type": "budget_threshold",
                "severity": "warning" if current_cost < budget_limit else "critical",
                "title": "Monthly Budget Alert",
                "description": f"Current spending (${current_cost:.2f}) has {'exceeded' if current_cost > budget_limit else 'reached'} {'budget limit' if current_cost > budget_limit else '80% of budget'} (${budget_limit:.2f})",
                "current_cost": current_cost,
                "budget_limit": budget_limit,
                "percentage_used": round((current_cost / budget_limit) * 100, 1)
            })
        
        # Unusual spending pattern alerts
        historical = azure_cost_manager.get_monthly_costs(2)
        if len(historical) >= 2:
            current_month = historical[-1].cost
            previous_month = historical[-2].cost
            increase_percentage = ((current_month - previous_month) / previous_month) * 100
            
            if increase_percentage > 20:  # More than 20% increase
                alerts.append({
                    "alert_type": "spending_anomaly",
                    "severity": "warning",
                    "title": "Unusual Spending Increase",
                    "description": f"Monthly spending increased by {increase_percentage:.1f}% compared to last month",
                    "current_month_cost": current_month,
                    "previous_month_cost": previous_month,
                    "increase_percentage": round(increase_percentage, 1)
                })
        
        return alerts
        
    except Exception as e:
        logger.error(f"Failed to get Azure cost alerts: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve cost alerts: {str(e)}")

@router.get("/resource-costs/{resource_group}", response_model=List[Dict[str, Any]])
async def get_resource_group_detailed_costs(
    resource_group: str,
    days: int = Query(30, description="Number of days for cost analysis", ge=1, le=90)
):
    """
    Get detailed cost breakdown for a specific resource group
    """
    try:
        logger.info(f"Fetching detailed costs for resource group: {resource_group}")
        
        # In real implementation, would query Azure Cost Management API for specific RG
        # For demo, return mock detailed costs
        
        resources = [
            {
                "resource_name": f"{resource_group}-vm-01",
                "resource_type": "Microsoft.Compute/virtualMachines",
                "cost": 89.50,
                "currency": "USD",
                "daily_average": 2.98,
                "cost_trend": "stable"
            },
            {
                "resource_name": f"{resource_group}-storage-01", 
                "resource_type": "Microsoft.Storage/storageAccounts",
                "cost": 45.20,
                "currency": "USD",
                "daily_average": 1.51,
                "cost_trend": "increasing"
            },
            {
                "resource_name": f"{resource_group}-lb-01",
                "resource_type": "Microsoft.Network/loadBalancers", 
                "cost": 23.80,
                "currency": "USD",
                "daily_average": 0.79,
                "cost_trend": "stable"
            }
        ]
        
        # Sort by cost descending
        resources.sort(key=lambda x: x['cost'], reverse=True)
        
        return resources
        
    except Exception as e:
        logger.error(f"Failed to get detailed costs for resource group {resource_group}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve resource group costs: {str(e)}")

# Health check endpoint
@router.get("/health")
async def health_check():
    """Health check for Azure Cost Management integration"""
    try:
        # Test if Azure Cost Management client is working
        billing_data = azure_cost_manager.get_billing_summary()
        
        return {
            "status": "healthy",
            "service": "Azure Cost Management",
            "timestamp": datetime.now().isoformat(),
            "demo_mode": not azure_cost_manager.cost_client,
            "last_billing_period": billing_data.period if billing_data else None
        }
    except Exception as e:
        return {
            "status": "unhealthy", 
            "service": "Azure Cost Management",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }