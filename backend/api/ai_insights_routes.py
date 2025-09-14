"""
Enhanced AI Insights Routes with Actionable Recommendations
"""
from fastapi import APIRouter, HTTPException, Query, BackgroundTasks
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta

from ..models.schemas import BaseResponse
from ..utils.logger import get_logger
from ..ml.insights_engine import InsightsEngine, InsightRecommendation, RecommendationType, RecommendationPriority
from ..ml.anomaly_detection import AnomalyDetector
from ..aws.ec2_manager import EC2Manager
from ..aws.cost_explorer import CostExplorer

logger = get_logger("ai_insights_routes")
router = APIRouter()

# Initialize components
insights_engine = InsightsEngine()
anomaly_detector = AnomalyDetector()
ec2_manager = EC2Manager()
cost_explorer = CostExplorer()

@router.get("/recommendations", response_model=List[Dict[str, Any]])
async def get_ai_recommendations(
    resource_id: Optional[str] = Query(None, description="Filter by resource ID"),
    recommendation_type: Optional[str] = Query(None, description="Filter by recommendation type"),
    priority: Optional[str] = Query(None, description="Filter by priority"),
    limit: int = Query(20, description="Maximum number of recommendations", ge=1, le=100)
):
    """Get AI-generated recommendations with actionable insights"""
    try:
        logger.info("Getting AI recommendations")
        
        # Convert string filters to enums
        rec_type_enum = None
        if recommendation_type:
            try:
                rec_type_enum = RecommendationType(recommendation_type.upper())
            except ValueError:
                raise HTTPException(status_code=400, detail=f"Invalid recommendation type: {recommendation_type}")
        
        priority_enum = None
        if priority:
            try:
                priority_enum = RecommendationPriority(priority.upper())
            except ValueError:
                raise HTTPException(status_code=400, detail=f"Invalid priority: {priority}")
        
        # Get recommendations
        recommendations = insights_engine.get_recommendations(
            resource_id=resource_id,
            recommendation_type=rec_type_enum,
            priority=priority_enum,
            limit=limit
        )
        
        # Convert to dict format for JSON response
        result = []
        for rec in recommendations:
            result.append({
                "recommendation_id": rec.recommendation_id,
                "title": rec.title,
                "description": rec.description,
                "recommendation_type": rec.recommendation_type.value,
                "priority": rec.priority.value,
                "resource_id": rec.resource_id,
                "resource_type": rec.resource_type,
                "estimated_impact": rec.estimated_impact,
                "implementation_effort": rec.implementation_effort,
                "confidence_score": rec.confidence_score,
                "action_items": rec.action_items,
                "related_metrics": rec.related_metrics,
                "created_at": rec.created_at.isoformat()
            })
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get AI recommendations: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get AI recommendations: {str(e)}")

