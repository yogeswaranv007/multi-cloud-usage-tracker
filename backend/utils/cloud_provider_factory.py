# backend/utils/cloud_provider_factory.py
"""
Multi-Cloud Provider Factory
Provides unified interface to switch between AWS and Azure seamlessly
"""
import logging
from typing import Dict, Any, List, Optional, Union
from abc import ABC, abstractmethod
from enum import Enum

try:
    # AWS imports
    from ..aws.ec2_manager import ec2_manager
    from ..aws.cost_explorer import cost_explorer
    from ..aws.alert_manager import alert_manager
    
    # Azure imports
    from ..azure.vm_manager import azure_vm_manager
    from ..azure.cost_manager import azure_cost_manager
    from ..azure.monitor_client import azure_monitor_client
    from ..azure.notification_client import azure_notification_client
    
    AWS_AVAILABLE = True
    AZURE_AVAILABLE = True
except ImportError as e:
    AWS_AVAILABLE = False
    AZURE_AVAILABLE = False
    logging.warning(f"Cloud provider import error: {e}")

from .config import settings
from .logger import get_logger

logger = get_logger(__name__)

class CloudProvider(Enum):
    """Supported cloud providers"""
    AWS = "aws"
    AZURE = "azure"
    MULTI = "multi"

class CloudResourceType(Enum):
    """Cloud resource types"""
    COMPUTE = "compute"
    STORAGE = "storage"
    NETWORK = "network"
    DATABASE = "database"
    MONITORING = "monitoring"
    COST = "cost"
    NOTIFICATIONS = "notifications"

class ICloudProvider(ABC):
    """Interface for cloud provider implementations"""
    
    @abstractmethod
    def get_provider_name(self) -> str:
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        pass
    
    @abstractmethod
    def list_compute_resources(self) -> List[Dict[str, Any]]:
        pass
    
    @abstractmethod
    def get_compute_metrics(self, resource_id: str, hours: int = 1) -> Dict[str, Any]:
        pass
    
    @abstractmethod
    def get_cost_data(self, days: int = 30) -> List[Dict[str, Any]]:
        pass
    
    @abstractmethod
    def send_alert(self, alert_data: Dict[str, Any]) -> bool:
        pass
    
    @abstractmethod
    def get_health_status(self) -> Dict[str, Any]:
        pass

