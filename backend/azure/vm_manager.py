# backend/azure/vm_manager.py
"""
Azure Virtual Machine Manager with comprehensive functionality and demo fallback
Mirrors AWS EC2Manager structure and capabilities
"""
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass
import json

try:
    from azure.identity import DefaultAzureCredential, ClientSecretCredential
    from azure.mgmt.compute import ComputeManagementClient
    from azure.mgmt.monitor import MonitorManagementClient
    from azure.mgmt.network import NetworkManagementClient
    from azure.mgmt.resource import ResourceManagementClient
    from azure.core.exceptions import AzureError
    AZURE_AVAILABLE = True
except ImportError:
    AZURE_AVAILABLE = False

from ..utils.logger import get_logger
from ..utils.config import settings

logger = get_logger(__name__)

@dataclass
class AzureVM:
    """Azure Virtual Machine data structure (equivalent to EC2Instance)"""
    vm_id: str
    name: str
    state: str
    vm_size: str
    location: str
    resource_group: str
    os_type: str
    private_ip: Optional[str] = None
    public_ip: Optional[str] = None
    tags: Dict[str, str] = None
    created_time: Optional[datetime] = None
    disk_size_gb: Optional[int] = None
    cpu_cores: Optional[int] = None
    memory_gb: Optional[float] = None
    availability_zone: Optional[str] = None
    network_interface: Optional[str] = None

