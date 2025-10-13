# backend/aws/cost_explorer.py
import boto3
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import json
from ..utils.aws_client import get_aws_client
from ..utils.logger import get_logger, log_aws_operation
from ..models.schemas import CostData, CostOptimizationSuggestion, CostAlert, CostPrediction, ResourceType

logger = get_logger("cost_explorer")

class CostExplorer:
    """Manages AWS cost analysis and optimization recommendations"""
    
    def __init__(self):
        self.ce_client = get_aws_client('ce')
        self.ec2_client = get_aws_client('ec2')
        self.cloudwatch_client = get_aws_client('cloudwatch')

    def _sanitize_cost(self, value: float) -> float:
        """Clamp tiny negative values to zero to avoid validation errors."""
        if abs(value) < 1e-5:  # Increased threshold to catch more edge cases
            return 0.0
        return max(0.0, value)  # Ensure non-negative

    def _format_aws_dates(self, start_date: datetime, end_date: datetime, granularity: str) -> dict:
        """Return properly formatted AWS Cost Explorer TimePeriod.
        - DAILY/MONTHLY: dates in YYYY-MM-DD
        - HOURLY: timestamps in YYYY-MM-DDThh:mm:ssZ
        """
        gran = (granularity or 'DAILY').upper()
        if gran == 'HOURLY':
            # Use inclusive start and exclusive end; CE expects UTC timestamps
            return {
                'Start': start_date.strftime('%Y-%m-%dT%H:%M:%SZ'),
                'End': end_date.strftime('%Y-%m-%dT%H:%M:%SZ')
            }
        else:
            return {
                'Start': start_date.strftime('%Y-%m-%d'),
                'End': (end_date + timedelta(days=1)).strftime('%Y-%m-%d')  # AWS exclusive end date
            }
    
    @log_aws_operation("CostExplorer", "get_cost_and_usage")
    def get_cost_and_usage(self, start_date: datetime, end_date: datetime, 
                          granularity: str = 'DAILY') -> List[CostData]:
        """Get cost and usage data for the specified time period"""
        try:
            try:
                response = self.ce_client.get_cost_and_usage(
                    TimePeriod=self._format_aws_dates(start_date, end_date, granularity),
                    Granularity=granularity,
                    Metrics=['UnblendedCost'],
                    GroupBy=[
                        {'Type': 'DIMENSION', 'Key': 'SERVICE'},
                        {'Type': 'DIMENSION', 'Key': 'REGION'}
                    ]
                )
            except Exception as api_error:
                msg = str(api_error)
                # Fallback when HOURLY is not enabled on payer account
                if granularity.upper() == 'HOURLY' and ('AccessDeniedException' in msg and 'Hourly data granularity' in msg):
                    logger.warning("Hourly granularity not enabled. Falling back to DAILY granularity for cost data.")
                    return self.get_cost_and_usage(start_date, end_date, 'DAILY')
                # Re-raise other errors
                raise
            
            cost_data = []
            for result in response['ResultsByTime']:
                date = datetime.strptime(result['TimePeriod']['Start'], '%Y-%m-%d')
                
                for group in result['Groups']:
                    keys = group['Keys']
                    service = keys[0] if keys else 'Unknown'
                    region = keys[1] if len(keys) > 1 else 'Unknown'
                    
                    raw_cost = float(group['Metrics']['UnblendedCost']['Amount'])
                    cost = self._sanitize_cost(raw_cost)
                    
                    cost_record = CostData(
                        service=service,
                        cost=cost,
                        currency=group['Metrics']['UnblendedCost']['Unit'],
                        date=date,
                        region=region if region != 'Unknown' else None
                    )
                    cost_data.append(cost_record)
            
            logger.info(f"Retrieved cost data for {len(cost_data)} records")
            return cost_data
            
        except Exception as e:
            logger.error(f"Failed to get cost and usage data: {str(e)}")
            # Only return demo data if AWS credentials are not configured
            if "Unable to locate credentials" in str(e) or "InvalidUserID.NotFound" in str(e):
                logger.info("AWS credentials not available, returning demo cost data")
                return self._get_demo_cost_data(days)
            else:
                # For other AWS errors, return empty list
                logger.warning("AWS Cost Explorer error, returning empty cost data")
                return []
    
    def get_monthly_costs(self, months: int = 6) -> List[float]:
        """Get monthly costs for the last N months"""
        try:
            end_date = datetime.utcnow()
            start_date = end_date - timedelta(days=months * 30)
            
            cost_data = self.get_cost_and_usage(start_date, end_date, 'MONTHLY')
            
            # Group by month and sum costs
            monthly_costs = {}
            for record in cost_data:
                month_key = record.date.strftime('%Y-%m')
                monthly_costs[month_key] = monthly_costs.get(month_key, 0) + record.cost
            
            # Return sorted list of costs
            sorted_months = sorted(monthly_costs.keys())
            return [monthly_costs[month] for month in sorted_months]
            
        except Exception as e:
            logger.error(f"Failed to get monthly costs: {str(e)}")
            return []
    
    def get_cost_by_service(self, days: int = 30) -> Dict[str, float]:
        """Get costs grouped by AWS service for the last N days"""
        try:
            end_date = datetime.utcnow()
            start_date = end_date - timedelta(days=days)
            
            cost_data = self.get_cost_and_usage(start_date, end_date, 'DAILY')
            
            service_costs = {}
            for record in cost_data:
                service = record.service
                service_costs[service] = service_costs.get(service, 0) + record.cost
            
            logger.info(f"Retrieved costs for {len(service_costs)} services")
            return service_costs
            
        except Exception as e:
            logger.error(f"Failed to get cost by service: {str(e)}")
            return {}
    
    def get_cost_by_region(self, days: int = 30) -> Dict[str, float]:
        """Get costs grouped by AWS region for the last N days"""
        try:
            end_date = datetime.utcnow()
            start_date = end_date - timedelta(days=days)
            
            cost_data = self.get_cost_and_usage(start_date, end_date, 'DAILY')
            
            region_costs = {}
            for record in cost_data:
                region = record.region or 'Unknown'
                region_costs[region] = region_costs.get(region, 0) + record.cost
            
            logger.info(f"Retrieved costs for {len(region_costs)} regions")
            return region_costs
            
        except Exception as e:
            logger.error(f"Failed to get cost by region: {str(e)}")
            return {}
    
    def get_cost_trends(self, days: int = 90) -> Dict[str, Any]:
        """Analyze cost trends and patterns"""
        try:
            end_date = datetime.utcnow()
            start_date = end_date - timedelta(days=days)
            
            cost_data = self.get_cost_and_usage(start_date, end_date, 'DAILY')
            
            # Group by date
            daily_costs = {}
            for record in cost_data:
                date_key = record.date.strftime('%Y-%m-%d')
                daily_costs[date_key] = daily_costs.get(date_key, 0) + record.cost
            
            # Calculate trends
            sorted_dates = sorted(daily_costs.keys())
            costs = [daily_costs[date] for date in sorted_dates]
            
            if len(costs) < 2:
                return {'trend': 'insufficient_data', 'change_percentage': 0}
            
            first_week_avg = sum(costs[:7]) / min(7, len(costs))
            last_week_avg = sum(costs[-7:]) / min(7, len(costs))
            
            if first_week_avg == 0:
                change_percentage = 0
            else:
                change_percentage = ((last_week_avg - first_week_avg) / first_week_avg) * 100
            
            if change_percentage > 10:
                trend = 'increasing'
            elif change_percentage < -10:
                trend = 'decreasing'
            else:
                trend = 'stable'
            
            return {
                'trend': trend,
                'change_percentage': round(change_percentage, 2),
                'first_week_average': round(first_week_avg, 2),
                'last_week_average': round(last_week_avg, 2),
                'total_days': len(costs),
                'daily': costs  # Add the daily cost values for frontend charts
            }
            
        except Exception as e:
            logger.error(f"Failed to analyze cost trends: {str(e)}")
            return {'trend': 'error', 'change_percentage': 0}
    
    def get_cost_optimization_suggestions(self) -> List[CostOptimizationSuggestion]:
        """Generate cost optimization suggestions based on usage patterns"""
        try:
            suggestions = []
            
            from .ec2_manager import ec2_manager
            instances = ec2_manager.list_instances()
            
            for instance in instances:
                if instance.state.value == 'running':
                    cpu_metrics = ec2_manager.get_cpu_utilization(instance.instance_id, hours=24)
                    
                    if cpu_metrics:
                        avg_cpu = sum(cpu_metrics) / len(cpu_metrics)
                        
                        if avg_cpu < 20:
                            suggestion = CostOptimizationSuggestion(
                                resource_id=instance.instance_id,
                                resource_type=ResourceType.EC2,
                                current_cost=self._estimate_instance_cost(instance.instance_type),
                                potential_savings=self._estimate_downsizing_savings(instance.instance_type),
                                recommendation=f"Instance {instance.instance_id} has low CPU utilization ({avg_cpu:.1f}%). Consider downsizing.",
                                action="Downsize to smaller instance type",
                                priority='medium',
                                estimated_impact="Potential 30-50% cost reduction"
                            )
                            suggestions.append(suggestion)
                        
                        elif avg_cpu < 5:
                            suggestion = CostOptimizationSuggestion(
                                resource_id=instance.instance_id,
                                resource_type=ResourceType.EC2,
                                current_cost=self._estimate_instance_cost(instance.instance_type),
                                potential_savings=self._estimate_instance_cost(instance.instance_type) * 0.8,
                                recommendation=f"Instance {instance.instance_id} has very low CPU utilization ({avg_cpu:.1f}%). Consider stopping during off-hours.",
                                action="Stop instance during off-hours",
                                priority='high',
                                estimated_impact="Potential 80% cost reduction during off-hours"
                            )
                            suggestions.append(suggestion)
            
            expensive_instances = ec2_manager.get_high_cost_instances()
            for instance in expensive_instances:
                suggestion = CostOptimizationSuggestion(
                    resource_id=instance['instance_id'],
                    resource_type=ResourceType.EC2,
                    current_cost=instance['estimated_monthly_cost'],
                    potential_savings=instance['estimated_monthly_cost'] * 0.4,
                    recommendation=instance['recommendation'],
                    action="Review usage and consider downsizing",
                    priority='high',
                    estimated_impact="Potential 40% cost reduction"
                )
                suggestions.append(suggestion)
            
            logger.info(f"Generated {len(suggestions)} cost optimization suggestions")
            return suggestions
            
        except Exception as e:
            logger.error(f"Failed to generate cost optimization suggestions: {str(e)}")
            return []
    
    def predict_next_month_cost(self) -> CostPrediction:
        """Predict next month's cost based on historical data"""
        try:
            monthly_costs = self.get_monthly_costs(3)
            
            if len(monthly_costs) < 2:
                return CostPrediction(
                    service="Overall",
                    current_month_cost=0,
                    predicted_next_month=0,
                    confidence_interval={'lower': 0, 'upper': 0},
                    trend="insufficient_data",
                    factors=["Insufficient historical data"]
                )
            
            current_month = monthly_costs[-1]
            previous_month = monthly_costs[-2]
            
            if previous_month == 0:
                trend = "stable"
                predicted_cost = current_month
            else:
                change_rate = (current_month - previous_month) / previous_month
                predicted_cost = current_month * (1 + change_rate)
                
                if change_rate > 0.1:
                    trend = "increasing"
                elif change_rate < -0.1:
                    trend = "decreasing"
                else:
                    trend = "stable"
            
            confidence_range = current_month * 0.2
            
            prediction = CostPrediction(
                service="Overall",
                current_month_cost=current_month,
                predicted_next_month=round(predicted_cost, 2),
                confidence_interval={
                    'lower': round(max(0, predicted_cost - confidence_range), 2),
                    'upper': round(predicted_cost + confidence_range, 2)
                },
                trend=trend,
                factors=[
                    f"Historical trend: {trend}",
                    f"Previous month change: {((current_month - previous_month) / previous_month * 100):.1f}%" if previous_month > 0 else "No previous data"
                ]
            )
            
            logger.info(f"Cost prediction generated: {prediction.trend} trend, predicted: ${prediction.predicted_next_month}")
            return prediction
            
        except Exception as e:
            logger.error(f"Failed to predict next month cost: {str(e)}")
            return CostPrediction(
                service="Overall",
                current_month_cost=0,
                predicted_next_month=0,
                confidence_interval={'lower': 0, 'upper': 0},
                trend="error",
                factors=["Error in prediction"]
            )
    
    def check_cost_alerts(self, threshold: float) -> List[CostAlert]:
        """Check if current costs exceed threshold and generate alerts"""
        try:
            current_month_costs = self.get_monthly_costs(1)
            current_cost = current_month_costs[-1] if current_month_costs else 0
            
            alerts = []
            
            if current_cost > threshold:
                overage_percentage = ((current_cost - threshold) / threshold) * 100
                
                if overage_percentage > 100:
                    severity = 'critical'
                elif overage_percentage > 50:
                    severity = 'high'
                elif overage_percentage > 20:
                    severity = 'medium'
                else:
                    severity = 'low'
                
                alert = CostAlert(
                    alert_id=f"cost_alert_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}",
                    service="Overall",
                    cost_threshold=threshold,
                    current_cost=current_cost,
                    severity=severity,
                    message=f"Monthly cost ${current_cost:.2f} exceeds threshold ${threshold:.2f} by {overage_percentage:.1f}%",
                    timestamp=datetime.utcnow()
                )
                alerts.append(alert)
                
                logger.warning(f"Cost alert generated: {alert.message}")
            
            return alerts
            
        except Exception as e:
            logger.error(f"Failed to check cost alerts: {str(e)}")
            return []
    
    def _estimate_instance_cost(self, instance_type: str) -> float:
        """Estimate monthly cost for an instance type"""
        cost_map = {
            't3.micro': 8.0,
            't3.small': 16.0,
            't3.medium': 32.0,
            'm5.large': 86.0,
            'm5.xlarge': 172.0,
            'm5.2xlarge': 344.0,
            'm5.4xlarge': 688.0,
            'm5.24xlarge': 4128.0,
            'c5.large': 68.0,
            'c5.xlarge': 136.0,
            'c5.2xlarge': 272.0,
            'c5.24xlarge': 3264.0
        }
        return cost_map.get(instance_type, 100.0)
    
    def _estimate_downsizing_savings(self, current_instance_type: str) -> float:
        """Estimate potential savings from downsizing"""
        downsizing_map = {
            'm5.24xlarge': 2000.0,
            'm5.4xlarge': 300.0,
            'm5.2xlarge': 150.0,
            'm5.xlarge': 80.0,
            'c5.24xlarge': 1500.0,
            'c5.4xlarge': 200.0,
            'c5.2xlarge': 100.0,
            'c5.xlarge': 60.0
        }
        return downsizing_map.get(current_instance_type, 50.0)
    
    def _get_demo_cost_data(self, days: int) -> List[CostData]:
        """Return demo cost data for testing when AWS is not configured"""
        import random
        cost_data = []
        current_date = datetime.utcnow().date()
        
        for i in range(days):
            date = current_date - timedelta(days=i)
            
            # Generate realistic demo cost data
            base_cost = random.uniform(50, 200)  # $50-200 per day
            ec2_cost = base_cost * 0.6  # 60% EC2
            storage_cost = base_cost * 0.2  # 20% Storage
            network_cost = base_cost * 0.1  # 10% Network
            other_cost = base_cost * 0.1  # 10% Other
            
            # Create multiple CostData records for different services
            services = [
                ('EC2', ec2_cost),
                ('S3', storage_cost * 0.7),
                ('EBS', storage_cost * 0.3),
                ('DataTransfer', network_cost),
                ('Other', other_cost)
            ]
            
            for service, cost in services:
                cost_record = CostData(
                    service=service,
                    cost=self._sanitize_cost(cost),
                    currency='USD',
                    date=date,
                    region='us-east-1'
                )
                cost_data.append(cost_record)
        
        logger.info(f"Generated {len(cost_data)} demo cost records")
        return cost_data

# Global cost explorer instance
cost_explorer = CostExplorer()