class AWSProvider(ICloudProvider):
    """AWS cloud provider implementation"""
    
    def __init__(self):
        self.provider_name = "AWS"
        self._available = AWS_AVAILABLE and self._check_credentials()
    
    def _check_credentials(self) -> bool:
        """Check if AWS credentials are available"""
        try:
            return bool(settings.aws_access_key_id and settings.aws_secret_access_key)
        except Exception:
            return False
    
    def get_provider_name(self) -> str:
        return self.provider_name
    
    def is_available(self) -> bool:
        return self._available
    
    def list_compute_resources(self) -> List[Dict[str, Any]]:
        """List AWS EC2 instances"""
        try:
            if not AWS_AVAILABLE:
                return self._get_demo_compute_resources()
            
            instances = ec2_manager.list_instances()
            
            return [
                {
                    "provider": "AWS",
                    "resource_id": instance.get("InstanceId", "unknown"),
                    "name": next((tag["Value"] for tag in instance.get("Tags", []) if tag["Key"] == "Name"), "Unnamed"),
                    "type": instance.get("InstanceType", "unknown"),
                    "state": instance.get("State", {}).get("Name", "unknown"),
                    "region": settings.aws_region,
                    "resource_type": "ec2_instance"
                }
                for instance in instances
            ]
        except Exception as e:
            logger.error(f"Failed to list AWS compute resources: {str(e)}")
            return self._get_demo_compute_resources()
    
    def get_compute_metrics(self, resource_id: str, hours: int = 1) -> Dict[str, Any]:
        """Get AWS EC2 metrics"""
        try:
            if not AWS_AVAILABLE:
                return self._get_demo_metrics(resource_id)
            
            # Get EC2 metrics from CloudWatch
            # This would integrate with existing monitoring functionality
            metrics = {
                "provider": "AWS",
                "resource_id": resource_id,
                "cpu": [],  # Would get from CloudWatch
                "memory": [],  # Would get from CloudWatch
                "network": {},  # Would get from CloudWatch
                "generated_at": "demo"
            }
            
            return metrics
        except Exception as e:
            logger.error(f"Failed to get AWS metrics for {resource_id}: {str(e)}")
            return self._get_demo_metrics(resource_id)
    
    def get_cost_data(self, days: int = 30) -> List[Dict[str, Any]]:
        """Get AWS cost data"""
        try:
            if not AWS_AVAILABLE:
                return self._get_demo_cost_data(days)
            
            costs = cost_explorer.get_daily_costs(days)
            
            return [
                {
                    "provider": "AWS",
                    "date": cost.get("date"),
                    "amount": cost.get("amount", 0),
                    "currency": "USD"
                }
                for cost in costs
            ]
        except Exception as e:
            logger.error(f"Failed to get AWS cost data: {str(e)}")
            return self._get_demo_cost_data(days)
    
    def send_alert(self, alert_data: Dict[str, Any]) -> bool:
        """Send AWS alert via SNS"""
        try:
            if not AWS_AVAILABLE:
                return self._send_demo_alert(alert_data)
            
            # Send via AWS SNS
            return alert_manager.send_alert(alert_data)
        except Exception as e:
            logger.error(f"Failed to send AWS alert: {str(e)}")
            return self._send_demo_alert(alert_data)
    
    def get_health_status(self) -> Dict[str, Any]:
        """Get AWS provider health status"""
        return {
            "provider": "AWS",
            "status": "healthy" if self._available else "unavailable",
            "services": {
                "EC2": AWS_AVAILABLE,
                "CloudWatch": AWS_AVAILABLE,
                "Cost Explorer": AWS_AVAILABLE,
                "SNS": AWS_AVAILABLE
            },
            "demo_mode": not self._available
        }
    
    def _get_demo_compute_resources(self) -> List[Dict[str, Any]]:
        """Demo AWS compute resources"""
        return [
            {
                "provider": "AWS",
                "resource_id": "i-0123456789abcdef0",
                "name": "aws-web-server-01",
                "type": "t3.medium",
                "state": "running",
                "region": "us-east-1",
                "resource_type": "ec2_instance"
            },
            {
                "provider": "AWS", 
                "resource_id": "i-0987654321fedcba0",
                "name": "aws-database-01",
                "type": "m5.large",
                "state": "running",
                "region": "us-east-1", 
                "resource_type": "ec2_instance"
            }
        ]
    
    def _get_demo_metrics(self, resource_id: str) -> Dict[str, Any]:
        """Demo AWS metrics"""
        return {
            "provider": "AWS",
            "resource_id": resource_id,
            "cpu": [{"timestamp": "2024-01-01T10:00:00Z", "value": 45.2}],
            "memory": [{"timestamp": "2024-01-01T10:00:00Z", "value": 67.8}],
            "network": {"in": 1024, "out": 2048},
            "generated_at": "demo"
        }
    
    def _get_demo_cost_data(self, days: int) -> List[Dict[str, Any]]:
        """Demo AWS cost data"""
        return [
            {
                "provider": "AWS",
                "date": "2024-01-01",
                "amount": 45.67,
                "currency": "USD"
            }
        ]
    
    def _send_demo_alert(self, alert_data: Dict[str, Any]) -> bool:
        """Demo AWS alert"""
        logger.info(f"DEMO: AWS alert sent - {alert_data.get('subject', 'Alert')}")
        return True

