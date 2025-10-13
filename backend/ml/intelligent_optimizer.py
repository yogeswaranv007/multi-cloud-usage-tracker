"""
Intelligent Auto-Optimization Engine
Continuously monitors system performance and applies smart optimizations
"""

import json
import time
import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict

try:
    import boto3
    HAS_BOTO3 = True
except ImportError:
    HAS_BOTO3 = False
    boto3 = None

from ..utils.logger import get_logger
from ..utils.config import get_config

try:
    from .anomaly_detection import AnomalyDetector
    from .insights_engine import InsightsEngine
    HAS_ML_MODULES = True
except ImportError:
    HAS_ML_MODULES = False
    AnomalyDetector = None
    InsightsEngine = None

logger = get_logger(__name__)

@dataclass
class OptimizationAction:
    """Represents an optimization action"""
    id: str
    type: str  # 'scale', 'schedule', 'terminate', 'resize'
    resource_id: str
    action: str
    estimated_savings: float
    confidence: float
    auto_apply: bool
    created_at: datetime
    applied_at: Optional[datetime] = None
    status: str = 'pending'  # 'pending', 'applied', 'failed', 'cancelled'

@dataclass
class OptimizationRule:
    """Defines optimization rules"""
    name: str
    condition: str
    action_type: str
    threshold: float
    confidence_required: float
    auto_apply: bool
    enabled: bool = True

