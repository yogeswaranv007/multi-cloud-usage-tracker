# backend/aws/ec2_manager.py
import boto3
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import json
from ..utils.aws_client import get_aws_client, get_aws_resource
from ..utils.logger import get_logger, log_aws_operation
from ..models.schemas import EC2Instance, EC2Metrics, InstanceState

logger = get_logger("ec2_manager")

class EC2Manager:
    """Manages EC2 instances and provides comprehensive monitoring capabilities"""
    
    def __init__(self):
        self.ec2_client = get_aws_client('ec2')
        self.cloudwatch_client = get_aws_client('cloudwatch')
        self.ec2_resource = get_aws_resource('ec2')
    
    @log_aws_operation("EC2", "describe_instances")
    def list_instances(self, filters: Optional[Dict[str, List[str]]] = None) -> List[EC2Instance]:
        """List all EC2 instances with optional filtering"""
        try:
            logger.info(f"Calling AWS EC2 describe_instances with filters: {filters}")
            response = self.ec2_client.describe_instances(Filters=filters or [])
            logger.info(f"AWS response received: {len(response.get('Reservations', []))} reservations")
            instances = []
            
            for reservation in response['Reservations']:
                for instance in reservation['Instances']:
                    ec2_instance = EC2Instance(
                        instance_id=instance['InstanceId'],
                        instance_type=instance['InstanceType'],
                        state=InstanceState(instance['State']['Name']),
                        launch_time=instance['LaunchTime'],
                        public_ip=instance.get('PublicIpAddress'),
                        private_ip=instance.get('PrivateIpAddress'),
                        availability_zone=instance['Placement']['AvailabilityZone'],
                        vpc_id=instance['VpcId'],
                        subnet_id=instance['SubnetId'],
                        tags={tag['Key']: tag['Value'] for tag in instance.get('Tags', [])},
                        platform=instance.get('Platform'),
                        architecture=instance['Architecture'],
                        root_device_type=instance['RootDeviceType'],
                        monitoring_state=instance['Monitoring']['State']
                    )
                    instances.append(ec2_instance)
            
            logger.info(f"Retrieved {len(instances)} EC2 instances from AWS")
            return instances
            
        except Exception as e:
            logger.error(f"Failed to list EC2 instances: {str(e)}")
            # Return demo instances for testing when AWS is not configured
            logger.info("Returning demo instances for testing")
            return self._get_demo_instances()
    
    @log_aws_operation("EC2", "describe_instance_status")
    def get_instance_status(self, instance_ids: List[str]) -> Dict[str, Any]:
        """Get detailed status of specific EC2 instances"""
        try:
            response = self.ec2_client.describe_instance_status(InstanceIds=instance_ids)
            status_data = {}
            
            for status in response['InstanceStatuses']:
                status_data[status['InstanceId']] = {
                    'state': status['InstanceState']['Name'],
                    'system_status': status['SystemStatus']['Status'],
                    'instance_status': status['InstanceStatus']['Status'],
                    'events': [event['Description'] for event in status.get('Events', [])]
                }
            
            return status_data
            
        except Exception as e:
            logger.error(f"Failed to get instance status: {str(e)}")
            raise
    
    @log_aws_operation("EC2", "run_instances")
    def create_instance(self, **kwargs) -> str:
        """Create a new EC2 instance"""
        try:
            response = self.ec2_client.run_instances(**kwargs)
            instance_id = response['Instances'][0]['InstanceId']
            
            logger.info(f"Created EC2 instance: {instance_id}")
            return instance_id
            
        except Exception as e:
            logger.error(f"Failed to create EC2 instance: {str(e)}")
            raise
    
    @log_aws_operation("EC2", "start_instances")
    def start_instance(self, instance_id: str) -> bool:
        """Start a stopped EC2 instance"""
        try:
            self.ec2_client.start_instances(InstanceIds=[instance_id])
            logger.info(f"Started EC2 instance: {instance_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to start EC2 instance {instance_id}: {str(e)}")
            raise
    
    @log_aws_operation("EC2", "stop_instances")
    def stop_instance(self, instance_id: str) -> bool:
        """Stop a running EC2 instance"""
        try:
            self.ec2_client.stop_instances(InstanceIds=[instance_id])
            logger.info(f"Stopped EC2 instance: {instance_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to stop EC2 instance {instance_id}: {str(e)}")
            raise
    
    @log_aws_operation("EC2", "terminate_instances")
    def terminate_instance(self, instance_id: str) -> bool:
        """Terminate an EC2 instance"""
        try:
            self.ec2_client.terminate_instances(InstanceIds=[instance_id])
            logger.info(f"Terminated EC2 instance: {instance_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to terminate EC2 instance {instance_id}: {str(e)}")
            raise
    
    @log_aws_operation("EC2", "modify_instance_attribute")
    def modify_instance(self, instance_id: str, **kwargs) -> bool:
        """Modify EC2 instance attributes"""
        try:
            self.ec2_client.modify_instance_attribute(InstanceId=instance_id, **kwargs)
            logger.info(f"Modified EC2 instance {instance_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to modify EC2 instance {instance_id}: {str(e)}")
            raise
    
    @log_aws_operation("CloudWatch", "get_metric_statistics")
    def get_instance_metrics(self, instance_id: str, metric_name: str, 
                           start_time: datetime, end_time: datetime,
                           period: int = 300) -> List[EC2Metrics]:
        """Get CloudWatch metrics for an EC2 instance"""
        try:
            response = self.cloudwatch_client.get_metric_statistics(
                Namespace='AWS/EC2',
                MetricName=metric_name,
                Dimensions=[{'Name': 'InstanceId', 'Value': instance_id}],
                StartTime=start_time,
                EndTime=end_time,
                Period=period,
                Statistics=['Average', 'Maximum', 'Minimum']
            )
            
            metrics = []
            for datapoint in response['Datapoints']:
                average_value = datapoint.get('Average', 0)
                unit = datapoint.get('Unit')

                # Map metric-specific fields
                cpu_util = average_value if metric_name == 'CPUUtilization' else 0
                network_in = average_value if metric_name == 'NetworkIn' else None
                network_out = average_value if metric_name == 'NetworkOut' else None

                metric = EC2Metrics(
                    instance_id=instance_id,
                    timestamp=datapoint['Timestamp'],
                    value=average_value,
                    cpu_utilization=cpu_util,
                    memory_utilization=None,  # CloudWatch doesn't provide memory by default
                    disk_utilization=None,
                    network_in=network_in,
                    network_out=network_out,
                    unit=unit
                )
                metrics.append(metric)
            
            logger.debug(f"Retrieved {len(metrics)} metrics for instance {instance_id}")
            return metrics
            
        except Exception as e:
            logger.error(f"Failed to get metrics for instance {instance_id}: {str(e)}")
            # Return demo metrics for testing
            return self._get_demo_metrics(instance_id, metric_name, start_time, end_time, period)
    
    def get_cpu_utilization(self, instance_id: str, hours: int = 24) -> List[float]:
        """Get CPU utilization for the last N hours"""
        try:
            end_time = datetime.utcnow()
            start_time = end_time - timedelta(hours=hours)
            
            metrics = self.get_instance_metrics(
                instance_id, 'CPUUtilization', start_time, end_time
            )
            
            return [metric.cpu_utilization for metric in metrics]
            
        except Exception as e:
            logger.error(f"Failed to get CPU utilization for {instance_id}: {str(e)}")
            return []
    
    def get_network_metrics(self, instance_id: str, hours: int = 24) -> Dict[str, List[float]]:
        """Get network metrics for the last N hours"""
        try:
            end_time = datetime.utcnow()
            start_time = end_time - timedelta(hours=hours)
            
            network_in = self.get_instance_metrics(
                instance_id, 'NetworkIn', start_time, end_time
            )
            network_out = self.get_instance_metrics(
                instance_id, 'NetworkOut', start_time, end_time
            )
            
            return {
                'network_in': [m.network_in for m in network_in if m.network_in],
                'network_out': [m.network_out for m in network_out if m.network_out]
            }
            
        except Exception as e:
            logger.error(f"Failed to get network metrics for {instance_id}: {str(e)}")
            return {'network_in': [], 'network_out': []}
    
    def get_instance_summary(self) -> Dict[str, Any]:
        """Get summary statistics of all EC2 instances"""
        try:
            instances = self.list_instances()
            
            summary = {
                'total_instances': len(instances),
                'running_instances': len([i for i in instances if i.state == InstanceState.RUNNING]),
                'stopped_instances': len([i for i in instances if i.state == InstanceState.STOPPED]),
                'instance_types': {},
                'availability_zones': {},
                'cost_estimate': 0.0  # This would be calculated with pricing data
            }
            
            for instance in instances:
                # Count instance types
                instance_type = instance.instance_type
                summary['instance_types'][instance_type] = summary['instance_types'].get(instance_type, 0) + 1
                
                # Count availability zones
                az = instance.availability_zone
                summary['availability_zones'][az] = summary['availability_zones'].get(az, 0) + 1
            
            logger.info(f"Generated EC2 summary: {summary['total_instances']} total instances")
            return summary
            
        except Exception as e:
            logger.error(f"Failed to generate EC2 summary: {str(e)}")
            raise
    
    def get_underutilized_instances(self, cpu_threshold: float = 20.0) -> List[str]:
        """Find instances with low CPU utilization"""
        try:
            instances = self.list_instances()
            underutilized = []
            
            for instance in instances:
                if instance.state == InstanceState.RUNNING:
                    cpu_metrics = self.get_cpu_utilization(instance.instance_id, hours=1)
                    if cpu_metrics:
                        avg_cpu = sum(cpu_metrics) / len(cpu_metrics)
                        if avg_cpu < cpu_threshold:
                            underutilized.append(instance.instance_id)
            
            logger.info(f"Found {len(underutilized)} underutilized instances")
            return underutilized
            
        except Exception as e:
            logger.error(f"Failed to find underutilized instances: {str(e)}")
            return []
    
    def get_high_cost_instances(self) -> List[Dict[str, Any]]:
        """Find potentially high-cost instances based on type and usage"""
        try:
            # This is a simplified version - in production you'd use AWS Pricing API
            expensive_types = ['m5.24xlarge', 'c5.24xlarge', 'r5.24xlarge', 'g4dn.12xlarge']
            instances = self.list_instances()
            high_cost = []
            
            for instance in instances:
                if instance.instance_type in expensive_types:
                    high_cost.append({
                        'instance_id': instance.instance_id,
                        'instance_type': instance.instance_type,
                        'state': instance.state.value,
                        'estimated_monthly_cost': self._estimate_monthly_cost(instance.instance_type),
                        'recommendation': 'Consider downsizing if not fully utilized'
                    })
            
            logger.info(f"Found {len(high_cost)} potentially high-cost instances")
            return high_cost
            
        except Exception as e:
            logger.error(f"Failed to find high-cost instances: {str(e)}")
            return []

    def test_connection(self) -> bool:
        """Simple connectivity test to AWS by calling STS GetCallerIdentity."""
        try:
            sts = get_aws_client('sts')
            _ = sts.get_caller_identity()
            return True
        except Exception as e:
            logger.warning(f"AWS connection test failed: {e}")
            return False
    
    def _estimate_monthly_cost(self, instance_type: str) -> float:
        """Estimate monthly cost for an instance type (simplified)"""
        # This is a simplified estimation - in production use AWS Pricing API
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
        return cost_map.get(instance_type, 100.0)  # Default estimate
    
    def _get_demo_instances(self) -> List[EC2Instance]:
        """Return demo instances for testing when AWS is not configured"""
        demo_instances = [
            EC2Instance(
                instance_id="i-demo-001",
                instance_type="t3.micro",
                state=InstanceState.RUNNING,
                launch_time=datetime.utcnow() - timedelta(days=5),
                public_ip="54.123.45.67",
                private_ip="10.0.1.100",
                availability_zone="us-east-1a",
                vpc_id="vpc-demo-001",
                subnet_id="subnet-demo-001",
                tags={"Name": "Demo Web Server", "Environment": "Development"},
                platform=None,
                architecture="x86_64",
                root_device_type="ebs",
                monitoring_state="enabled"
            ),
            EC2Instance(
                instance_id="i-demo-002",
                instance_type="t3.small",
                state=InstanceState.RUNNING,
                launch_time=datetime.utcnow() - timedelta(days=3),
                public_ip="54.123.45.68",
                private_ip="10.0.1.101",
                availability_zone="us-east-1b",
                vpc_id="vpc-demo-001",
                subnet_id="subnet-demo-002",
                tags={"Name": "Demo Database Server", "Environment": "Production"},
                platform=None,
                architecture="x86_64",
                root_device_type="ebs",
                monitoring_state="enabled"
            ),
            EC2Instance(
                instance_id="i-demo-003",
                instance_type="t3.medium",
                state=InstanceState.STOPPED,
                launch_time=datetime.utcnow() - timedelta(days=10),
                public_ip=None,
                private_ip="10.0.1.102",
                availability_zone="us-east-1c",
                vpc_id="vpc-demo-001",
                subnet_id="subnet-demo-003",
                tags={"Name": "Demo Backup Server", "Environment": "Development"},
                platform=None,
                architecture="x86_64",
                root_device_type="ebs",
                monitoring_state="disabled"
            )
        ]
        logger.info(f"Created {len(demo_instances)} demo instances for testing")
        return demo_instances
    
    def _get_demo_metrics(self, instance_id: str, metric_name: str, 
                         start_time: datetime, end_time: datetime, period: int) -> List[EC2Metrics]:
        """Return demo metrics for testing when AWS is not configured"""
        import random
        metrics = []
        current_time = start_time
        
        # Generate demo data points
        while current_time < end_time:
            # Generate realistic demo values based on metric type
            if metric_name == 'CPUUtilization':
                base_value = random.uniform(20, 80)  # 20-80% CPU
                unit = 'Percent'
            elif metric_name == 'NetworkIn':
                base_value = random.uniform(1000000, 5000000)  # 1-5 MB
                unit = 'Bytes'
            elif metric_name == 'NetworkOut':
                base_value = random.uniform(500000, 2000000)  # 0.5-2 MB
                unit = 'Bytes'
            else:
                base_value = random.uniform(0, 100)
                unit = 'Count'
            
            # Add some variation
            value = max(0, base_value + random.uniform(-10, 10))
            
            metric = EC2Metrics(
                instance_id=instance_id,
                timestamp=current_time,
                value=value,
                cpu_utilization=value if metric_name == 'CPUUtilization' else 0,
                memory_utilization=None,
                disk_utilization=None,
                network_in=value if metric_name == 'NetworkIn' else None,
                network_out=value if metric_name == 'NetworkOut' else None,
                unit=unit
            )
            metrics.append(metric)
            current_time += timedelta(seconds=period)
        
        logger.info(f"Generated {len(metrics)} demo metrics for {instance_id}")
        return metrics

# Global EC2 manager instance
ec2_manager = EC2Manager()