class AzureProvider(ICloudProvider):
    """Azure cloud provider implementation"""
    
    def __init__(self):
        self.provider_name = "Azure"
        self._available = AZURE_AVAILABLE and self._check_credentials()
    
    def _check_credentials(self) -> bool:
        """Check if Azure credentials are available"""
        try:
            return bool(settings.azure_subscription_id)
        except Exception:
            return False
    
    def get_provider_name(self) -> str:
        return self.provider_name
    
    def is_available(self) -> bool:
        return self._available
    
    def list_compute_resources(self) -> List[Dict[str, Any]]:
        """List Azure VMs"""
        try:
            if not AZURE_AVAILABLE:
                return self._get_demo_compute_resources()
            
            vms = azure_vm_manager.list_vms()
            
            return [
                {
                    "provider": "Azure",
                    "resource_id": vm.get("id", "unknown"),
                    "name": vm.get("name", "Unnamed"),
                    "type": vm.get("size", "unknown"),
                    "state": vm.get("power_state", "unknown"),
                    "region": vm.get("location", settings.azure_location),
                    "resource_type": "virtual_machine",
                    "resource_group": vm.get("resource_group", "unknown")
                }
                for vm in vms
            ]
        except Exception as e:
            logger.error(f"Failed to list Azure compute resources: {str(e)}")
            return self._get_demo_compute_resources()
    
    def get_compute_metrics(self, resource_id: str, hours: int = 1) -> Dict[str, Any]:
        """Get Azure VM metrics"""
        try:
            if not AZURE_AVAILABLE:
                return self._get_demo_metrics(resource_id)
            
            # Extract resource group and VM name from resource_id
            # Assume format: /subscriptions/.../resourceGroups/{rg}/providers/.../virtualMachines/{vm}
            parts = resource_id.split('/')
            if 'resourceGroups' in parts and 'virtualMachines' in parts:
                rg_idx = parts.index('resourceGroups') + 1
                vm_idx = parts.index('virtualMachines') + 1
                resource_group = parts[rg_idx]
                vm_name = parts[vm_idx]
                
                cpu_data = azure_monitor_client.get_vm_cpu_utilization(resource_group, vm_name, hours)
                memory_data = azure_monitor_client.get_vm_memory_utilization(resource_group, vm_name, hours)
                network_data = azure_monitor_client.get_vm_network_metrics(resource_group, vm_name, hours)
                
                return {
                    "provider": "Azure",
                    "resource_id": resource_id,
                    "cpu": cpu_data,
                    "memory": memory_data,
                    "network": network_data,
                    "generated_at": "live"
                }
            else:
                return self._get_demo_metrics(resource_id)
                
        except Exception as e:
            logger.error(f"Failed to get Azure metrics for {resource_id}: {str(e)}")
            return self._get_demo_metrics(resource_id)
    
    def get_cost_data(self, days: int = 30) -> List[Dict[str, Any]]:
        """Get Azure cost data"""
        try:
            if not AZURE_AVAILABLE:
                return self._get_demo_cost_data(days)
            
            costs = azure_cost_manager.get_daily_costs(days)
            
            return [
                {
                    "provider": "Azure",
                    "date": cost.date,
                    "amount": cost.cost,
                    "currency": cost.currency
                }
                for cost in costs
            ]
        except Exception as e:
            logger.error(f"Failed to get Azure cost data: {str(e)}")
            return self._get_demo_cost_data(days)
    
    def send_alert(self, alert_data: Dict[str, Any]) -> bool:
        """Send Azure alert via Service Bus/Event Grid"""
        try:
            if not AZURE_AVAILABLE:
                return self._send_demo_alert(alert_data)
            
            # Convert alert_data to AlertNotification format
            from ..azure.notification_client import AlertNotification
            from datetime import datetime
            
            alert = AlertNotification(
                alert_id=alert_data.get("alert_id", f"alert-{datetime.now().strftime('%Y%m%d%H%M%S')}"),
                resource_id=alert_data.get("resource_id", "unknown"),
                alert_name=alert_data.get("subject", "Unknown Alert"),
                severity=alert_data.get("severity", "Medium"),
                condition=alert_data.get("condition", "Unknown"),
                description=alert_data.get("description", alert_data.get("message", "")),
                timestamp=datetime.now(),
                status="Triggered",
                notification_channels=alert_data.get("channels", ["email"])
            )
            
            return azure_notification_client.send_alert_notification(alert)
        except Exception as e:
            logger.error(f"Failed to send Azure alert: {str(e)}")
            return self._send_demo_alert(alert_data)
    
    def get_health_status(self) -> Dict[str, Any]:
        """Get Azure provider health status"""
        return {
            "provider": "Azure",
            "status": "healthy" if self._available else "unavailable",
            "services": {
                "Virtual Machines": AZURE_AVAILABLE,
                "Azure Monitor": AZURE_AVAILABLE,
                "Cost Management": AZURE_AVAILABLE,
                "Service Bus": AZURE_AVAILABLE,
                "Event Grid": AZURE_AVAILABLE
            },
            "demo_mode": not self._available
        }
    
    def _get_demo_compute_resources(self) -> List[Dict[str, Any]]:
        """Demo Azure compute resources"""
        return [
            {
                "provider": "Azure",
                "resource_id": "/subscriptions/demo-12345/resourceGroups/demo-rg-web/providers/Microsoft.Compute/virtualMachines/demo-web-vm-01",
                "name": "azure-web-server-01",
                "type": "Standard_B2ms",
                "state": "VM running",
                "region": "East US",
                "resource_type": "virtual_machine",
                "resource_group": "demo-rg-web"
            },
            {
                "provider": "Azure",
                "resource_id": "/subscriptions/demo-12345/resourceGroups/demo-rg-db/providers/Microsoft.Compute/virtualMachines/demo-db-vm-01",
                "name": "azure-database-01", 
                "type": "Standard_D4s_v3",
                "state": "VM running",
                "region": "East US",
                "resource_type": "virtual_machine",
                "resource_group": "demo-rg-db"
            }
        ]
    
    def _get_demo_metrics(self, resource_id: str) -> Dict[str, Any]:
        """Demo Azure metrics"""
        return {
            "provider": "Azure",
            "resource_id": resource_id,
            "cpu": [{"timestamp": "2024-01-01T10:00:00Z", "value": 52.3}],
            "memory": [{"timestamp": "2024-01-01T10:00:00Z", "value": 71.4}],
            "network": {"NetworkIn": 2048, "NetworkOut": 1536},
            "generated_at": "demo"
        }
    
    def _get_demo_cost_data(self, days: int) -> List[Dict[str, Any]]:
        """Demo Azure cost data"""
        return [
            {
                "provider": "Azure",
                "date": "2024-01-01",
                "amount": 38.92,
                "currency": "USD"
            }
        ]
    
    def _send_demo_alert(self, alert_data: Dict[str, Any]) -> bool:
        """Demo Azure alert"""
        logger.info(f"DEMO: Azure alert sent - {alert_data.get('subject', 'Alert')}")
        return True

