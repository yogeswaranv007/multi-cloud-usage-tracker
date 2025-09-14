"""
AI Insights Engine with Actionable Recommendations
"""
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from enum import Enum
import json

logger = logging.getLogger(__name__)

class RecommendationType(Enum):
    SCALE_UP = "SCALE_UP"
    SCALE_DOWN = "SCALE_DOWN"
    OPTIMIZE = "OPTIMIZE"
    INVESTIGATE = "INVESTIGATE"
    SCHEDULE = "SCHEDULE"
    SECURITY = "SECURITY"
    COST_SAVE = "COST_SAVE"

class RecommendationPriority(Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"

class InsightRecommendation:
    """AI-generated insight recommendation"""
    
    def __init__(self, 
                 recommendation_id: str,
                 title: str,
                 description: str,
                 recommendation_type: RecommendationType,
                 priority: RecommendationPriority,
                 resource_id: str,
                 resource_type: str,
                 estimated_impact: str,
                 implementation_effort: str,
                 confidence_score: float,
                 action_items: List[str],
                 related_metrics: Dict[str, Any],
                 created_at: datetime = None):
        self.recommendation_id = recommendation_id
        self.title = title
        self.description = description
        self.recommendation_type = recommendation_type
        self.priority = priority
        self.resource_id = resource_id
        self.resource_type = resource_type
        self.estimated_impact = estimated_impact
        self.implementation_effort = implementation_effort
        self.confidence_score = confidence_score
        self.action_items = action_items
        self.related_metrics = related_metrics
        self.created_at = created_at or datetime.utcnow()

class InsightsEngine:
    """AI-powered insights and recommendations engine"""
    
    def __init__(self):
        self.recommendations_storage = []
    
    def analyze_anomalies(self, anomalies: List[Dict[str, Any]]) -> List[InsightRecommendation]:
        """Analyze anomalies and generate actionable recommendations"""
        recommendations = []
        
        for anomaly in anomalies:
            try:
                rec = self._generate_anomaly_recommendation(anomaly)
                if rec:
                    recommendations.append(rec)
            except Exception as e:
                logger.error(f"Failed to generate recommendation for anomaly: {str(e)}")
        
        return recommendations
    
    def _generate_anomaly_recommendation(self, anomaly: Dict[str, Any]) -> Optional[InsightRecommendation]:
        """Generate recommendation for a specific anomaly"""
        anomaly_type = anomaly.get('anomaly_type', 'Unknown')
        instance_id = anomaly.get('instance_id', 'Unknown')
        score = anomaly.get('score', 0)
        current_value = anomaly.get('current_value', 0)
        predicted_value = anomaly.get('predicted_value', 0)
        
        # Determine recommendation type and priority based on anomaly
        if anomaly_type == 'CPUUtilization':
            return self._generate_cpu_recommendation(instance_id, score, current_value, predicted_value)
        elif anomaly_type == 'NetworkTraffic':
            return self._generate_network_recommendation(instance_id, score, current_value, predicted_value)
        elif anomaly_type == 'MemoryUtilization':
            return self._generate_memory_recommendation(instance_id, score, current_value, predicted_value)
        elif anomaly_type == 'CostAnomaly':
            return self._generate_cost_recommendation(instance_id, score, current_value, predicted_value)
        
        return None
    
    def _generate_cpu_recommendation(self, instance_id: str, score: float, current_value: float, predicted_value: float) -> InsightRecommendation:
        """Generate CPU-related recommendations"""
        if current_value > 90:
            return InsightRecommendation(
                recommendation_id=f"cpu_critical_{instance_id}_{int(datetime.utcnow().timestamp())}",
                title="🚨 Critical CPU Usage - Immediate Action Required",
                description=f"CPU utilization is critically high at {current_value:.1f}%, significantly above the predicted {predicted_value:.1f}%. This indicates potential performance issues or unexpected load.",
                recommendation_type=RecommendationType.INVESTIGATE,
                priority=RecommendationPriority.CRITICAL,
                resource_id=instance_id,
                resource_type="EC2",
                estimated_impact="High - System may become unresponsive",
                implementation_effort="Immediate",
                confidence_score=score,
                action_items=[
                    "Check application logs for errors or unusual activity",
                    "Monitor system processes and identify resource-intensive tasks",
                    "Consider scaling up instance type or adding more instances",
                    "Implement auto-scaling policies for traffic spikes",
                    "Review and optimize application code for performance"
                ],
                related_metrics={
                    "cpu_utilization": current_value,
                    "predicted_cpu": predicted_value,
                    "anomaly_score": score,
                    "timestamp": datetime.utcnow().isoformat()
                }
            )
        elif current_value > 80:
            return InsightRecommendation(
                recommendation_id=f"cpu_high_{instance_id}_{int(datetime.utcnow().timestamp())}",
                title="⚠️ High CPU Usage - Monitor and Optimize",
                description=f"CPU utilization is high at {current_value:.1f}%, above the predicted {predicted_value:.1f}%. Monitor closely and consider optimization.",
                recommendation_type=RecommendationType.OPTIMIZE,
                priority=RecommendationPriority.HIGH,
                resource_id=instance_id,
                resource_type="EC2",
                estimated_impact="Medium - May affect performance under load",
                implementation_effort="1-2 days",
                confidence_score=score,
                action_items=[
                    "Monitor CPU trends over the next few hours",
                    "Check for background processes consuming CPU",
                    "Consider implementing horizontal scaling",
                    "Review application performance and optimize bottlenecks",
                    "Set up CloudWatch alarms for CPU thresholds"
                ],
                related_metrics={
                    "cpu_utilization": current_value,
                    "predicted_cpu": predicted_value,
                    "anomaly_score": score,
                    "timestamp": datetime.utcnow().isoformat()
                }
            )
        else:
            return InsightRecommendation(
                recommendation_id=f"cpu_anomaly_{instance_id}_{int(datetime.utcnow().timestamp())}",
                title="ℹ️ CPU Usage Anomaly Detected",
                description=f"Unusual CPU pattern detected: {current_value:.1f}% vs predicted {predicted_value:.1f}%. This may indicate changes in usage patterns.",
                recommendation_type=RecommendationType.INVESTIGATE,
                priority=RecommendationPriority.MEDIUM,
                resource_id=instance_id,
                resource_type="EC2",
                estimated_impact="Low - Monitor for patterns",
                implementation_effort="Few hours",
                confidence_score=score,
                action_items=[
                    "Review recent deployments or configuration changes",
                    "Check if this aligns with expected business patterns",
                    "Monitor for recurring patterns",
                    "Update monitoring baselines if this is expected behavior"
                ],
                related_metrics={
                    "cpu_utilization": current_value,
                    "predicted_cpu": predicted_value,
                    "anomaly_score": score,
                    "timestamp": datetime.utcnow().isoformat()
                }
            )
    
    def _generate_network_recommendation(self, instance_id: str, score: float, current_value: float, predicted_value: float) -> InsightRecommendation:
        """Generate network-related recommendations"""
        if current_value > predicted_value * 2:
            return InsightRecommendation(
                recommendation_id=f"network_spike_{instance_id}_{int(datetime.utcnow().timestamp())}",
                title="🌐 Network Traffic Spike - Investigate Source",
                description=f"Network traffic is {current_value:,.0f} bytes, significantly higher than predicted {predicted_value:,.0f} bytes. This could indicate a DDoS attack, data leak, or legitimate traffic spike.",
                recommendation_type=RecommendationType.SECURITY,
                priority=RecommendationPriority.CRITICAL,
                resource_id=instance_id,
                resource_type="EC2",
                estimated_impact="High - Potential security or performance impact",
                implementation_effort="Immediate",
                confidence_score=score,
                action_items=[
                    "Check security groups and network ACLs for unusual access",
                    "Monitor for potential DDoS attacks or malicious traffic",
                    "Review application logs for data exfiltration attempts",
                    "Verify if this is expected traffic (e.g., backup, migration)",
                    "Consider implementing rate limiting or traffic filtering",
                    "Check CloudTrail logs for suspicious API calls"
                ],
                related_metrics={
                    "network_traffic": current_value,
                    "predicted_traffic": predicted_value,
                    "anomaly_score": score,
                    "timestamp": datetime.utcnow().isoformat()
                }
            )
        else:
            return InsightRecommendation(
                recommendation_id=f"network_anomaly_{instance_id}_{int(datetime.utcnow().timestamp())}",
                title="📊 Network Usage Anomaly",
                description=f"Network traffic pattern changed: {current_value:,.0f} bytes vs predicted {predicted_value:,.0f} bytes. Monitor for patterns.",
                recommendation_type=RecommendationType.INVESTIGATE,
                priority=RecommendationPriority.MEDIUM,
                resource_id=instance_id,
                resource_type="EC2",
                estimated_impact="Low - Monitor for patterns",
                implementation_effort="Few hours",
                confidence_score=score,
                action_items=[
                    "Check if this aligns with business activities",
                    "Review recent application changes",
                    "Monitor for recurring patterns",
                    "Update network monitoring baselines if expected"
                ],
                related_metrics={
                    "network_traffic": current_value,
                    "predicted_traffic": predicted_value,
                    "anomaly_score": score,
                    "timestamp": datetime.utcnow().isoformat()
                }
            )
    
    def _generate_memory_recommendation(self, instance_id: str, score: float, current_value: float, predicted_value: float) -> InsightRecommendation:
        """Generate memory-related recommendations"""
        if current_value > 90:
            return InsightRecommendation(
                recommendation_id=f"memory_critical_{instance_id}_{int(datetime.utcnow().timestamp())}",
                title="💾 Critical Memory Usage - Scale Up Required",
                description=f"Memory utilization is critically high at {current_value:.1f}%, above predicted {predicted_value:.1f}%. System may experience performance degradation.",
                recommendation_type=RecommendationType.SCALE_UP,
                priority=RecommendationPriority.CRITICAL,
                resource_id=instance_id,
                resource_type="EC2",
                estimated_impact="High - System may become unresponsive",
                implementation_effort="Immediate",
                confidence_score=score,
                action_items=[
                    "Scale up to a larger instance type immediately",
                    "Check for memory leaks in applications",
                    "Implement memory monitoring and alerting",
                    "Consider implementing horizontal scaling",
                    "Review application memory usage patterns"
                ],
                related_metrics={
                    "memory_utilization": current_value,
                    "predicted_memory": predicted_value,
                    "anomaly_score": score,
                    "timestamp": datetime.utcnow().isoformat()
                }
            )
        else:
            return InsightRecommendation(
                recommendation_id=f"memory_anomaly_{instance_id}_{int(datetime.utcnow().timestamp())}",
                title="📈 Memory Usage Anomaly",
                description=f"Memory usage pattern changed: {current_value:.1f}% vs predicted {predicted_value:.1f}%. Monitor for trends.",
                recommendation_type=RecommendationType.INVESTIGATE,
                priority=RecommendationPriority.MEDIUM,
                resource_id=instance_id,
                resource_type="EC2",
                estimated_impact="Low - Monitor for patterns",
                implementation_effort="Few hours",
                confidence_score=score,
                action_items=[
                    "Monitor memory trends over time",
                    "Check for application changes affecting memory usage",
                    "Review garbage collection patterns",
                    "Consider memory optimization if trend continues"
                ],
                related_metrics={
                    "memory_utilization": current_value,
                    "predicted_memory": predicted_value,
                    "anomaly_score": score,
                    "timestamp": datetime.utcnow().isoformat()
                }
            )
    
    def _generate_cost_recommendation(self, instance_id: str, score: float, current_value: float, predicted_value: float) -> InsightRecommendation:
        """Generate cost-related recommendations"""
        if current_value > predicted_value * 1.5:
            return InsightRecommendation(
                recommendation_id=f"cost_spike_{instance_id}_{int(datetime.utcnow().timestamp())}",
                title="💰 Unexpected Cost Increase - Review Usage",
                description=f"Cost has increased to ${current_value:.2f}, significantly above predicted ${predicted_value:.2f}. This may indicate unexpected resource usage or pricing changes.",
                recommendation_type=RecommendationType.COST_SAVE,
                priority=RecommendationPriority.HIGH,
                resource_id=instance_id,
                resource_type="Cost",
                estimated_impact="Medium - Budget impact",
                implementation_effort="1-2 days",
                confidence_score=score,
                action_items=[
                    "Review AWS Cost Explorer for detailed breakdown",
                    "Check for unexpected resource usage or scaling",
                    "Verify pricing changes or new services",
                    "Implement cost monitoring and alerting",
                    "Consider reserved instances for predictable workloads",
                    "Review and optimize resource allocation"
                ],
                related_metrics={
                    "current_cost": current_value,
                    "predicted_cost": predicted_value,
                    "anomaly_score": score,
                    "timestamp": datetime.utcnow().isoformat()
                }
            )
        else:
            return InsightRecommendation(
                recommendation_id=f"cost_anomaly_{instance_id}_{int(datetime.utcnow().timestamp())}",
                title="📊 Cost Pattern Change",
                description=f"Cost pattern changed: ${current_value:.2f} vs predicted ${predicted_value:.2f}. Monitor for trends.",
                recommendation_type=RecommendationType.INVESTIGATE,
                priority=RecommendationPriority.MEDIUM,
                resource_id=instance_id,
                resource_type="Cost",
                estimated_impact="Low - Monitor for patterns",
                implementation_effort="Few hours",
                confidence_score=score,
                action_items=[
                    "Review recent changes in resource usage",
                    "Check for new services or features",
                    "Monitor cost trends over time",
                    "Update cost forecasting models if needed"
                ],
                related_metrics={
                    "current_cost": current_value,
                    "predicted_cost": predicted_value,
                    "anomaly_score": score,
                    "timestamp": datetime.utcnow().isoformat()
                }
            )
    
    def generate_optimization_recommendations(self, instances: List[Dict[str, Any]]) -> List[InsightRecommendation]:
        """Generate optimization recommendations based on resource usage patterns"""
        recommendations = []
        
        for instance in instances:
            try:
                # Analyze instance metrics and generate recommendations
                cpu_util = instance.get('cpu_utilization', 0)
                memory_util = instance.get('memory_utilization', 0)
                instance_type = instance.get('instance_type', 'Unknown')
                
                # CPU-based recommendations
                if cpu_util < 20:
                    recommendations.append(InsightRecommendation(
                        recommendation_id=f"cpu_optimize_{instance['instance_id']}_{int(datetime.utcnow().timestamp())}",
                        title="💡 CPU Optimization Opportunity",
                        description=f"Instance {instance['instance_id']} shows low CPU utilization ({cpu_util:.1f}%). Consider downsizing to save costs.",
                        recommendation_type=RecommendationType.SCALE_DOWN,
                        priority=RecommendationPriority.MEDIUM,
                        resource_id=instance['instance_id'],
                        resource_type="EC2",
                        estimated_impact="Cost savings of 30-50%",
                        implementation_effort="1-2 days",
                        confidence_score=0.8,
                        action_items=[
                            f"Analyze CPU patterns over 7-14 days",
                            f"Consider downsizing from {instance_type} to smaller instance",
                            "Implement auto-scaling for variable workloads",
                            "Set up monitoring to track performance after change"
                        ],
                        related_metrics={
                            "cpu_utilization": cpu_util,
                            "instance_type": instance_type,
                            "timestamp": datetime.utcnow().isoformat()
                        }
                    ))
                
                # Memory-based recommendations
                if memory_util > 80:
                    recommendations.append(InsightRecommendation(
                        recommendation_id=f"memory_scale_{instance['instance_id']}_{int(datetime.utcnow().timestamp())}",
                        title="🚀 Memory Scaling Recommendation",
                        description=f"Instance {instance['instance_id']} shows high memory utilization ({memory_util:.1f}%). Consider scaling up for better performance.",
                        recommendation_type=RecommendationType.SCALE_UP,
                        priority=RecommendationPriority.HIGH,
                        resource_id=instance['instance_id'],
                        resource_type="EC2",
                        estimated_impact="Improved performance and stability",
                        implementation_effort="Few hours",
                        confidence_score=0.9,
                        action_items=[
                            "Scale up to next instance type with more memory",
                            "Monitor performance after scaling",
                            "Check for memory leaks in applications",
                            "Implement memory monitoring and alerting"
                        ],
                        related_metrics={
                            "memory_utilization": memory_util,
                            "instance_type": instance_type,
                            "timestamp": datetime.utcnow().isoformat()
                        }
                    ))
                
            except Exception as e:
                logger.error(f"Failed to generate optimization recommendation for instance {instance.get('instance_id', 'Unknown')}: {str(e)}")
        
        return recommendations
    
    def get_recommendations(self, 
                          resource_id: Optional[str] = None,
                          recommendation_type: Optional[RecommendationType] = None,
                          priority: Optional[RecommendationPriority] = None,
                          limit: int = 50) -> List[InsightRecommendation]:
        """Get recommendations with optional filtering"""
        recommendations = self.recommendations_storage.copy()
        
        if resource_id:
            recommendations = [r for r in recommendations if r.resource_id == resource_id]
        
        if recommendation_type:
            recommendations = [r for r in recommendations if r.recommendation_type == recommendation_type]
        
        if priority:
            recommendations = [r for r in recommendations if r.priority == priority]
        
        # Sort by priority and created_at
        priority_order = {RecommendationPriority.CRITICAL: 4, RecommendationPriority.HIGH: 3, 
                         RecommendationPriority.MEDIUM: 2, RecommendationPriority.LOW: 1}
        recommendations.sort(key=lambda x: (priority_order.get(x.priority, 0), x.created_at), reverse=True)
        
        return recommendations[:limit]
    
    def store_recommendation(self, recommendation: InsightRecommendation):
        """Store a recommendation"""
        self.recommendations_storage.append(recommendation)
        logger.info(f"Stored recommendation: {recommendation.recommendation_id}")
    
    def get_recommendation_stats(self) -> Dict[str, Any]:
        """Get recommendation statistics"""
        total = len(self.recommendations_storage)
        by_type = {}
        by_priority = {}
        
        for rec in self.recommendations_storage:
            rec_type = rec.recommendation_type.value
            priority = rec.priority.value
            
            by_type[rec_type] = by_type.get(rec_type, 0) + 1
            by_priority[priority] = by_priority.get(priority, 0) + 1
        
        return {
            'total_recommendations': total,
            'by_type': by_type,
            'by_priority': by_priority,
            'last_updated': datetime.utcnow().isoformat()
        }

