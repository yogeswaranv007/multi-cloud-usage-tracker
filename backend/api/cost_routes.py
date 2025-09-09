# backend/api/cost_routes.py
from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from ..models.schemas import (
    CostData, CostOptimizationSuggestion, CostAlert, CostPrediction,
    BaseResponse, PaginatedResponse
)
from ..aws.cost_explorer import cost_explorer
from ..utils.logger import get_logger

logger = get_logger("cost_routes")
router = APIRouter()

@router.get("/usage", response_model=List[CostData])
async def get_cost_and_usage(
    start_date: str = Query(..., description="Start date (YYYY-MM-DD)"),
    end_date: str = Query(..., description="End date (YYYY-MM-DD)"),
    granularity: str = Query("DAILY", description="Granularity: DAILY, MONTHLY")
):
    """Get cost and usage data for the specified time period"""
    try:
        start = datetime.strptime(start_date, "%Y-%m-%d")
        end = datetime.strptime(end_date, "%Y-%m-%d")
        
        if start >= end:
            raise HTTPException(status_code=400, detail="Start date must be before end date")
        
        cost_data = cost_explorer.get_cost_and_usage(start, end, granularity)
        logger.info(f"Retrieved cost data for {len(cost_data)} records")
        return cost_data
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"Invalid date format: {str(e)}")
    except Exception as e:
        logger.error(f"Failed to get cost and usage data: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get cost data: {str(e)}")

@router.get("/monthly", response_model=List[float])
async def get_monthly_costs(
    months: int = Query(6, description="Number of months to retrieve", ge=1, le=24)
):
    """Get monthly costs for the last N months"""
    try:
        monthly_costs = cost_explorer.get_monthly_costs(months)
        return monthly_costs
        
    except Exception as e:
        logger.error(f"Failed to get monthly costs: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get monthly costs: {str(e)}")

@router.get("/by-service", response_model=Dict[str, float])
async def get_cost_by_service(
    days: int = Query(30, description="Number of days to look back", ge=1, le=365)
):
    """Get costs grouped by AWS service for the last N days"""
    try:
        service_costs = cost_explorer.get_cost_by_service(days)
        return service_costs
        
    except Exception as e:
        logger.error(f"Failed to get cost by service: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get cost by service: {str(e)}")

@router.get("/by-region", response_model=Dict[str, float])
async def get_cost_by_region(
    days: int = Query(30, description="Number of days to look back", ge=1, le=365)
):
    """Get costs grouped by AWS region for the last N days"""
    try:
        region_costs = cost_explorer.get_cost_by_region(days)
        return region_costs
        
    except Exception as e:
        logger.error(f"Failed to get cost by region: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get cost by region: {str(e)}")

@router.get("/trends", response_model=Dict[str, Any])
async def get_cost_trends(
    days: int = Query(90, description="Number of days to analyze", ge=30, le=365)
):
    """Analyze cost trends and patterns"""
    try:
        trends = cost_explorer.get_cost_trends(days)
        return trends
        
    except Exception as e:
        logger.error(f"Failed to analyze cost trends: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to analyze cost trends: {str(e)}")

@router.get("/optimization-suggestions", response_model=List[CostOptimizationSuggestion])
async def get_cost_optimization_suggestions():
    """Get cost optimization suggestions based on usage patterns"""
    try:
        suggestions = cost_explorer.get_cost_optimization_suggestions()
        return suggestions
        
    except Exception as e:
        logger.error(f"Failed to get cost optimization suggestions: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get optimization suggestions: {str(e)}")

@router.get("/prediction", response_model=CostPrediction)
async def get_cost_prediction():
    """Predict next month's cost based on historical data"""
    try:
        prediction = cost_explorer.predict_next_month_cost()
        return prediction
        
    except Exception as e:
        logger.error(f"Failed to predict next month cost: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to predict cost: {str(e)}")

@router.get("/alerts", response_model=List[CostAlert])
async def get_cost_alerts(
    threshold: float = Query(100.0, description="Cost threshold in USD")
):
    """Check if current costs exceed threshold and generate alerts"""
    try:
        alerts = cost_explorer.check_cost_alerts(threshold)
        return alerts
        
    except Exception as e:
        logger.error(f"Failed to check cost alerts: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to check cost alerts: {str(e)}")