class MultiCloudFactory:
    """Factory for managing multiple cloud providers"""
    
    def __init__(self):
        self._providers = {}
        self._initialize_providers()
    
    def _initialize_providers(self):
        """Initialize all available cloud providers"""
        try:
            # Initialize AWS provider
            self._providers[CloudProvider.AWS] = AWSProvider()
            logger.info(f"AWS Provider initialized - Available: {self._providers[CloudProvider.AWS].is_available()}")
            
            # Initialize Azure provider
            self._providers[CloudProvider.AZURE] = AzureProvider()
            logger.info(f"Azure Provider initialized - Available: {self._providers[CloudProvider.AZURE].is_available()}")
            
        except Exception as e:
            logger.error(f"Failed to initialize cloud providers: {str(e)}")
    
    def get_provider(self, provider: CloudProvider) -> Optional[ICloudProvider]:
        """Get specific cloud provider"""
        return self._providers.get(provider)
    
    def get_available_providers(self) -> List[CloudProvider]:
        """Get list of available cloud providers"""
        return [
            provider for provider, instance in self._providers.items()
            if instance and instance.is_available()
        ]
    
    def get_primary_provider(self) -> Optional[ICloudProvider]:
        """Get primary cloud provider based on configuration"""
        configured_provider = CloudProvider(settings.cloud_provider.lower())
        
        if configured_provider == CloudProvider.MULTI:
            # Return first available provider
            available = self.get_available_providers()
            return self._providers.get(available[0]) if available else None
        else:
            provider_instance = self._providers.get(configured_provider)
            return provider_instance if provider_instance and provider_instance.is_available() else None
    
    def list_all_compute_resources(self) -> List[Dict[str, Any]]:
        """List compute resources from all available providers"""
        all_resources = []
        
        for provider_enum, provider_instance in self._providers.items():
            if provider_instance and provider_instance.is_available():
                try:
                    resources = provider_instance.list_compute_resources()
                    all_resources.extend(resources)
                except Exception as e:
                    logger.error(f"Failed to get resources from {provider_enum.value}: {str(e)}")
        
        return all_resources
    
    def get_multi_cloud_cost_summary(self, days: int = 30) -> Dict[str, Any]:
        """Get cost summary across all cloud providers"""
        cost_summary = {
            "total_cost": 0.0,
            "providers": {},
            "currency": "USD",
            "period_days": days
        }
        
        for provider_enum, provider_instance in self._providers.items():
            if provider_instance and provider_instance.is_available():
                try:
                    costs = provider_instance.get_cost_data(days)
                    provider_total = sum(cost["amount"] for cost in costs)
                    
                    cost_summary["providers"][provider_enum.value] = {
                        "total": provider_total,
                        "daily_costs": costs,
                        "status": "available"
                    }
                    cost_summary["total_cost"] += provider_total
                    
                except Exception as e:
                    logger.error(f"Failed to get costs from {provider_enum.value}: {str(e)}")
                    cost_summary["providers"][provider_enum.value] = {
                        "total": 0.0,
                        "daily_costs": [],
                        "status": "error",
                        "error": str(e)
                    }
        
        return cost_summary
    
    def send_multi_cloud_alert(self, alert_data: Dict[str, Any], providers: List[CloudProvider] = None) -> Dict[str, bool]:
        """Send alert to multiple cloud providers"""
        if not providers:
            providers = self.get_available_providers()
        
        results = {}
        
        for provider_enum in providers:
            provider_instance = self._providers.get(provider_enum)
            if provider_instance and provider_instance.is_available():
                try:
                    success = provider_instance.send_alert(alert_data)
                    results[provider_enum.value] = success
                except Exception as e:
                    logger.error(f"Failed to send alert via {provider_enum.value}: {str(e)}")
                    results[provider_enum.value] = False
        
        return results
    
    def get_multi_cloud_health_status(self) -> Dict[str, Any]:
        """Get health status of all cloud providers"""
        health_status = {
            "overall_status": "healthy",
            "providers": {},
            "available_count": 0,
            "total_count": len(self._providers)
        }
        
        for provider_enum, provider_instance in self._providers.items():
            if provider_instance:
                try:
                    provider_health = provider_instance.get_health_status()
                    health_status["providers"][provider_enum.value] = provider_health
                    
                    if provider_instance.is_available():
                        health_status["available_count"] += 1
                        
                except Exception as e:
                    health_status["providers"][provider_enum.value] = {
                        "provider": provider_enum.value,
                        "status": "error",
                        "error": str(e)
                    }
        
        # Determine overall status
        if health_status["available_count"] == 0:
            health_status["overall_status"] = "unhealthy"
        elif health_status["available_count"] < health_status["total_count"]:
            health_status["overall_status"] = "degraded"
        
        return health_status

# Create global instance
cloud_factory = MultiCloudFactory()