@router.post("/analyze", response_model=Dict[str, Any])
async def analyze_and_generate_insights(
    background_tasks: BackgroundTasks,
    include_anomalies: bool = Query(True, description="Include anomaly analysis"),
    include_optimization: bool = Query(True, description="Include optimization recommendations"),
    hours: int = Query(24, description="Hours of data to analyze", ge=1, le=168)
):
    """Analyze current state and generate comprehensive AI insights"""
    try:
        logger.info("Starting comprehensive AI analysis")
        
        analysis_results = {
            "analysis_id": f"analysis_{int(datetime.utcnow().timestamp())}",
            "timestamp": datetime.utcnow().isoformat(),
            "analysis_period_hours": hours,
            "anomalies_detected": [],
            "recommendations_generated": [],
            "summary": {}
        }
        
        # Get current instances
        instances = ec2_manager.list_instances()
        running_instances = [i for i in instances if i.state.value == "running"]
        
        if include_anomalies:
            # Detect anomalies
            logger.info("Detecting anomalies...")
            anomalies = []
            for instance in running_instances:
                try:
                    # CPU anomalies
                    cpu_anomaly = anomaly_detector.detect_cpu_anomalies(instance.instance_id, hours)
                    if cpu_anomaly:
                        anomalies.append({
                            "anomaly_type": "CPUUtilization",
                            "instance_id": instance.instance_id,
                            "score": cpu_anomaly.score,
                            "current_value": cpu_anomaly.current_value,
                            "predicted_value": cpu_anomaly.predicted_value,
                            "severity": cpu_anomaly.severity
                        })
                    
                    # Network anomalies
                    network_anomaly = anomaly_detector.detect_network_anomalies(instance.instance_id, hours)
                    if network_anomaly:
                        anomalies.append({
                            "anomaly_type": "NetworkTraffic",
                            "instance_id": instance.instance_id,
                            "score": network_anomaly.score,
                            "current_value": network_anomaly.current_value,
                            "predicted_value": network_anomaly.predicted_value,
                            "severity": network_anomaly.severity
                        })
                    
                except Exception as e:
                    logger.warning(f"Failed to detect anomalies for instance {instance.instance_id}: {str(e)}")
            
            analysis_results["anomalies_detected"] = anomalies
            
            # Generate recommendations from anomalies
            if anomalies:
                anomaly_recommendations = insights_engine.analyze_anomalies(anomalies)
                for rec in anomaly_recommendations:
                    insights_engine.store_recommendation(rec)
                    analysis_results["recommendations_generated"].append({
                        "recommendation_id": rec.recommendation_id,
                        "title": rec.title,
                        "type": rec.recommendation_type.value,
                        "priority": rec.priority.value,
                        "resource_id": rec.resource_id
                    })
        
        if include_optimization:
            # Generate optimization recommendations
            logger.info("Generating optimization recommendations...")
            instance_data = []
            for instance in running_instances:
                try:
                    # Get current metrics
                    cpu_values = ec2_manager.get_cpu_utilization(instance.instance_id, 1)
                    avg_cpu = sum(cpu_values) / len(cpu_values) if cpu_values else 0
                    
                    instance_data.append({
                        "instance_id": instance.instance_id,
                        "instance_type": instance.instance_type,
                        "cpu_utilization": avg_cpu,
                        "memory_utilization": 50.0,  # Demo data
                        "state": instance.state.value
                    })
                except Exception as e:
                    logger.warning(f"Failed to get metrics for instance {instance.instance_id}: {str(e)}")
            
            if instance_data:
                optimization_recommendations = insights_engine.generate_optimization_recommendations(instance_data)
                for rec in optimization_recommendations:
                    insights_engine.store_recommendation(rec)
                    analysis_results["recommendations_generated"].append({
                        "recommendation_id": rec.recommendation_id,
                        "title": rec.title,
                        "type": rec.recommendation_type.value,
                        "priority": rec.priority.value,
                        "resource_id": rec.resource_id
                    })
        
        # Generate summary
        analysis_results["summary"] = {
            "total_instances_analyzed": len(running_instances),
            "anomalies_found": len(analysis_results["anomalies_detected"]),
            "recommendations_generated": len(analysis_results["recommendations_generated"]),
            "critical_issues": len([r for r in analysis_results["recommendations_generated"] if r["priority"] == "CRITICAL"]),
            "high_priority_issues": len([r for r in analysis_results["recommendations_generated"] if r["priority"] == "HIGH"]),
            "cost_savings_opportunities": len([r for r in analysis_results["recommendations_generated"] if r["type"] == "SCALE_DOWN"]),
            "performance_improvements": len([r for r in analysis_results["recommendations_generated"] if r["type"] == "SCALE_UP"])
        }
        
        logger.info(f"Analysis completed: {analysis_results['summary']}")
        return analysis_results
        
    except Exception as e:
        logger.error(f"Failed to analyze and generate insights: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to analyze and generate insights: {str(e)}")

@router.get("/recommendations/{recommendation_id}", response_model=Dict[str, Any])
async def get_recommendation_details(recommendation_id: str):
    """Get detailed information about a specific recommendation"""
    try:
        logger.info(f"Getting recommendation details: {recommendation_id}")
        
        recommendations = insights_engine.get_recommendations()
        recommendation = next((r for r in recommendations if r.recommendation_id == recommendation_id), None)
        
        if not recommendation:
            raise HTTPException(status_code=404, detail="Recommendation not found")
        
        return {
            "recommendation_id": recommendation.recommendation_id,
            "title": recommendation.title,
            "description": recommendation.description,
            "recommendation_type": recommendation.recommendation_type.value,
            "priority": recommendation.priority.value,
            "resource_id": recommendation.resource_id,
            "resource_type": recommendation.resource_type,
            "estimated_impact": recommendation.estimated_impact,
            "implementation_effort": recommendation.implementation_effort,
            "confidence_score": recommendation.confidence_score,
            "action_items": recommendation.action_items,
            "related_metrics": recommendation.related_metrics,
            "created_at": recommendation.created_at.isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get recommendation details {recommendation_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get recommendation details: {str(e)}")

@router.get("/stats", response_model=Dict[str, Any])
async def get_insights_stats():
    """Get AI insights statistics"""
    try:
        logger.info("Getting AI insights statistics")
        
        stats = insights_engine.get_recommendation_stats()
        return stats
        
    except Exception as e:
        logger.error(f"Failed to get insights stats: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get insights stats: {str(e)}")

@router.post("/recommendations/{recommendation_id}/implement", response_model=BaseResponse)
async def mark_recommendation_implemented(recommendation_id: str):
    """Mark a recommendation as implemented"""
    try:
        logger.info(f"Marking recommendation as implemented: {recommendation_id}")
        
        # In a real implementation, you would update the database
        # For now, we'll just log the action
        logger.info(f"Recommendation {recommendation_id} marked as implemented")
        
        return BaseResponse(
            success=True,
            message=f"Recommendation {recommendation_id} marked as implemented"
        )
        
    except Exception as e:
        logger.error(f"Failed to mark recommendation as implemented {recommendation_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to mark recommendation as implemented: {str(e)}")

@router.get("/health", response_model=Dict[str, Any])
async def get_ai_insights_health():
    """Get AI insights system health"""
    try:
        return {
            "status": "healthy",
            "timestamp": datetime.utcnow().isoformat(),
            "components": {
                "insights_engine": "operational",
                "anomaly_detector": "operational",
                "recommendation_generator": "operational"
            },
            "total_recommendations": len(insights_engine.recommendations_storage),
            "last_analysis": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"Failed to get AI insights health: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get AI insights health: {str(e)}")

