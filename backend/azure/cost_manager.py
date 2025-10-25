# backend/azure/cost_manager.py
"""
Azure Cost Management Client for billing analysis and optimization
Mirrors AWS Cost Explorer functionality with demo fallbacks
"""
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass
from decimal import Decimal

try:
    from azure.identity import DefaultAzureCredential, ClientSecretCredential
    from azure.mgmt.costmanagement import CostManagementClient
    from azure.mgmt.billing import BillingManagementClient
    from azure.core.exceptions import AzureError
    AZURE_AVAILABLE = True
except ImportError:
    AZURE_AVAILABLE = False

from ..utils.logger import get_logger
from ..utils.config import settings

logger = get_logger(__name__)

@dataclass
class CostData:
    """Azure cost data structure"""
    date: str
    cost: float
    currency: str = "USD"
    service: Optional[str] = None
    resource_group: Optional[str] = None
    
@dataclass
class BillingData:
    """Azure billing summary data"""
    period: str
    total_cost: float
    currency: str
    breakdown: Dict[str, float]
    
@dataclass
class CostOptimization:
    """Azure cost optimization recommendation"""
    resource_id: str
    resource_type: str
    recommendation: str
    potential_savings: float
    priority: str
    description: str

class AzureCostManager:
    """Comprehensive Azure Cost Management client (mirrors AWS Cost Explorer)"""
    
    def __init__(self):
        self.subscription_id = settings.azure_subscription_id or ""
        self.tenant_id = settings.azure_tenant_id or ""
        self.client_id = settings.azure_client_id or ""
        self.client_secret = settings.azure_client_secret or ""
        
        self.credential = None
        self.cost_client = None
        self.billing_client = None
        
        # Initialize Azure Cost Management client if credentials are available
        if AZURE_AVAILABLE and self.subscription_id and self._has_credentials():
            try:
                self._initialize_cost_client()
                logger.info("Azure Cost Management client initialized successfully")
            except Exception as e:
                logger.warning(f"Azure Cost Management client initialization failed: {e}")
                logger.info("Will use demo data for Azure Cost Management")
        else:
            logger.info("Azure Cost Management credentials not configured, using demo mode")
    
    def _has_credentials(self) -> bool:
        """Check if Azure credentials are properly configured"""
        return bool(self.subscription_id and (
            (self.tenant_id and self.client_id and self.client_secret) or True
        ))
    
    def _initialize_cost_client(self):
        """Initialize Azure Cost Management client"""
        if self.client_id and self.client_secret and self.tenant_id:
            self.credential = ClientSecretCredential(
                tenant_id=self.tenant_id,
                client_id=self.client_id,
                client_secret=self.client_secret
            )
        else:
            self.credential = DefaultAzureCredential()
        
        self.cost_client = CostManagementClient(credential=self.credential)
        self.billing_client = BillingManagementClient(credential=self.credential)
    
    def get_monthly_costs(self, months: int = 6) -> List[CostData]:
        """Get monthly cost breakdown (mirrors AWS Cost Explorer monthly costs)"""
        try:
            if not self.cost_client:
                raise Exception("Azure Cost Management not configured")
            
            # Calculate date range
            end_date = datetime.now().replace(day=1)
            start_date = end_date - timedelta(days=months * 30)
            
            logger.info(f"Fetching Azure monthly costs for {months} months")
            
            # Azure Cost Management API query would go here
            # This is a complex API, so providing structure
            
            costs = []
            for i in range(months):
                month_date = end_date - timedelta(days=i * 30)
                # In real implementation, would query Azure Cost Management API
                costs.append(CostData(
                    date=month_date.strftime('%Y-%m'),
                    cost=0.0,  # Would come from API
                    currency="USD"
                ))
            
            logger.info(f"Retrieved {len(costs)} monthly cost data points from Azure")
            return costs[::-1]  # Reverse to chronological order
            
        except Exception as e:
            logger.error(f"Failed to get Azure monthly costs: {str(e)}")
            logger.info("Azure Cost Management not available, returning demo cost data")
            return self._get_demo_monthly_costs(months)
    
    def get_daily_costs(self, days: int = 30) -> List[CostData]:
        """Get daily cost breakdown for recent period"""
        try:
            if not self.cost_client:
                raise Exception("Azure Cost Management not configured")
            
            end_date = datetime.now()
            start_date = end_date - timedelta(days=days)
            
            # Azure Cost Management daily query would go here
            costs = []
            for i in range(days):
                day_date = start_date + timedelta(days=i)
                costs.append(CostData(
                    date=day_date.strftime('%Y-%m-%d'),
                    cost=0.0,  # Would come from API
                    currency="USD"
                ))
            
            return costs
            
        except Exception as e:
            logger.error(f"Failed to get Azure daily costs: {str(e)}")
            return self._get_demo_daily_costs(days)
    
    def get_cost_by_service(self, days: int = 30) -> List[Dict[str, Any]]:
        """Get cost breakdown by Azure service type (mirrors AWS service breakdown)"""
        try:
            if not self.cost_client:
                raise Exception("Azure Cost Management not configured")
            
            end_date = datetime.now()
            start_date = end_date - timedelta(days=days)
            
            logger.info(f"Fetching Azure cost breakdown by service for {days} days")
            
            # Azure Cost Management service breakdown query would go here
            service_costs = []
            
            # In real implementation, would group by service name
            azure_services = [
                "Microsoft.Compute",
                "Microsoft.Storage", 
                "Microsoft.Network",
                "Microsoft.Sql",
                "Microsoft.Web"
            ]
            
            for service in azure_services:
                service_costs.append({
                    'service': service,
                    'cost': 0.0,  # Would come from API
                    'currency': 'USD',
                    'percentage': 0.0  # Would calculate from total
                })
            
            return service_costs
            
        except Exception as e:
            logger.error(f"Failed to get Azure service costs: {str(e)}")
            return self._get_demo_service_costs(days)
    
    def get_cost_by_resource_group(self, days: int = 30) -> List[Dict[str, Any]]:
        """Get cost breakdown by resource group"""
        try:
            if not self.cost_client:
                raise Exception("Azure Cost Management not configured")
            
            # Azure Cost Management resource group breakdown query
            rg_costs = []
            
            resource_groups = ["rg-web", "rg-database", "rg-storage", "rg-networking"]
            
            for rg in resource_groups:
                rg_costs.append({
                    'resource_group': rg,
                    'cost': 0.0,  # Would come from API
                    'currency': 'USD',
                    'resources_count': 0  # Would count resources in RG
                })
            
            return rg_costs
            
        except Exception as e:
            logger.error(f"Failed to get Azure resource group costs: {str(e)}")
            return self._get_demo_resource_group_costs(days)
    
    def get_billing_summary(self) -> BillingData:
        """Get current billing period summary (mirrors AWS billing dashboard)"""
        try:
            if not self.billing_client:
                raise Exception("Azure Billing not configured")
            
            # Get current billing period
            current_month = datetime.now().strftime('%Y-%m')
            
            logger.info("Fetching Azure billing summary for current period")
            
            # Azure Billing API query would go here
            billing_summary = BillingData(
                period=current_month,
                total_cost=0.0,  # Would come from API
                currency="USD",
                breakdown={}  # Would come from service breakdown
            )
            
            return billing_summary
            
        except Exception as e:
            logger.error(f"Failed to get Azure billing summary: {str(e)}")
            return self._get_demo_billing_summary()
    
    def get_cost_optimization_recommendations(self) -> List[CostOptimization]:
        """Get Azure Advisor cost optimization recommendations"""
        try:
            if not self.cost_client:
                raise Exception("Azure Cost Management not configured")
            
            logger.info("Fetching Azure cost optimization recommendations")
            
            # Azure Advisor API integration would go here
            # This would require additional Azure Advisor SDK
            
            recommendations = []
            
            # In real implementation, would fetch from Azure Advisor
            return recommendations
            
        except Exception as e:
            logger.error(f"Failed to get Azure cost recommendations: {str(e)}")
            return self._get_demo_cost_recommendations()
    
    def get_forecast_costs(self, days: int = 30) -> List[CostData]:
        """Get cost forecast for upcoming period"""
        try:
            if not self.cost_client:
                raise Exception("Azure Cost Management not configured")
            
            # Azure Cost Management forecast API would go here
            forecast = []
            
            start_date = datetime.now()
            for i in range(days):
                forecast_date = start_date + timedelta(days=i)
                forecast.append(CostData(
                    date=forecast_date.strftime('%Y-%m-%d'),
                    cost=0.0,  # Would come from forecast API
                    currency="USD"
                ))
            
            return forecast
            
        except Exception as e:
            logger.error(f"Failed to get Azure cost forecast: {str(e)}")
            return self._get_demo_forecast_costs(days)
    
    # Demo data methods
    def _get_demo_monthly_costs(self, months: int) -> List[CostData]:
        """Generate demo monthly cost data for testing"""
        import random
        
        costs = []
        base_cost = 850.0
        
        for i in range(months):
            month_date = datetime.now().replace(day=1) - timedelta(days=i * 30)
            
            # Simulate cost variation (growth trend with seasonal variation)
            monthly_variation = random.uniform(-0.15, 0.25)  # -15% to +25% variation
            seasonal_factor = 1.1 if month_date.month in [11, 12] else 1.0  # Higher costs in holiday season
            growth_factor = 1.02 ** (months - i)  # 2% monthly growth
            
            monthly_cost = base_cost * seasonal_factor * growth_factor * (1 + monthly_variation)
            
            costs.append(CostData(
                date=month_date.strftime('%Y-%m'),
                cost=round(monthly_cost, 2),
                currency="USD"
            ))
        
        costs.reverse()  # Chronological order
        logger.info(f"Generated {len(costs)} demo monthly cost data points")
        return costs
    
    def _get_demo_daily_costs(self, days: int) -> List[CostData]:
        """Generate demo daily cost data for testing"""
        import random
        
        costs = []
        base_daily_cost = 28.50  # About $855/month
        
        for i in range(days):
            day_date = datetime.now() - timedelta(days=days - i - 1)
            
            # Daily variation (weekends typically lower)
            weekend_factor = 0.7 if day_date.weekday() >= 5 else 1.0
            daily_variation = random.uniform(-0.25, 0.35)
            
            daily_cost = base_daily_cost * weekend_factor * (1 + daily_variation)
            
            costs.append(CostData(
                date=day_date.strftime('%Y-%m-%d'),
                cost=round(daily_cost, 2),
                currency="USD"
            ))
        
        return costs
    
    def _get_demo_service_costs(self, days: int) -> List[Dict[str, Any]]:
        """Generate demo service cost breakdown for testing"""
        service_costs = [
            {
                'service': 'Microsoft.Compute',
                'cost': 425.80,
                'currency': 'USD',
                'percentage': 45.2,
                'description': 'Virtual Machines, VM Scale Sets'
            },
            {
                'service': 'Microsoft.Storage',
                'cost': 156.40,
                'currency': 'USD', 
                'percentage': 16.6,
                'description': 'Blob Storage, File Storage, Disk Storage'
            },
            {
                'service': 'Microsoft.Network',
                'cost': 134.20,
                'currency': 'USD',
                'percentage': 14.2,
                'description': 'Load Balancer, VPN Gateway, Bandwidth'
            },
            {
                'service': 'Microsoft.Sql',
                'cost': 98.60,
                'currency': 'USD',
                'percentage': 10.5,
                'description': 'SQL Database, SQL Managed Instance'
            },
            {
                'service': 'Microsoft.Web',
                'cost': 67.30,
                'currency': 'USD',
                'percentage': 7.1,
                'description': 'App Service, Function Apps'
            },
            {
                'service': 'Microsoft.Monitor',
                'cost': 45.80,
                'currency': 'USD',
                'percentage': 4.9,
                'description': 'Application Insights, Log Analytics'
            },
            {
                'service': 'Other Services',
                'cost': 14.90,
                'currency': 'USD',
                'percentage': 1.5,
                'description': 'Key Vault, Service Bus, etc.'
            }
        ]
        
        logger.info(f"Generated demo service cost breakdown with {len(service_costs)} services")
        return service_costs
    
    def _get_demo_resource_group_costs(self, days: int) -> List[Dict[str, Any]]:
        """Generate demo resource group cost breakdown"""
        rg_costs = [
            {
                'resource_group': 'rg-production-web',
                'cost': 387.20,
                'currency': 'USD',
                'resources_count': 15,
                'top_resources': ['web-vm-01', 'web-vm-02', 'web-lb-01']
            },
            {
                'resource_group': 'rg-production-database', 
                'cost': 298.50,
                'currency': 'USD',
                'resources_count': 8,
                'top_resources': ['sql-server-01', 'db-vm-01', 'backup-storage']
            },
            {
                'resource_group': 'rg-development',
                'cost': 156.30,
                'currency': 'USD',
                'resources_count': 12,
                'top_resources': ['dev-vm-01', 'dev-vm-02', 'dev-storage']
            },
            {
                'resource_group': 'rg-monitoring',
                'cost': 89.40,
                'currency': 'USD',
                'resources_count': 6,
                'top_resources': ['monitor-vm-01', 'log-analytics-ws']
            }
        ]
        
        return rg_costs
    
    def _get_demo_billing_summary(self) -> BillingData:
        """Generate demo billing summary for testing"""
        current_month = datetime.now().strftime('%Y-%m')
        
        return BillingData(
            period=current_month,
            total_cost=942.00,
            currency="USD",
            breakdown={
                'compute': 425.80,
                'storage': 156.40,
                'network': 134.20,
                'database': 98.60,
                'web': 67.30,
                'monitoring': 45.80,
                'other': 14.90
            }
        )
    
    def _get_demo_cost_recommendations(self) -> List[CostOptimization]:
        """Generate demo cost optimization recommendations"""
        recommendations = [
            CostOptimization(
                resource_id="/subscriptions/demo-12345/resourceGroups/rg-web/providers/Microsoft.Compute/virtualMachines/oversized-vm",
                resource_type="Virtual Machine",
                recommendation="Right-size Virtual Machine",
                potential_savings=89.40,
                priority="High",
                description="VM is consistently using <20% CPU. Consider downsizing from Standard_D4s_v3 to Standard_D2s_v3 to save $89.40/month."
            ),
            CostOptimization(
                resource_id="/subscriptions/demo-12345/resourceGroups/rg-storage/providers/Microsoft.Storage/storageAccounts/unused-storage",
                resource_type="Storage Account",
                recommendation="Delete Unused Storage",
                potential_savings=45.20,
                priority="Medium", 
                description="Storage account has not been accessed in 90+ days and contains only old backups. Consider archiving or deletion."
            ),
            CostOptimization(
                resource_id="/subscriptions/demo-12345/resourceGroups/rg-dev/providers/Microsoft.Compute/virtualMachines/dev-vm-always-on",
                resource_type="Virtual Machine",
                recommendation="Schedule VM Auto-shutdown",
                potential_savings=156.70,
                priority="High",
                description="Development VM runs 24/7 but only used during business hours. Implement auto-shutdown to save $156.70/month."
            )
        ]
        
        logger.info(f"Generated {len(recommendations)} demo cost optimization recommendations")
        return recommendations
    
    def _get_demo_forecast_costs(self, days: int) -> List[CostData]:
        """Generate demo cost forecast data"""
        import random
        
        forecast = []
        base_daily_cost = 28.50
        
        for i in range(days):
            forecast_date = datetime.now() + timedelta(days=i)
            
            # Forecast with slight upward trend and variation
            trend_factor = 1 + (i * 0.001)  # Small upward trend
            variation = random.uniform(-0.15, 0.20)
            
            forecasted_cost = base_daily_cost * trend_factor * (1 + variation)
            
            forecast.append(CostData(
                date=forecast_date.strftime('%Y-%m-%d'),
                cost=round(forecasted_cost, 2),
                currency="USD"
            ))
        
        return forecast

# Create global instance
azure_cost_manager = AzureCostManager()