@router.get("/summary", response_model=Dict[str, Any])
async def get_cost_summary(
    days: int = Query(30, description="Number of days to summarize", ge=1, le=365)
):
    """Get comprehensive cost summary"""
    try:
        # Get various cost data
        service_costs = cost_explorer.get_cost_by_service(days)
        region_costs = cost_explorer.get_cost_by_region(days)
        trends = cost_explorer.get_cost_trends(days)
        suggestions = cost_explorer.get_cost_optimization_suggestions()
        
        # Calculate totals
        total_cost = sum(service_costs.values())
        top_service = max(service_costs.items(), key=lambda x: x[1]) if service_costs else ("None", 0)
        top_region = max(region_costs.items(), key=lambda x: x[1]) if region_costs else ("None", 0)
        
        summary = {
            "total_cost": round(total_cost, 2),
            "period_days": days,
            "service_count": len(service_costs),
            "region_count": len(region_costs),
            "top_service": {
                "name": top_service[0],
                "cost": round(top_service[1], 2),
                "percentage": round((top_service[1] / total_cost * 100), 2) if total_cost > 0 else 0
            },
            "top_region": {
                "name": top_region[0],
                "cost": round(top_region[1], 2),
                "percentage": round((top_region[1] / total_cost * 100), 2) if total_cost > 0 else 0
            },
            "cost_trend": trends,
            "optimization_suggestions_count": len(suggestions),
            "potential_savings": sum(s.potential_savings for s in suggestions),
            "last_updated": datetime.utcnow().isoformat()
        }
        
        return summary
        
    except Exception as e:
        logger.error(f"Failed to get cost summary: {str(e)}")
        # Return empty cost data instead of 500 error when AWS credentials are missing
        if "Unable to locate credentials" in str(e):
            logger.warning("AWS credentials not available, returning empty cost summary")
            return {
                "total_cost": 0.0,
                "period_days": days,
                "service_count": 0,
                "region_count": 0,
                "top_service": {"name": "None", "cost": 0.0, "percentage": 0.0},
                "top_region": {"name": "None", "cost": 0.0, "percentage": 0.0},
                "cost_trend": {},
                "optimization_suggestions_count": 0,
                "potential_savings": 0.0,
                "last_updated": datetime.utcnow().isoformat()
            }
        raise HTTPException(status_code=500, detail=f"Failed to get cost summary: {str(e)}")

@router.get("/anomalies", response_model=List[Dict[str, Any]])
async def get_cost_anomalies(
    days: int = Query(30, description="Number of days to analyze", ge=7, le=90)
):
    """Get cost anomalies detected by ML models"""
    try:
        from ..ml.anomaly_detection import anomaly_detector
        anomalies = anomaly_detector.detect_cost_anomalies(days)
        
        # Convert to API response format
        anomaly_list = []
        for anomaly in anomalies:
            anomaly_list.append({
                "resource_id": anomaly.resource_id,
                "metric_name": anomaly.metric_name,
                "timestamp": anomaly.timestamp.isoformat(),
                "current_value": anomaly.current_value,
                "predicted_value": anomaly.predicted_value,
                "anomaly_score": anomaly.anomaly_score,
                "severity": anomaly.severity.value,
                "confidence": anomaly.confidence
            })
        
        return anomaly_list
        
    except Exception as e:
        logger.error(f"Failed to get cost anomalies: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get cost anomalies: {str(e)}")

@router.get("/budget", response_model=Dict[str, Any])
async def get_budget_status(
    monthly_budget: float = Query(1000.0, description="Monthly budget in USD")
):
    """Get budget status and remaining amount"""
    try:
        # Get current month cost
        current_month_costs = cost_explorer.get_monthly_costs(1)
        current_cost = current_month_costs[-1] if current_month_costs else 0
        
        # Calculate budget metrics
        remaining_budget = max(0, monthly_budget - current_cost)
        budget_used_percentage = (current_cost / monthly_budget * 100) if monthly_budget > 0 else 0
        
        # Determine status
        if budget_used_percentage >= 100:
            status = "exceeded"
        elif budget_used_percentage >= 80:
            status = "warning"
        elif budget_used_percentage >= 50:
            status = "moderate"
        else:
            status = "good"
        
        budget_status = {
            "monthly_budget": monthly_budget,
            "current_cost": round(current_cost, 2),
            "remaining_budget": round(remaining_budget, 2),
            "budget_used_percentage": round(budget_used_percentage, 2),
            "status": status,
            "days_in_month": datetime.utcnow().day,
            "daily_average": round(current_cost / datetime.utcnow().day, 2) if datetime.utcnow().day > 0 else 0,
            "projected_monthly": round((current_cost / datetime.utcnow().day) * 30, 2) if datetime.utcnow().day > 0 else 0
        }
        
        return budget_status
        
    except Exception as e:
        logger.error(f"Failed to get budget status: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get budget status: {str(e)}")

@router.get("/health", response_model=Dict[str, str])
async def health_check():
    """Health check endpoint for cost service"""
    return {"status": "healthy", "service": "cost-explorer"}

@router.get("/export", response_model=Dict[str, Any])
async def export_cost_data(
    start_date: str = Query(..., description="Start date (YYYY-MM-DD)"),
    end_date: str = Query(..., description="End date (YYYY-MM-DD)"),
    format: str = Query("json", description="Export format: json, csv")
):
    """Export cost data in specified format"""
    try:
        start = datetime.strptime(start_date, "%Y-%m-%d")
        end = datetime.strptime(end_date, "%Y-%m-%d")
        
        if start >= end:
            raise HTTPException(status_code=400, detail="Start date must be before end date")
        
        cost_data = cost_explorer.get_cost_and_usage(start, end, "DAILY")
        
        if format.lower() == "csv":
            # Convert to CSV format
            csv_data = "Date,Service,Region,Cost,Currency\n"
            for record in cost_data:
                csv_data += f"{record.date.strftime('%Y-%m-%d')},{record.service},{record.region or 'Unknown'},{record.cost},{record.currency}\n"
            
            return {
                "format": "csv",
                "data": csv_data,
                "filename": f"cost_data_{start_date}_to_{end_date}.csv"
            }
        else:
            # Return JSON format
            return {
                "format": "json",
                "data": [record.dict() for record in cost_data],
                "filename": f"cost_data_{start_date}_to_{end_date}.json"
            }
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"Invalid date format: {str(e)}")
    except Exception as e:
        logger.error(f"Failed to export cost data: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to export cost data: {str(e)}")