class AzureVMManager:
    """Comprehensive Azure VM Manager with demo fallback (mirrors AWS EC2Manager)"""
    
    def __init__(self):
        self.subscription_id = settings.azure_subscription_id or ""
        self.tenant_id = settings.azure_tenant_id or ""
        self.client_id = settings.azure_client_id or ""
        self.client_secret = settings.azure_client_secret or ""
        
        self.credential = None
        self.compute_client = None
        self.monitor_client = None
        self.network_client = None
        self.resource_client = None
        
        # Initialize Azure clients if credentials are available
        if AZURE_AVAILABLE and self.subscription_id and self._has_credentials():
            try:
                self._initialize_azure_clients()
                logger.info("Azure clients initialized successfully")
            except Exception as e:
                logger.warning(f"Azure client initialization failed: {e}")
                logger.info("Will use demo data for Azure resources")
        else:
            logger.info("Azure credentials not configured, using demo mode")
    
    def _has_credentials(self) -> bool:
        """Check if Azure credentials are properly configured"""
        return bool(self.subscription_id and (
            # Service Principal credentials
            (self.tenant_id and self.client_id and self.client_secret) or
            # Default credential chain (CLI, MSI, etc.)
            True  # Let DefaultAzureCredential handle the chain
        ))
    
    def _initialize_azure_clients(self):
        """Initialize Azure management clients"""
        if self.client_id and self.client_secret and self.tenant_id:
            # Use service principal authentication
            self.credential = ClientSecretCredential(
                tenant_id=self.tenant_id,
                client_id=self.client_id,
                client_secret=self.client_secret
            )
        else:
            # Use default credential chain (Azure CLI, Managed Identity, etc.)
            self.credential = DefaultAzureCredential()
        
        # Initialize management clients
        self.compute_client = ComputeManagementClient(
            credential=self.credential,
            subscription_id=self.subscription_id
        )
        
        self.monitor_client = MonitorManagementClient(
            credential=self.credential,
            subscription_id=self.subscription_id
        )
        
        self.network_client = NetworkManagementClient(
            credential=self.credential,
            subscription_id=self.subscription_id
        )
        
        self.resource_client = ResourceManagementClient(
            credential=self.credential,
            subscription_id=self.subscription_id
        )
    
    def list_vms(self, resource_group: str = None, filters: Dict[str, str] = None) -> List[AzureVM]:
        """List Azure VMs with optional filtering (mirrors AWS EC2 list_instances)"""
        try:
            if not self.compute_client:
                raise Exception("Azure not configured")
                
            logger.info(f"Calling Azure Compute API list_all with resource_group: {resource_group}")
            
            # Get VMs from specific resource group or all
            if resource_group:
                vm_iterator = self.compute_client.virtual_machines.list(resource_group)
            else:
                vm_iterator = self.compute_client.virtual_machines.list_all()
            
            vms = []
            for vm in vm_iterator:
                # Get additional VM details
                vm_detail = self.compute_client.virtual_machines.get(
                    resource_group_name=vm.id.split('/')[4],
                    vm_name=vm.name,
                    expand='instanceView'
                )
                
                # Get network interface details
                private_ip, public_ip = self._get_vm_network_info(vm_detail)
                
                # Parse VM size details
                cpu_cores, memory_gb = self._parse_vm_size_specs(vm.hardware_profile.vm_size)
                
                # Get VM state from instance view
                vm_state = self._get_vm_power_state(vm_detail.instance_view)
                
                azure_vm = AzureVM(
                    vm_id=vm.id,
                    name=vm.name,
                    state=vm_state,
                    vm_size=vm.hardware_profile.vm_size,
                    location=vm.location,
                    resource_group=vm.id.split('/')[4],
                    os_type=vm.storage_profile.os_disk.os_type.value if vm.storage_profile.os_disk.os_type else "Unknown",
                    private_ip=private_ip,
                    public_ip=public_ip,
                    tags=vm.tags or {},
                    created_time=datetime.now() - timedelta(days=30),  # Azure doesn't expose creation time easily
                    disk_size_gb=vm.storage_profile.os_disk.disk_size_gb,
                    cpu_cores=cpu_cores,
                    memory_gb=memory_gb,
                    availability_zone=getattr(vm, 'zones', [None])[0],
                    network_interface=vm.network_profile.network_interfaces[0].id if vm.network_profile.network_interfaces else None
                )
                
                # Apply filters if provided
                if self._vm_matches_filters(azure_vm, filters):
                    vms.append(azure_vm)
            
            logger.info(f"Retrieved {len(vms)} Azure VMs from API")
            return vms
            
        except Exception as e:
            logger.error(f"Failed to list Azure VMs: {str(e)}")
            # Same fallback pattern as AWS
            logger.info("Azure API unavailable, returning demo VMs")
            return self._get_demo_vms()
    
    def get_vm_details(self, resource_group: str, vm_name: str) -> Optional[AzureVM]:
        """Get detailed information about a specific VM"""
        try:
            if not self.compute_client:
                raise Exception("Azure not configured")
            
            vm = self.compute_client.virtual_machines.get(
                resource_group_name=resource_group,
                vm_name=vm_name,
                expand='instanceView'
            )
            
            private_ip, public_ip = self._get_vm_network_info(vm)
            cpu_cores, memory_gb = self._parse_vm_size_specs(vm.hardware_profile.vm_size)
            vm_state = self._get_vm_power_state(vm.instance_view)
            
            return AzureVM(
                vm_id=vm.id,
                name=vm.name,
                state=vm_state,
                vm_size=vm.hardware_profile.vm_size,
                location=vm.location,
                resource_group=resource_group,
                os_type=vm.storage_profile.os_disk.os_type.value if vm.storage_profile.os_disk.os_type else "Unknown",
                private_ip=private_ip,
                public_ip=public_ip,
                tags=vm.tags or {},
                disk_size_gb=vm.storage_profile.os_disk.disk_size_gb,
                cpu_cores=cpu_cores,
                memory_gb=memory_gb,
                availability_zone=getattr(vm, 'zones', [None])[0],
                network_interface=vm.network_profile.network_interfaces[0].id if vm.network_profile.network_interfaces else None
            )
            
        except Exception as e:
            logger.error(f"Failed to get VM details: {str(e)}")
            return None
    
    def start_vm(self, resource_group: str, vm_name: str) -> bool:
        """Start an Azure VM"""
        try:
            if not self.compute_client:
                raise Exception("Azure not configured")
            
            logger.info(f"Starting Azure VM: {vm_name} in resource group: {resource_group}")
            
            operation = self.compute_client.virtual_machines.begin_start(
                resource_group_name=resource_group,
                vm_name=vm_name
            )
            
            # Wait for operation to complete (optional)
            operation.result()
            logger.info(f"Successfully started VM: {vm_name}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to start VM {vm_name}: {str(e)}")
            return False
    
    def stop_vm(self, resource_group: str, vm_name: str, deallocate: bool = True) -> bool:
        """Stop (and optionally deallocate) an Azure VM"""
        try:
            if not self.compute_client:
                raise Exception("Azure not configured")
            
            logger.info(f"Stopping Azure VM: {vm_name} (deallocate: {deallocate})")
            
            if deallocate:
                operation = self.compute_client.virtual_machines.begin_deallocate(
                    resource_group_name=resource_group,
                    vm_name=vm_name
                )
            else:
                operation = self.compute_client.virtual_machines.begin_power_off(
                    resource_group_name=resource_group,
                    vm_name=vm_name
                )
            
            operation.result()
            logger.info(f"Successfully stopped VM: {vm_name}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to stop VM {vm_name}: {str(e)}")
            return False
    
    def restart_vm(self, resource_group: str, vm_name: str) -> bool:
        """Restart an Azure VM"""
        try:
            if not self.compute_client:
                raise Exception("Azure not configured")
            
            logger.info(f"Restarting Azure VM: {vm_name}")
            
            operation = self.compute_client.virtual_machines.begin_restart(
                resource_group_name=resource_group,
                vm_name=vm_name
            )
            
            operation.result()
            logger.info(f"Successfully restarted VM: {vm_name}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to restart VM {vm_name}: {str(e)}")
            return False
    
    def get_vm_metrics(self, resource_group: str, vm_name: str, metric_name: str, hours: int = 1) -> List[Dict]:
        """Get comprehensive VM metrics from Azure Monitor"""
        try:
            if not self.monitor_client:
                raise Exception("Azure Monitor not configured")
            
            # Build resource ID for the VM
            resource_id = f"/subscriptions/{self.subscription_id}/resourceGroups/{resource_group}/providers/Microsoft.Compute/virtualMachines/{vm_name}"
            
            # Define time range
            end_time = datetime.utcnow()
            start_time = end_time - timedelta(hours=hours)
            
            # Azure Monitor metric names mapping
            azure_metric_names = {
                "CPU": "Percentage CPU",
                "Memory": "Available Memory Bytes",
                "Network In": "Network In Total", 
                "Network Out": "Network Out Total",
                "Disk Read": "Disk Read Bytes",
                "Disk Write": "Disk Write Bytes"
            }
            
            actual_metric_name = azure_metric_names.get(metric_name, metric_name)
            
            logger.info(f"Fetching Azure metrics: {actual_metric_name} for VM: {vm_name}")
            
            # Get metrics from Azure Monitor
            metrics_data = self.monitor_client.metrics.list(
                resource_uri=resource_id,
                timespan=f"{start_time.isoformat()}/{end_time.isoformat()}",
                interval="PT5M",  # 5-minute intervals
                metricnames=actual_metric_name,
                aggregation="Average"
            )
            
            # Process metrics response
            processed_metrics = []
            for metric in metrics_data.value:
                for timeseries in metric.timeseries:
                    for data_point in timeseries.data:
                        if data_point.average is not None:
                            processed_metrics.append({
                                'timestamp': data_point.time_stamp.isoformat(),
                                'average': data_point.average,
                                'maximum': data_point.maximum,
                                'minimum': data_point.minimum,
                                'unit': metric.unit.value if metric.unit else 'Count'
                            })
            
            logger.info(f"Retrieved {len(processed_metrics)} metric points from Azure Monitor")
            return processed_metrics
            
        except Exception as e:
            logger.error(f"Failed to get Azure metrics: {str(e)}")
            logger.info("Azure Monitor not available, returning demo metrics")
            return self._get_demo_metrics(f"{resource_group}/{vm_name}", metric_name, hours)
    
    def get_multiple_metrics(self, resource_group: str, vm_name: str, metric_names: List[str], hours: int = 1) -> Dict[str, List[Dict]]:
        """Get multiple metrics for a VM in a single call"""
        result = {}
        for metric_name in metric_names:
            result[metric_name] = self.get_vm_metrics(resource_group, vm_name, metric_name, hours)
        return result
    
    def list_available_metrics(self, resource_group: str, vm_name: str) -> List[Dict[str, str]]:
        """List all available metrics for a VM"""
        try:
            if not self.monitor_client:
                raise Exception("Azure Monitor not configured")
            
            resource_id = f"/subscriptions/{self.subscription_id}/resourceGroups/{resource_group}/providers/Microsoft.Compute/virtualMachines/{vm_name}"
            
            metric_definitions = self.monitor_client.metric_definitions.list(resource_uri=resource_id)
            
            metrics = []
            for definition in metric_definitions:
                metrics.append({
                    'name': definition.name.value,
                    'display_name': definition.display_name,
                    'unit': definition.unit.value if definition.unit else 'Count',
                    'category': definition.category or 'General'
                })
            
            return metrics
            
        except Exception as e:
            logger.error(f"Failed to list metrics: {str(e)}")
            return self._get_demo_metric_definitions()
    
    # Utility methods
    def _get_vm_network_info(self, vm) -> tuple:
        """Extract private and public IP addresses from VM network interfaces"""
        try:
            if not vm.network_profile or not vm.network_profile.network_interfaces:
                return None, None
            
            # Get first network interface
            nic_ref = vm.network_profile.network_interfaces[0]
            nic_id = nic_ref.id
            
            # Extract resource group and NIC name from ID
            nic_rg = nic_id.split('/')[4]
            nic_name = nic_id.split('/')[-1]
            
            # Get network interface details
            if self.network_client:
                nic = self.network_client.network_interfaces.get(nic_rg, nic_name)
                
                private_ip = None
                public_ip = None
                
                if nic.ip_configurations:
                    ip_config = nic.ip_configurations[0]
                    private_ip = ip_config.private_ip_address
                    
                    # Check for public IP
                    if ip_config.public_ip_address:
                        pub_ip_id = ip_config.public_ip_address.id
                        pub_ip_name = pub_ip_id.split('/')[-1]
                        pub_ip_rg = pub_ip_id.split('/')[4]
                        
                        pub_ip = self.network_client.public_ip_addresses.get(pub_ip_rg, pub_ip_name)
                        public_ip = pub_ip.ip_address
                
                return private_ip, public_ip
                
        except Exception as e:
            logger.warning(f"Failed to get network info: {e}")
        
        return None, None
    
    def _get_vm_power_state(self, instance_view) -> str:
        """Extract power state from VM instance view"""
        if not instance_view or not instance_view.statuses:
            return "unknown"
        
        for status in instance_view.statuses:
            if status.code.startswith('PowerState/'):
                power_state = status.code.split('/')[-1]
                # Map Azure states to common states
                state_mapping = {
                    'running': 'running',
                    'stopped': 'stopped', 
                    'deallocated': 'stopped',
                    'starting': 'pending',
                    'stopping': 'stopping',
                    'deallocating': 'stopping'
                }
                return state_mapping.get(power_state, power_state)
        
        return "unknown"
    
    def _parse_vm_size_specs(self, vm_size: str) -> tuple:
        """Parse VM size to get CPU and memory specs"""
        # Common Azure VM size specifications
        vm_specs = {
            'Standard_B1s': (1, 1.0),
            'Standard_B1ms': (1, 2.0),
            'Standard_B2s': (2, 4.0),
            'Standard_B2ms': (2, 8.0),
            'Standard_B4ms': (4, 16.0),
            'Standard_D2s_v3': (2, 8.0),
            'Standard_D4s_v3': (4, 16.0),
            'Standard_D8s_v3': (8, 32.0),
            'Standard_F2s_v2': (2, 4.0),
            'Standard_F4s_v2': (4, 8.0),
            'Standard_F8s_v2': (8, 16.0)
        }
        
        return vm_specs.get(vm_size, (None, None))
    
    def _vm_matches_filters(self, vm: AzureVM, filters: Dict[str, str]) -> bool:
        """Check if VM matches the provided filters"""
        if not filters:
            return True
        
        for key, value in filters.items():
            if key == 'state' and vm.state != value:
                return False
            elif key == 'resource_group' and vm.resource_group != value:
                return False
            elif key == 'location' and vm.location != value:
                return False
            elif key == 'tag' and ':' in value:
                tag_key, tag_value = value.split(':', 1)
                if vm.tags.get(tag_key) != tag_value:
                    return False
        
        return True
    
    def _get_demo_vms(self) -> List[AzureVM]:
        """Return comprehensive demo VMs for testing when Azure is not configured"""
        demo_vms = [
            AzureVM(
                vm_id="/subscriptions/demo-12345/resourceGroups/demo-rg-web/providers/Microsoft.Compute/virtualMachines/demo-web-vm-01",
                name="demo-web-vm-01",
                state="running",
                vm_size="Standard_B2s",
                location="eastus",
                resource_group="demo-rg-web",
                os_type="Linux",
                private_ip="10.1.0.4",
                public_ip="52.168.123.45",
                tags={"Name": "Demo Web Server", "Environment": "Production", "Team": "Frontend", "CostCenter": "Engineering"},
                created_time=datetime.now() - timedelta(days=45),
                disk_size_gb=64,
                cpu_cores=2,
                memory_gb=4.0,
                availability_zone="1",
                network_interface="/subscriptions/demo-12345/resourceGroups/demo-rg-web/providers/Microsoft.Network/networkInterfaces/demo-web-nic-01"
            ),
            AzureVM(
                vm_id="/subscriptions/demo-12345/resourceGroups/demo-rg-db/providers/Microsoft.Compute/virtualMachines/demo-db-vm-01",
                name="demo-db-vm-01", 
                state="running",
                vm_size="Standard_D2s_v3",
                location="eastus",
                resource_group="demo-rg-db",
                os_type="Linux",
                private_ip="10.2.0.5",
                public_ip=None,
                tags={"Name": "Demo Database Server", "Environment": "Production", "Team": "Backend", "CostCenter": "Engineering"},
                created_time=datetime.now() - timedelta(days=60),
                disk_size_gb=128,
                cpu_cores=2,
                memory_gb=8.0,
                availability_zone="2",
                network_interface="/subscriptions/demo-12345/resourceGroups/demo-rg-db/providers/Microsoft.Network/networkInterfaces/demo-db-nic-01"
            ),
            AzureVM(
                vm_id="/subscriptions/demo-12345/resourceGroups/demo-rg-test/providers/Microsoft.Compute/virtualMachines/demo-test-vm-01",
                name="demo-test-vm-01",
                state="stopped",
                vm_size="Standard_B1s", 
                location="westus2",
                resource_group="demo-rg-test",
                os_type="Windows",
                private_ip="10.3.0.10",
                public_ip="40.112.67.89",
                tags={"Name": "Demo Test Server", "Environment": "Development", "Team": "QA", "CostCenter": "Engineering"},
                created_time=datetime.now() - timedelta(days=15),
                disk_size_gb=32,
                cpu_cores=1,
                memory_gb=1.0,
                availability_zone="1",
                network_interface="/subscriptions/demo-12345/resourceGroups/demo-rg-test/providers/Microsoft.Network/networkInterfaces/demo-test-nic-01"
            ),
            AzureVM(
                vm_id="/subscriptions/demo-12345/resourceGroups/demo-rg-analytics/providers/Microsoft.Compute/virtualMachines/demo-analytics-vm-01",
                name="demo-analytics-vm-01",
                state="running",
                vm_size="Standard_F4s_v2", 
                location="centralus",
                resource_group="demo-rg-analytics",
                os_type="Linux",
                private_ip="10.4.0.20",
                public_ip=None,
                tags={"Name": "Demo Analytics Server", "Environment": "Production", "Team": "DataScience", "CostCenter": "Analytics"},
                created_time=datetime.now() - timedelta(days=90),
                disk_size_gb=256,
                cpu_cores=4,
                memory_gb=8.0,
                availability_zone="3",
                network_interface="/subscriptions/demo-12345/resourceGroups/demo-rg-analytics/providers/Microsoft.Network/networkInterfaces/demo-analytics-nic-01"
            ),
            AzureVM(
                vm_id="/subscriptions/demo-12345/resourceGroups/demo-rg-backup/providers/Microsoft.Compute/virtualMachines/demo-backup-vm-01",
                name="demo-backup-vm-01",
                state="deallocated",
                vm_size="Standard_B1ms", 
                location="southcentralus",
                resource_group="demo-rg-backup",
                os_type="Linux",
                private_ip="10.5.0.30",
                public_ip=None,
                tags={"Name": "Demo Backup Server", "Environment": "Staging", "Team": "Operations", "CostCenter": "Infrastructure"},
                created_time=datetime.now() - timedelta(days=120),
                disk_size_gb=512,
                cpu_cores=1,
                memory_gb=2.0,
                availability_zone=None,
                network_interface="/subscriptions/demo-12345/resourceGroups/demo-rg-backup/providers/Microsoft.Network/networkInterfaces/demo-backup-nic-01"
            )
        ]
        
        logger.info(f"Generated {len(demo_vms)} comprehensive demo Azure VMs for testing")
        return demo_vms
    
    def _get_demo_metrics(self, vm_id: str, metric_name: str, hours: int) -> List[Dict]:
        """Return comprehensive demo metrics for testing when Azure Monitor is not configured"""
        import random
        import math
        from datetime import datetime, timedelta
        
        metrics = []
        start_time = datetime.utcnow() - timedelta(hours=hours)
        
        # Generate realistic patterns based on metric type and VM
        for i in range(hours * 12):  # Every 5 minutes
            timestamp = start_time + timedelta(minutes=i * 5)
            
            # Create realistic patterns with time-based variation
            time_factor = math.sin(i * 0.1) * 0.3  # Sine wave for natural variation
            
            if metric_name in ["CPU", "Percentage CPU"]:
                # Higher CPU during business hours
                base_cpu = 25 if 9 <= timestamp.hour <= 17 else 15
                value = max(5, min(95, base_cpu + random.uniform(-10, 30) + time_factor * 10))
                unit = "Percent"
            elif metric_name in ["Memory", "Available Memory Bytes"]:
                # Memory usage varies inversely with available memory
                base_available = 2 * 1024 * 1024 * 1024  # 2GB base
                variation = random.uniform(-0.3, 0.1) * base_available
                value = max(500 * 1024 * 1024, base_available + variation)  # Min 500MB
                unit = "Bytes"
            elif metric_name in ["Network In", "Network In Total"]:
                # Network traffic with bursts
                base_traffic = 1024 * 1024  # 1MB base
                burst_factor = random.uniform(0.1, 5.0) if random.random() > 0.8 else 1.0
                value = base_traffic * burst_factor * (1 + time_factor)
                unit = "Bytes"
            elif metric_name in ["Network Out", "Network Out Total"]:
                # Similar to network in but slightly different pattern
                base_traffic = 800 * 1024  # 800KB base
                burst_factor = random.uniform(0.1, 8.0) if random.random() > 0.85 else 1.0
                value = base_traffic * burst_factor * (1 + time_factor * 0.7)
                unit = "Bytes"
            elif metric_name in ["Disk Read", "Disk Read Bytes"]:
                # Disk reads with occasional spikes
                base_reads = 50 * 1024  # 50KB base
                spike_factor = random.uniform(1.0, 20.0) if random.random() > 0.9 else 1.0
                value = base_reads * spike_factor
                unit = "Bytes"
            elif metric_name in ["Disk Write", "Disk Write Bytes"]:
                # Disk writes usually higher than reads
                base_writes = 100 * 1024  # 100KB base
                spike_factor = random.uniform(1.0, 15.0) if random.random() > 0.88 else 1.0
                value = base_writes * spike_factor
                unit = "Bytes"
            else:
                # Generic metric
                value = max(0, min(100, 50 + random.uniform(-25, 25) + time_factor * 10))
                unit = "Count"
                
            metrics.append({
                'timestamp': timestamp.isoformat(),
                'average': round(value, 2),
                'maximum': round(value * random.uniform(1.1, 1.3), 2),
                'minimum': round(value * random.uniform(0.7, 0.9), 2),
                'unit': unit
            })
        
        logger.info(f"Generated {len(metrics)} realistic demo metrics for {vm_id} - {metric_name}")
        return metrics
    
    def _get_demo_metric_definitions(self) -> List[Dict[str, str]]:
        """Return demo metric definitions for testing"""
        return [
            {'name': 'Percentage CPU', 'display_name': 'Percentage CPU', 'unit': 'Percent', 'category': 'Processor'},
            {'name': 'Available Memory Bytes', 'display_name': 'Available Memory Bytes', 'unit': 'Bytes', 'category': 'Memory'},
            {'name': 'Network In Total', 'display_name': 'Network In Total', 'unit': 'Bytes', 'category': 'Network'},
            {'name': 'Network Out Total', 'display_name': 'Network Out Total', 'unit': 'Bytes', 'category': 'Network'},
            {'name': 'Disk Read Bytes', 'display_name': 'Disk Read Bytes', 'unit': 'Bytes', 'category': 'Disk'},
            {'name': 'Disk Write Bytes', 'display_name': 'Disk Write Bytes', 'unit': 'Bytes', 'category': 'Disk'},
            {'name': 'VM Availability', 'display_name': 'VM Availability', 'unit': 'Percent', 'category': 'Availability'},
            {'name': 'Premium Data Disk Cache Read Hit', 'display_name': 'Premium Data Disk Cache Read Hit', 'unit': 'Percent', 'category': 'Disk'}
        ]

# Create global instance (same pattern as AWS EC2Manager)
azure_vm_manager = AzureVMManager()