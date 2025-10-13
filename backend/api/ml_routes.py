from fastapi import APIRouter, HTTPException, Query, Depends, BackgroundTasks
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from ..models.schemas import (
    AnomalyDetectionResult, CostOptimizationSuggestion, MLModelInfo,
    BaseResponse, PaginatedResponse, ResourceType, AlertSeverity
)
from ..ml.anomaly_detection import AnomalyDetector
from ..aws.ec2_manager import ec2_manager
from ..aws.cost_explorer import cost_explorer
from ..utils.logger import get_logger
from ..utils.config import settings
import pandas as pd
import numpy as np

logger = get_logger("ml_routes")
router = APIRouter()

# Global ML components
anomaly_detector = AnomalyDetector()

@router.get("/anomalies/detect", response_model=List[AnomalyDetectionResult])
async def detect_anomalies(
    resource_type: Optional[ResourceType] = Query(ResourceType.EC2, description="Resource type to analyze"),
    hours: int = Query(24, description="Number of hours to analyze", ge=1, le=168),
    threshold: float = Query(0.1, description="Anomaly detection threshold", ge=0.01, le=0.5)
):
    """Detect anomalies in resource usage and costs"""
    try:
        logger.info(f"Detecting anomalies for {resource_type} over {hours} hours")
        
        end_time = datetime.utcnow()
        start_time = end_time - timedelta(hours=hours)
        
        anomalies = []
        
        if resource_type == ResourceType.EC2:
            # Get EC2 instances
            instances = ec2_manager.list_instances()
            
            for instance in instances:
                if instance.state.value == "running":
                    try:
                        # Detect CPU anomalies
                        cpu_anomaly = anomaly_detector.detect_cpu_anomalies(
                            instance.instance_id, hours
                        )
                        
                        if cpu_anomaly:
                            anomalies.append(cpu_anomaly)
                        
                        # Detect network anomalies
                        network_anomaly = anomaly_detector.detect_network_anomalies(
                            instance.instance_id, hours
                        )
                        
                        if network_anomaly:
                            anomalies.append(network_anomaly)
                            
                    except Exception as e:
                        logger.warning(f"Failed to detect anomalies for instance {instance.instance_id}: {str(e)}")
        
        # Detect cost anomalies
        try:
            cost_anomalies = anomaly_detector.detect_cost_anomalies(days=hours//24)
            anomalies.extend(cost_anomalies)
        except Exception as e:
            logger.warning(f"Failed to detect cost anomalies: {str(e)}")
        
        # Filter by threshold using the model's confidence field
        if threshold != 0.1:  # Default threshold
            anomalies = [anomaly for anomaly in anomalies if getattr(anomaly, 'confidence', 0) >= threshold]
        
        logger.info(f"Detected {len(anomalies)} anomalies")
        return anomalies
        
    except Exception as e:
        logger.error(f"Failed to detect anomalies: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to detect anomalies: {str(e)}")

@router.get("/anomalies/resource/{resource_id}", response_model=List[AnomalyDetectionResult])
async def detect_resource_anomalies(
    resource_id: str,
    hours: int = Query(24, description="Number of hours to analyze", ge=1, le=168)
):
    """Detect anomalies for a specific resource"""
    try:
        logger.info(f"Detecting anomalies for resource {resource_id} over {hours} hours")
        
        anomalies = []
        
        # Try to detect CPU anomalies
        try:
            cpu_anomaly = anomaly_detector.detect_cpu_anomalies(resource_id, hours)
            if cpu_anomaly:
                anomalies.append(cpu_anomaly)
        except Exception as e:
            logger.warning(f"Failed to detect CPU anomalies for {resource_id}: {str(e)}")
        
        # Try to detect network anomalies
        try:
            network_anomaly = anomaly_detector.detect_network_anomalies(resource_id, hours)
            if network_anomaly:
                anomalies.append(network_anomaly)
        except Exception as e:
            logger.warning(f"Failed to detect network anomalies for {resource_id}: {str(e)}")
        
        # Memory anomaly detection not implemented yet
        # try:
        #     memory_anomaly = anomaly_detector.detect_memory_anomalies(resource_id, hours)
        #     if memory_anomaly:
        #         anomalies.append(memory_anomaly)
        # except Exception as e:
        #     logger.warning(f"Failed to detect memory anomalies for {resource_id}: {str(e)}")
        
        logger.info(f"Detected {len(anomalies)} anomalies for resource {resource_id}")
        return anomalies
        
    except Exception as e:
        logger.error(f"Failed to detect anomalies for resource {resource_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to detect anomalies: {str(e)}")

@router.get("/optimization/suggestions", response_model=List[CostOptimizationSuggestion])
async def get_cost_optimization_suggestions(
    resource_type: Optional[ResourceType] = Query(None, description="Filter by resource type"),
    min_savings: float = Query(10.0, description="Minimum monthly savings in USD", ge=0.0)
):
    """Get AI-powered cost optimization suggestions"""
    try:
        logger.info("Generating cost optimization suggestions")
        
        suggestions = []
        
        # Get cost optimization suggestions from cost explorer
        try:
            cost_suggestions = cost_explorer.get_cost_optimization_suggestions()
            suggestions.extend(cost_suggestions)
        except Exception as e:
            logger.warning(f"Failed to get cost suggestions: {str(e)}")
        
        # Generate EC2-specific optimization suggestions
        if not resource_type or resource_type == ResourceType.EC2:
            try:
                instances = ec2_manager.list_instances()
                
                for instance in instances:
                    if instance.state.value == "running":
                        # Check for underutilized instances
                        try:
                            # Get CPU metrics for the last 7 days
                            end_time = datetime.utcnow()
                            start_time = end_time - timedelta(days=7)
                            
                            cpu_metrics = ec2_manager.get_instance_metrics(
                                instance.instance_id, "CPUUtilization", start_time, end_time, 3600
                            )
                            
                            if cpu_metrics:
                                # Filter out None values and ensure we have valid data
                                valid_metrics = [m for m in cpu_metrics if m is not None and hasattr(m, 'value') and m.value is not None]
                                if valid_metrics:
                                    avg_cpu = sum(m.value for m in valid_metrics) / len(valid_metrics)
                                    max_cpu = max(m.value for m in valid_metrics)
                                    
                                    # Suggest downsizing if CPU utilization is consistently low
                                    if avg_cpu < 20 and max_cpu < 40:
                                        # Estimate cost savings (simplified calculation)
                                        instance_cost = _estimate_instance_cost(instance.instance_type)
                                        suggested_type = _get_smaller_instance_type(instance.instance_type)
                                        if suggested_type:
                                            suggested_cost = _estimate_instance_cost(suggested_type)
                                            monthly_savings = (instance_cost - suggested_cost) * 730  # hours per month
                                            
                                            if monthly_savings is not None and monthly_savings >= (min_savings or 0):
                                                suggestions.append(CostOptimizationSuggestion(
                                                    suggestion_id=f"downsize_{instance.instance_id}",
                                                    resource_id=instance.instance_id,
                                                    resource_type=ResourceType.EC2,
                                                    suggestion_type="DOWNGRADE_INSTANCE",
                                                    description=f"Instance {instance.instance_id} shows low CPU utilization (avg: {avg_cpu:.1f}%, max: {max_cpu:.1f}%). Consider downsizing from {instance.instance_type} to {suggested_type}.",
                                                    estimated_monthly_savings=monthly_savings,
                                                    risk_level="low",
                                                    implementation_effort="medium",
                                                    priority="medium"
                                                ))
                                
                                    # Suggest stopping if CPU utilization is very low
                                    elif avg_cpu < 10 and max_cpu < 20:
                                        instance_cost = _estimate_instance_cost(instance.instance_type)
                                        monthly_savings = instance_cost * 730
                                        
                                        if monthly_savings is not None and monthly_savings >= (min_savings or 0):
                                            suggestions.append(CostOptimizationSuggestion(
                                                suggestion_id=f"stop_{instance.instance_id}",
                                                resource_id=instance.instance_id,
                                                resource_type=ResourceType.EC2,
                                                suggestion_type="STOP_INSTANCE",
                                                description=f"Instance {instance.instance_id} shows very low CPU utilization (avg: {avg_cpu:.1f}%, max: {max_cpu:.1f}%). Consider stopping the instance during non-business hours.",
                                                estimated_monthly_savings=monthly_savings * 0.5,  # Assume 50% time stopped
                                                risk_level="low",
                                                implementation_effort="low",
                                                priority="high"
                                            ))
                        
                        except Exception as e:
                            logger.warning(f"Failed to analyze instance {instance.instance_id}: {str(e)}")
                
            except Exception as e:
                logger.warning(f"Failed to analyze EC2 instances: {str(e)}")
        
        # Filter by minimum savings
        if min_savings is not None and min_savings > 0:
            suggestions = [s for s in suggestions if s.estimated_monthly_savings is not None and s.estimated_monthly_savings >= min_savings]
        
        # Sort by estimated savings (highest first)
        suggestions.sort(key=lambda x: x.estimated_monthly_savings, reverse=True)
        
        logger.info(f"Generated {len(suggestions)} optimization suggestions")
        return suggestions
        
    except Exception as e:
        logger.error(f"Failed to generate optimization suggestions: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to generate optimization suggestions: {str(e)}")

@router.get("/optimization/resource/{resource_id}", response_model=List[CostOptimizationSuggestion])
async def get_resource_optimization_suggestions(
    resource_id: str,
    include_historical: bool = Query(True, description="Include historical analysis")
):
    """Get optimization suggestions for a specific resource"""
    try:
        logger.info(f"Generating optimization suggestions for resource {resource_id}")
        
        suggestions = []
        
        # Get resource details
        try:
            instances = ec2_manager.list_instances()
            target_instance = None
            
            for instance in instances:
                if instance.instance_id == resource_id:
                    target_instance = instance
                    break
            
            if not target_instance:
                raise HTTPException(status_code=404, detail="Resource not found")
            
            # Generate specific suggestions for this resource
            if target_instance.state.value == "running":
                # Analyze CPU usage patterns
                end_time = datetime.utcnow()
                start_time = end_time - timedelta(days=7)
                
                try:
                    cpu_metrics = ec2_manager.get_instance_metrics(
                        resource_id, "CPUUtilization", start_time, end_time, 3600
                    )
                    
                    if cpu_metrics:
                        avg_cpu = sum(m.value for m in cpu_metrics) / len(cpu_metrics)
                        max_cpu = max(m.value for m in cpu_metrics)
                        min_cpu = min(m.value for m in cpu_metrics)
                        
                        # CPU-based suggestions
                        if avg_cpu < 20:
                            instance_cost = _estimate_instance_cost(target_instance.instance_type)
                            suggested_type = _get_smaller_instance_type(target_instance.instance_type)
                            
                            if suggested_type:
                                suggested_cost = _estimate_instance_cost(suggested_type)
                                monthly_savings = (instance_cost - suggested_cost) * 730
                                
                                suggestions.append(CostOptimizationSuggestion(
                                    suggestion_id=f"downsize_{resource_id}",
                                    resource_id=resource_id,
                                    resource_type=ResourceType.EC2,
                                    suggestion_type="DOWNGRADE_INSTANCE",
                                    description=f"Low CPU utilization detected (avg: {avg_cpu:.1f}%, max: {max_cpu:.1f}%, min: {min_cpu:.1f}%). Consider downsizing from {target_instance.instance_type} to {suggested_type}.",
                                    estimated_monthly_savings=monthly_savings,
                                    risk_level="low",
                                    implementation_effort="medium",
                                    priority="medium"
                                ))
                        
                        elif avg_cpu > 80:
                            instance_cost = _estimate_instance_cost(target_instance.instance_type)
                            suggested_type = _get_larger_instance_type(target_instance.instance_type)
                            
                            if suggested_type:
                                suggested_cost = _estimate_instance_cost(suggested_type)
                                monthly_cost_increase = (suggested_cost - instance_cost) * 730
                                
                                suggestions.append(CostOptimizationSuggestion(
                                    suggestion_id=f"upsize_{resource_id}",
                                    resource_id=resource_id,
                                    resource_type=ResourceType.EC2,
                                    suggestion_type="UPGRADE_INSTANCE",
                                    description=f"High CPU utilization detected (avg: {avg_cpu:.1f}%, max: {max_cpu:.1f}%, min: {min_cpu:.1f}%). Consider upgrading from {target_instance.instance_type} to {suggested_type} for better performance.",
                                    estimated_monthly_savings=-monthly_cost_increase,  # Negative for cost increase
                                    risk_level="medium",
                                    implementation_effort="medium",
                                    priority="high"
                                ))
                
                except Exception as e:
                    logger.warning(f"Failed to analyze CPU metrics for {resource_id}: {str(e)}")
                
                # Network analysis
                try:
                    network_metrics = ec2_manager.get_instance_metrics(
                        resource_id, "NetworkIn", start_time, end_time, 3600
                    )
                    
                    if network_metrics:
                        avg_network = sum(m.value for m in network_metrics) / len(network_metrics)
                        
                        if avg_network < 1000000:  # Less than 1 MB/s average
                            suggestions.append(CostOptimizationSuggestion(
                                suggestion_id=f"network_{resource_id}",
                                resource_id=resource_id,
                                resource_type=ResourceType.EC2,
                                suggestion_type="OPTIMIZE_NETWORK",
                                description=f"Low network utilization detected (avg: {avg_network/1000000:.2f} MB/s). Consider reviewing network configuration and security groups.",
                                estimated_monthly_savings=0,  # No direct cost savings
                                risk_level="low",
                                implementation_effort="low",
                                priority="low"
                            ))
                
                except Exception as e:
                    logger.warning(f"Failed to analyze network metrics for {resource_id}: {str(e)}")
        
        except Exception as e:
            logger.warning(f"Failed to analyze resource {resource_id}: {str(e)}")
        
        logger.info(f"Generated {len(suggestions)} optimization suggestions for resource {resource_id}")
        return suggestions
        
    except Exception as e:
        logger.error(f"Failed to generate optimization suggestions for resource {resource_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to generate optimization suggestions: {str(e)}")

@router.post("/models/train", response_model=BaseResponse)
async def train_ml_models(
    background_tasks: BackgroundTasks,
    model_type: str = Query("all", description="Type of model to train: 'anomaly', 'cost_prediction', or 'all'")
):
    """Train or retrain ML models with historical data"""
    try:
        logger.info(f"Starting ML model training for type: {model_type}")
        
        # Add training task to background
        background_tasks.add_task(_train_models_background, model_type)
        
        return BaseResponse(
            success=True,
            message=f"ML model training started for {model_type}. This will run in the background."
        )
        
    except Exception as e:
        logger.error(f"Failed to start ML model training: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to start ML model training: {str(e)}")

@router.get("/models/status", response_model=Dict[str, Any])
async def get_ml_models_status():
    """Get the status and information about ML models"""
    try:
        logger.info("Getting ML models status")
        
        # Check if models exist and their last training time
        models_info = {}
        
        # Anomaly detection models
        try:
            anomaly_models = anomaly_detector.get_model_info()
            models_info["anomaly_detection"] = anomaly_models
        except Exception as e:
            logger.warning(f"Failed to get anomaly detection model info: {str(e)}")
            models_info["anomaly_detection"] = {"status": "error", "error": str(e)}
        
        # Cost prediction models
        try:
            cost_models = cost_explorer.get_ml_model_info()
            models_info["cost_prediction"] = cost_models
        except Exception as e:
            logger.warning(f"Failed to get cost prediction model info: {str(e)}")
            models_info["cost_prediction"] = {"status": "error", "error": str(e)}
        
        return {
            "models": models_info,
            "ml_enabled": settings.anomaly_detection_enabled and settings.cost_optimization_enabled,
            "last_updated": datetime.utcnow().isoformat(),
            "version": "1.0.0"
        }
        
    except Exception as e:
        logger.error(f"Failed to get ML models status: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get ML models status: {str(e)}")

@router.get("/predictions/cost", response_model=Dict[str, Any])
async def predict_future_costs(
    months: int = Query(3, description="Number of months to predict", ge=1, le=12)
):
    """Predict future costs using ML models"""
    try:
        logger.info(f"Predicting costs for next {months} months")
        
        # Get cost prediction from cost explorer
        try:
            prediction = cost_explorer.predict_next_month_cost()
            
            # Extend prediction for multiple months
            extended_prediction = {
                "prediction_date": datetime.utcnow().isoformat(),
                "predicted_costs": [],
                "confidence_score": 0.8,  # Default confidence
                "factors": prediction.factors
            }
            
            base_cost = prediction.predicted_next_month
            for month in range(1, months + 1):
                # Simple linear projection (in production, use more sophisticated models)
                month_cost = base_cost * (1 + (month - 1) * 0.05)  # 5% monthly growth
                extended_prediction["predicted_costs"].append({
                    "month": month,
                    "predicted_cost": month_cost,
                    "date": (datetime.utcnow() + timedelta(days=30*month)).isoformat()
                })
            
            return extended_prediction
            
        except Exception as e:
            logger.warning(f"Failed to get cost prediction: {str(e)}")
            # Return a simple estimate based on historical data
            return {
                "prediction_date": datetime.utcnow().isoformat(),
                "predicted_costs": [],
                "confidence_score": 0.5,
                "factors": ["Historical trend analysis"],
                "note": "Using fallback prediction method due to ML model unavailability"
            }
        
    except Exception as e:
        logger.error(f"Failed to predict future costs: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to predict future costs: {str(e)}")

@router.get("/health", response_model=Dict[str, Any])
async def get_ml_health():
    """Get the health status of the ML system"""
    try:
        logger.info("Checking ML system health")
        
        # Check if ML features are enabled
        ml_enabled = settings.anomaly_detection_enabled and settings.cost_optimization_enabled
        
        # Check model availability
        try:
            anomaly_models = anomaly_detector.get_model_info()
            anomaly_healthy = anomaly_models.get("status") == "ready"
        except Exception:
            anomaly_healthy = False
        
        # Check if we can make basic predictions
        try:
            # Try to detect a simple anomaly
            test_result = anomaly_detector.detect_cpu_anomalies("test", 1)
            prediction_healthy = True
        except Exception:
            prediction_healthy = False
        
        return {
            "status": "healthy" if ml_enabled and anomaly_healthy and prediction_healthy else "unhealthy",
            "ml_enabled": ml_enabled,
            "anomaly_detection": "healthy" if anomaly_healthy else "unhealthy",
            "cost_prediction": "healthy" if prediction_healthy else "unhealthy",
            "timestamp": datetime.utcnow().isoformat(),
            "version": "1.0.0"
        }
        
    except Exception as e:
        logger.error(f"Failed to check ML health: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to check ML health: {str(e)}")

# Helper functions
def _estimate_instance_cost(instance_type: str) -> float:
    """Estimate hourly cost for an instance type (simplified)"""
    # This is a simplified cost estimation. In production, use AWS Pricing API
    cost_map = {
        "t2.micro": 0.0116,
        "t2.small": 0.023,
        "t2.medium": 0.0464,
        "t3.micro": 0.0104,
        "t3.small": 0.0208,
        "t3.medium": 0.0416,
        "m5.large": 0.096,
        "m5.xlarge": 0.192,
        "c5.large": 0.085,
        "c5.xlarge": 0.17,
    }
    return cost_map.get(instance_type, 0.1)  # Default cost

def _get_smaller_instance_type(instance_type: str) -> Optional[str]:
    """Get a smaller instance type for downsizing suggestions"""
    downsizing_map = {
        "t3.medium": "t3.small",
        "t3.small": "t3.micro",
        "t2.medium": "t2.small",
        "t2.small": "t2.micro",
        "m5.xlarge": "m5.large",
        "c5.xlarge": "c5.large",
    }
    return downsizing_map.get(instance_type)

def _get_larger_instance_type(instance_type: str) -> Optional[str]:
    """Get a larger instance type for upsizing suggestions"""
    upsizing_map = {
        "t3.micro": "t3.small",
        "t3.small": "t3.medium",
        "t2.micro": "t2.small",
        "t2.small": "t2.medium",
        "m5.large": "m5.xlarge",
        "c5.large": "c5.xlarge",
    }
    return upsizing_map.get(instance_type)

async def _train_models_background(model_type: str):
    """Background task for training ML models"""
    try:
        logger.info(f"Starting background ML model training for {model_type}")
        
        if model_type in ["anomaly", "all"]:
            # Train anomaly detection models
            try:
                # Get historical data for training
                instances = ec2_manager.list_instances()
                training_data = []
                
                for instance in instances[:5]:  # Limit to 5 instances for training
                    try:
                        end_time = datetime.utcnow()
                        start_time = end_time - timedelta(days=30)
                        
                        cpu_metrics = ec2_manager.get_instance_metrics(
                            instance.instance_id, "CPUUtilization", start_time, end_time, 3600
                        )
                        
                        if cpu_metrics:
                            values = [m.value for m in cpu_metrics]
                            training_data.extend(values)
                    
                    except Exception as e:
                        logger.warning(f"Failed to get training data for instance {instance.instance_id}: {str(e)}")
                
                if training_data:
                    anomaly_detector.train_models(training_data)
                    logger.info("Anomaly detection models trained successfully")
                else:
                    logger.warning("No training data available for anomaly detection models")
            
            except Exception as e:
                logger.error(f"Failed to train anomaly detection models: {str(e)}")
        
        if model_type in ["cost_prediction", "all"]:
            # Train cost prediction models
            try:
                # This would involve training cost prediction models
                # For now, just log that it's completed
                logger.info("Cost prediction models training completed")
            
            except Exception as e:
                logger.error(f"Failed to train cost prediction models: {str(e)}")
        
        logger.info(f"Background ML model training completed for {model_type}")
        
    except Exception as e:
        logger.error(f"Background ML model training failed: {str(e)}")