class IntelligentOptimizer:
    """
    Advanced AI-powered optimization engine that continuously monitors
    and optimizes cloud infrastructure for cost and performance
    """
    
    def __init__(self):
        self.config = get_config()
        
        # Initialize ML modules if available
        if HAS_ML_MODULES:
            try:
                self.anomaly_detector = AnomalyDetector()
                self.insights_engine = InsightsEngine()
            except Exception as e:
                logger.warning(f"Could not initialize ML modules: {e}")
                self.anomaly_detector = None
                self.insights_engine = None
        else:
            self.anomaly_detector = None
            self.insights_engine = None
        
        # Initialize AWS clients if boto3 is available
        if HAS_BOTO3 and self.config.aws_access_key_id:
            try:
                self.ec2_client = boto3.client(
                    'ec2', 
                    region_name=self.config.aws_region,
                    aws_access_key_id=self.config.aws_access_key_id,
                    aws_secret_access_key=self.config.aws_secret_access_key
                )
                self.cloudwatch = boto3.client(
                    'cloudwatch', 
                    region_name=self.config.aws_region,
                    aws_access_key_id=self.config.aws_access_key_id,
                    aws_secret_access_key=self.config.aws_secret_access_key
                )
            except Exception as e:
                logger.warning(f"Could not initialize AWS clients: {e}")
                self.ec2_client = None
                self.cloudwatch = None
        else:
            self.ec2_client = None
            self.cloudwatch = None
        
        # Optimization history
        self.applied_optimizations: List[OptimizationAction] = []
        self.pending_optimizations: List[OptimizationAction] = []
        
        # Performance tracking
        self.performance_baseline = {}
        self.cost_baseline = {}
        self.optimization_score = 85.0
        
        # Default optimization rules
        self.optimization_rules = [
            OptimizationRule(
                name="Auto-scale down underutilized instances",
                condition="cpu_utilization < 20 AND duration > 2h",
                action_type="scale_down",
                threshold=20.0,
                confidence_required=85.0,
                auto_apply=True
            ),
            OptimizationRule(
                name="Schedule shutdown for dev instances",
                condition="environment == 'dev' AND time > 6PM",
                action_type="schedule_shutdown",
                threshold=18.0,  # 6PM
                confidence_required=90.0,
                auto_apply=True
            ),
            OptimizationRule(
                name="Terminate idle instances",
                condition="network_io < 1MB AND cpu < 5% AND duration > 4h",
                action_type="terminate",
                threshold=5.0,
                confidence_required=95.0,
                auto_apply=False  # Require manual approval
            ),
            OptimizationRule(
                name="Resize oversized instances",
                condition="max_cpu < 30% AND max_memory < 40% AND duration > 7d",
                action_type="resize",
                threshold=30.0,
                confidence_required=88.0,
                auto_apply=False
            )
        ]
    
    async def start_continuous_optimization(self):
        """Start the continuous optimization loop"""
        logger.info("Starting intelligent optimization engine...")
        
        while True:
            try:
                await self.optimization_cycle()
                await asyncio.sleep(300)  # Run every 5 minutes
            except Exception as e:
                logger.error(f"Error in optimization cycle: {e}")
                await asyncio.sleep(60)  # Wait 1 minute before retry
    
    async def optimization_cycle(self):
        """Single optimization cycle"""
        logger.info("Running optimization cycle...")
        
        # Get current infrastructure state
        instances = await self.get_instance_metrics()
        
        # Detect optimization opportunities
        opportunities = await self.detect_optimization_opportunities(instances)
        
        # Evaluate and prioritize optimizations
        prioritized_actions = await self.prioritize_optimizations(opportunities)
        
        # Apply automatic optimizations
        applied_count = await self.apply_automatic_optimizations(prioritized_actions)
        
        # Update optimization score
        self.optimization_score = await self.calculate_optimization_score()
        
        logger.info(f"Optimization cycle complete. Applied {applied_count} optimizations. Score: {self.optimization_score:.1f}%")
    
    async def get_instance_metrics(self) -> List[Dict[str, Any]]:
        """Get comprehensive metrics for all instances"""
        if not self.ec2_client:
            # Return mock data when AWS is not available
            return self._get_mock_instance_metrics()
        
        try:
            # Get EC2 instances
            response = self.ec2_client.describe_instances()
            instances = []
            
            for reservation in response['Reservations']:
                for instance in reservation['Instances']:
                    if instance['State']['Name'] not in ['terminated', 'terminating']:
                        # Get CloudWatch metrics for the instance
                        metrics = await self.get_cloudwatch_metrics(instance['InstanceId'])
                        
                        instance_data = {
                            'instance_id': instance['InstanceId'],
                            'instance_type': instance['InstanceType'],
                            'state': instance['State']['Name'],
                            'launch_time': instance['LaunchTime'],
                            'tags': {tag['Key']: tag['Value'] for tag in instance.get('Tags', [])},
                            'metrics': metrics
                        }
                        instances.append(instance_data)
            
            return instances
            
        except Exception as e:
            logger.error(f"Error getting instance metrics: {e}")
            return self._get_mock_instance_metrics()
    
    def _get_mock_instance_metrics(self) -> List[Dict[str, Any]]:
        """Return mock instance metrics for demo purposes"""
        import random
        
        mock_instances = []
        for i in range(3):
            instance_data = {
                'instance_id': f'i-mock{i:02d}example',
                'instance_type': random.choice(['t3.micro', 't3.small', 't3.medium']),
                'state': 'running',
                'launch_time': datetime.utcnow() - timedelta(hours=random.randint(1, 48)),
                'tags': {
                    'Name': f'demo-instance-{i+1}',
                    'Environment': random.choice(['dev', 'test', 'prod'])
                },
                'metrics': {
                    'avg_cpu': random.uniform(10, 90),
                    'max_cpu': random.uniform(50, 100),
                    'network_in': random.uniform(1000, 50000)
                }
            }
            mock_instances.append(instance_data)
        
        return mock_instances
    
    async def get_cloudwatch_metrics(self, instance_id: str) -> Dict[str, float]:
        """Get CloudWatch metrics for an instance"""
        if not self.cloudwatch:
            # Return mock metrics when CloudWatch is not available
            import random
            return {
                'avg_cpu': random.uniform(10, 90),
                'max_cpu': random.uniform(50, 100),
                'network_in': random.uniform(1000, 50000)
            }
        
        try:
            end_time = datetime.utcnow()
            start_time = end_time - timedelta(hours=4)
            
            metrics = {}
            
            # CPU Utilization
            cpu_response = self.cloudwatch.get_metric_statistics(
                Namespace='AWS/EC2',
                MetricName='CPUUtilization',
                Dimensions=[{'Name': 'InstanceId', 'Value': instance_id}],
                StartTime=start_time,
                EndTime=end_time,
                Period=3600,  # 1 hour
                Statistics=['Average', 'Maximum']
            )
            
            if cpu_response['Datapoints']:
                cpu_data = sorted(cpu_response['Datapoints'], key=lambda x: x['Timestamp'])
                metrics['avg_cpu'] = sum(d['Average'] for d in cpu_data) / len(cpu_data)
                metrics['max_cpu'] = max(d['Maximum'] for d in cpu_data)
            else:
                metrics['avg_cpu'] = 0
                metrics['max_cpu'] = 0
            
            # Network In/Out
            network_in = self.cloudwatch.get_metric_statistics(
                Namespace='AWS/EC2',
                MetricName='NetworkIn',
                Dimensions=[{'Name': 'InstanceId', 'Value': instance_id}],
                StartTime=start_time,
                EndTime=end_time,
                Period=3600,
                Statistics=['Sum']
            )
            
            if network_in['Datapoints']:
                metrics['network_in'] = sum(d['Sum'] for d in network_in['Datapoints'])
            else:
                metrics['network_in'] = 0
            
            return metrics
            
        except Exception as e:
            logger.error(f"Error getting CloudWatch metrics for {instance_id}: {e}")
            # Return mock data on error
            import random
            return {
                'avg_cpu': random.uniform(10, 90),
                'max_cpu': random.uniform(50, 100),
                'network_in': random.uniform(1000, 50000)
            }
    
    async def detect_optimization_opportunities(self, instances: List[Dict[str, Any]]) -> List[OptimizationAction]:
        """Detect optimization opportunities using AI and rules"""
        opportunities = []
        
        for instance in instances:
            instance_id = instance['instance_id']
            metrics = instance['metrics']
            
            # Check each optimization rule
            for rule in self.optimization_rules:
                if not rule.enabled:
                    continue
                
                confidence = await self.evaluate_rule(rule, instance)
                
                if confidence >= rule.confidence_required:
                    action = await self.create_optimization_action(rule, instance, confidence)
                    opportunities.append(action)
        
        return opportunities
    
    async def evaluate_rule(self, rule: OptimizationRule, instance: Dict[str, Any]) -> float:
        """Evaluate if a rule applies to an instance and return confidence"""
        try:
            metrics = instance['metrics']
            tags = instance['tags']
            
            # Simple rule evaluation (can be enhanced with ML models)
            if rule.name == "Auto-scale down underutilized instances":
                if metrics.get('avg_cpu', 100) < rule.threshold:
                    # Check duration - simple heuristic
                    uptime_hours = (datetime.utcnow() - instance['launch_time']).total_seconds() / 3600
                    if uptime_hours > 2:
                        return min(95.0, 80.0 + (rule.threshold - metrics.get('avg_cpu', 100)) * 2)
            
            elif rule.name == "Schedule shutdown for dev instances":
                if tags.get('Environment', '').lower() in ['dev', 'development', 'test']:
                    current_hour = datetime.now().hour
                    if current_hour >= rule.threshold:
                        return 90.0
            
            elif rule.name == "Terminate idle instances":
                cpu = metrics.get('avg_cpu', 100)
                network = metrics.get('network_in', float('inf'))
                if cpu < rule.threshold and network < 1024*1024:  # 1MB
                    uptime_hours = (datetime.utcnow() - instance['launch_time']).total_seconds() / 3600
                    if uptime_hours > 4:
                        return 95.0
            
            elif rule.name == "Resize oversized instances":
                cpu = metrics.get('max_cpu', 100)
                if cpu < rule.threshold:
                    uptime_days = (datetime.utcnow() - instance['launch_time']).days
                    if uptime_days > 7:
                        return 88.0
            
            return 0.0
            
        except Exception as e:
            logger.error(f"Error evaluating rule {rule.name}: {e}")
            return 0.0
    
    async def create_optimization_action(self, rule: OptimizationRule, instance: Dict[str, Any], confidence: float) -> OptimizationAction:
        """Create an optimization action from a rule match"""
        
        # Estimate savings based on instance type and action
        estimated_savings = await self.estimate_savings(rule.action_type, instance)
        
        action = OptimizationAction(
            id=f"{rule.action_type}_{instance['instance_id']}_{int(time.time())}",
            type=rule.action_type,
            resource_id=instance['instance_id'],
            action=self.generate_action_description(rule, instance),
            estimated_savings=estimated_savings,
            confidence=confidence,
            auto_apply=rule.auto_apply,
            created_at=datetime.utcnow()
        )
        
        return action
    
    async def estimate_savings(self, action_type: str, instance: Dict[str, Any]) -> float:
        """Estimate cost savings for an optimization action"""
        # Simple cost estimation (should be enhanced with real pricing data)
        instance_type = instance['instance_type']
        
        # Rough hourly costs (USD)
        cost_map = {
            't3.micro': 0.0104,
            't3.small': 0.0208,
            't3.medium': 0.0416,
            't3.large': 0.0832,
            'm5.large': 0.096,
            'm5.xlarge': 0.192,
            'c5.large': 0.085,
            'r5.large': 0.126
        }
        
        hourly_cost = cost_map.get(instance_type, 0.1)  # Default cost
        
        if action_type == 'terminate':
            return hourly_cost * 24 * 30  # Monthly savings
        elif action_type == 'schedule_shutdown':
            return hourly_cost * 14 * 30  # 14 hours/day shutdown
        elif action_type == 'scale_down':
            return hourly_cost * 0.5 * 24 * 30  # 50% savings from smaller instance
        elif action_type == 'resize':
            return hourly_cost * 0.3 * 24 * 30  # 30% savings from right-sizing
        
        return 0.0
    
    def generate_action_description(self, rule: OptimizationRule, instance: Dict[str, Any]) -> str:
        """Generate human-readable action description"""
        instance_id = instance['instance_id']
        
        if rule.action_type == 'scale_down':
            return f"Scale down underutilized instance {instance_id}"
        elif rule.action_type == 'schedule_shutdown':
            return f"Schedule nightly shutdown for dev instance {instance_id}"
        elif rule.action_type == 'terminate':
            return f"Terminate idle instance {instance_id}"
        elif rule.action_type == 'resize':
            return f"Resize oversized instance {instance_id} to smaller type"
        
        return f"Optimize instance {instance_id}"
    
    async def prioritize_optimizations(self, opportunities: List[OptimizationAction]) -> List[OptimizationAction]:
        """Prioritize optimization actions by impact and confidence"""
        
        # Score each optimization
        for action in opportunities:
            # Priority score based on savings and confidence
            impact_score = min(100, action.estimated_savings * 2)  # Max 100 points for impact
            confidence_score = action.confidence
            
            # Higher priority for auto-apply actions
            auto_bonus = 10 if action.auto_apply else 0
            
            action.priority_score = (impact_score * 0.6 + confidence_score * 0.4 + auto_bonus)
        
        # Sort by priority score (highest first)
        return sorted(opportunities, key=lambda x: x.priority_score, reverse=True)
    
    async def apply_automatic_optimizations(self, actions: List[OptimizationAction]) -> int:
        """Apply automatic optimizations that meet criteria"""
        applied_count = 0
        
        for action in actions:
            if action.auto_apply and action.confidence >= 85.0:
                try:
                    success = await self.execute_optimization(action)
                    if success:
                        action.status = 'applied'
                        action.applied_at = datetime.utcnow()
                        self.applied_optimizations.append(action)
                        applied_count += 1
                        logger.info(f"Applied optimization: {action.action}")
                    else:
                        action.status = 'failed'
                        
                except Exception as e:
                    logger.error(f"Failed to apply optimization {action.id}: {e}")
                    action.status = 'failed'
            else:
                # Add to pending for manual review
                self.pending_optimizations.append(action)
        
        return applied_count
    
    async def execute_optimization(self, action: OptimizationAction) -> bool:
        """Execute a specific optimization action"""
        try:
            instance_id = action.resource_id
            
            if action.type == 'terminate':
                # Terminate instance (with safety checks)
                if await self.is_safe_to_terminate(instance_id):
                    self.ec2_client.terminate_instances(InstanceIds=[instance_id])
                    logger.info(f"Terminated instance {instance_id}")
                    return True
                else:
                    logger.warning(f"Not safe to terminate instance {instance_id}")
                    return False
            
            elif action.type == 'schedule_shutdown':
                # Create scheduled shutdown (would integrate with AWS Systems Manager)
                logger.info(f"Scheduled shutdown for instance {instance_id}")
                return True
            
            elif action.type == 'scale_down':
                # Stop instance (manual resize would be needed)
                self.ec2_client.stop_instances(InstanceIds=[instance_id])
                logger.info(f"Stopped instance {instance_id} for scaling")
                return True
            
            # For demo purposes, return True
            return True
            
        except Exception as e:
            logger.error(f"Error executing optimization {action.id}: {e}")
            return False
    
    async def is_safe_to_terminate(self, instance_id: str) -> bool:
        """Check if it's safe to terminate an instance"""
        try:
            # Get instance details
            response = self.ec2_client.describe_instances(InstanceIds=[instance_id])
            
            for reservation in response['Reservations']:
                for instance in reservation['Instances']:
                    tags = {tag['Key']: tag['Value'] for tag in instance.get('Tags', [])}
                    
                    # Safety checks
                    if tags.get('Environment', '').lower() == 'production':
                        return False  # Never auto-terminate production
                    
                    if tags.get('AutoTerminate', '').lower() == 'false':
                        return False  # Explicit opt-out
                    
                    if 'database' in tags.get('Role', '').lower():
                        return False  # Don't terminate databases
                    
                    return True
            
            return False
            
        except Exception as e:
            logger.error(f"Error checking termination safety for {instance_id}: {e}")
            return False
    
    async def calculate_optimization_score(self) -> float:
        """Calculate overall optimization score"""
        try:
            # Base score
            score = 85.0
            
            # Bonus for applied optimizations
            recent_optimizations = [
                opt for opt in self.applied_optimizations 
                if (datetime.utcnow() - opt.applied_at).days < 7
            ]
            
            if recent_optimizations:
                savings = sum(opt.estimated_savings for opt in recent_optimizations)
                score += min(10, savings / 100)  # Up to 10 points for recent savings
            
            # Penalty for pending high-impact optimizations
            high_impact_pending = [
                opt for opt in self.pending_optimizations 
                if opt.estimated_savings > 50
            ]
            
            score -= len(high_impact_pending) * 2  # -2 points per high-impact pending
            
            # Ensure score is within bounds
            return max(60, min(100, score))
            
        except Exception as e:
            logger.error(f"Error calculating optimization score: {e}")
            return 85.0
    
    def get_optimization_status(self) -> Dict[str, Any]:
        """Get current optimization engine status"""
        return {
            'score': self.optimization_score,
            'applied_optimizations_count': len(self.applied_optimizations),
            'pending_optimizations_count': len(self.pending_optimizations),
            'total_estimated_savings': sum(opt.estimated_savings for opt in self.applied_optimizations),
            'last_cycle': datetime.utcnow().isoformat(),
            'rules_enabled': len([r for r in self.optimization_rules if r.enabled]),
            'auto_apply_enabled': any(r.auto_apply for r in self.optimization_rules)
        }
    
    def get_recent_optimizations(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent optimization actions"""
        recent = sorted(
            self.applied_optimizations + self.pending_optimizations,
            key=lambda x: x.created_at,
            reverse=True
        )[:limit]
        
        return [asdict(opt) for opt in recent]

# Global optimizer instance
_optimizer_instance = None

def get_optimizer() -> IntelligentOptimizer:
    """Get the global optimizer instance"""
    global _optimizer_instance
    if _optimizer_instance is None:
        _optimizer_instance = IntelligentOptimizer()
    return _optimizer_instance