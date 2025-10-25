"""
Enhanced Alert Manager with SNS integration
"""
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from enum import Enum
import json

from .sns_manager import SNSManager
from .ec2_manager import EC2Manager
from .cost_explorer import CostExplorer
from ..models.schemas import Alert, AlertSeverity, AlertType

logger = logging.getLogger(__name__)

class AlertManager:
    """Manages alerts and notifications"""
    
    def __init__(self, sns_manager: SNSManager, ec2_manager: EC2Manager, cost_explorer: CostExplorer):
        self.sns_manager = sns_manager
        self.ec2_manager = ec2_manager
        self.cost_explorer = cost_explorer
        self.alerts_storage = []  # In-memory storage for demo
        self.alert_rules = self._initialize_alert_rules()
    
    def _initialize_alert_rules(self) -> Dict[str, Any]:
        """Initialize default alert rules"""
        return {
            'cpu_threshold': 80.0,
            'memory_threshold': 90.0,
            'disk_threshold': 85.0,
            'network_threshold': 1000000,  # bytes
            'cost_threshold': 100.0,  # USD
            'anomaly_threshold': 0.7
        }
    
    def create_alert(self, 
                    alert_type: AlertType,
                    severity: AlertSeverity,
                    title: str,
                    description: str,
                    resource_id: str,
                    resource_type: str = "EC2",
                    metadata: Optional[Dict[str, Any]] = None) -> Alert:
        """Create a new alert"""
        alert = Alert(
            id=f"alert_{len(self.alerts_storage) + 1}_{int(datetime.utcnow().timestamp())}",
            type=alert_type,
            severity=severity,
            title=title,
            description=description,
            resource_id=resource_id,
            resource_type=resource_type,
            status="active",
            created_at=datetime.utcnow(),
            metadata=metadata or {}
        )
        
        self.alerts_storage.append(alert)
        logger.info(f"Created alert: {alert.id} - {title}")
        
        # Send SNS notification
        try:
            self._send_sns_notification(alert)
        except Exception as e:
            logger.error(f"Failed to send SNS notification: {str(e)}")
        
        return alert
    
    def _send_sns_notification(self, alert: Alert):
        """Send SNS notification for alert"""
        try:
            if alert.type == AlertType.CPU_HIGH:
                self.sns_manager.send_cpu_alert(
                    alert.resource_id,
                    alert.metadata.get('current_value', 0),
                    self.alert_rules['cpu_threshold']
                )
            elif alert.type == AlertType.NETWORK_HIGH:
                self.sns_manager.send_network_alert(
                    alert.resource_id,
                    alert.metadata.get('current_value', 0),
                    self.alert_rules['network_threshold']
                )
            elif alert.type == AlertType.ANOMALY_DETECTED:
                self.sns_manager.send_anomaly_alert(
                    alert.resource_id,
                    alert.metadata.get('anomaly_type', 'Unknown'),
                    alert.metadata.get('score', 0),
                    alert.metadata.get('current_value', 0),
                    alert.metadata.get('predicted_value', 0)
                )
            elif alert.type == AlertType.COST_HIGH:
                self.sns_manager.send_cost_alert(
                    alert.metadata.get('current_cost', 0),
                    alert.metadata.get('budget', 0)
                )
            else:
                # Generic alert
                self.sns_manager.send_alert(
                    f"Cloud Monitor Alert - {alert.title}",
                    f"{alert.description}\n\nResource: {alert.resource_id}\nType: {alert.resource_type}"
                )
        except Exception as e:
            logger.error(f"Failed to send SNS notification for alert {alert.id}: {str(e)}")
    
    def check_cpu_alerts(self, instance_id: str, cpu_utilization: float) -> Optional[Alert]:
        """Check for CPU utilization alerts"""
        if cpu_utilization >= self.alert_rules['cpu_threshold']:
            return self.create_alert(
                AlertType.CPU_HIGH,
                AlertSeverity.CRITICAL if cpu_utilization >= 95 else AlertSeverity.WARNING,
                f"High CPU Utilization - {instance_id}",
                f"CPU utilization is {cpu_utilization:.2f}%, exceeding threshold of {self.alert_rules['cpu_threshold']}%",
                instance_id,
                "EC2",
                {
                    'current_value': cpu_utilization,
                    'threshold': self.alert_rules['cpu_threshold'],
                    'metric_type': 'CPUUtilization'
                }
            )
        return None
    
    def check_network_alerts(self, instance_id: str, network_usage: float) -> Optional[Alert]:
        """Check for network usage alerts"""
        if network_usage >= self.alert_rules['network_threshold']:
            return self.create_alert(
                AlertType.NETWORK_HIGH,
                AlertSeverity.CRITICAL if network_usage >= self.alert_rules['network_threshold'] * 2 else AlertSeverity.WARNING,
                f"High Network Usage - {instance_id}",
                f"Network usage is {network_usage:,.0f} bytes, exceeding threshold of {self.alert_rules['network_threshold']:,.0f} bytes",
                instance_id,
                "EC2",
                {
                    'current_value': network_usage,
                    'threshold': self.alert_rules['network_threshold'],
                    'metric_type': 'NetworkIn'
                }
            )
        return None
    
    def check_anomaly_alerts(self, instance_id: str, anomaly_type: str, score: float, 
                           current_value: float, predicted_value: float) -> Optional[Alert]:
        """Check for anomaly alerts"""
        if score >= self.alert_rules['anomaly_threshold']:
            severity = AlertSeverity.CRITICAL if score >= 0.8 else AlertSeverity.WARNING
            return self.create_alert(
                AlertType.ANOMALY_DETECTED,
                severity,
                f"Anomaly Detected - {instance_id}",
                f"Anomaly detected in {anomaly_type} with score {score:.2f}. Current: {current_value:.2f}, Predicted: {predicted_value:.2f}",
                instance_id,
                "EC2",
                {
                    'anomaly_type': anomaly_type,
                    'score': score,
                    'current_value': current_value,
                    'predicted_value': predicted_value
                }
            )
        return None
    
    def check_cost_alerts(self, current_cost: float, budget: float) -> Optional[Alert]:
        """Check for cost alerts"""
        if current_cost >= budget:
            return self.create_alert(
                AlertType.COST_HIGH,
                AlertSeverity.CRITICAL,
                "Budget Exceeded",
                f"Current cost ${current_cost:.2f} exceeds budget ${budget:.2f}",
                "billing",
                "Cost",
                {
                    'current_cost': current_cost,
                    'budget': budget,
                    'overspend': current_cost - budget
                }
            )
        return None
    
    def get_alerts(self, 
                  status: Optional[str] = None,
                  severity: Optional[AlertSeverity] = None,
                  resource_id: Optional[str] = None,
                  limit: int = 50) -> List[Alert]:
        """Get alerts with optional filtering"""
        alerts = self.alerts_storage.copy()
        
        if status:
            alerts = [a for a in alerts if a.status == status]
        
        if severity:
            alerts = [a for a in alerts if a.severity == severity]
        
        if resource_id:
            alerts = [a for a in alerts if a.resource_id == resource_id]
        
        # Sort by created_at descending
        alerts.sort(key=lambda x: x.created_at, reverse=True)
        
        return alerts[:limit]
    
    def get_alert(self, alert_id: str) -> Optional[Alert]:
        """Get a specific alert by ID"""
        for alert in self.alerts_storage:
            if alert.id == alert_id:
                return alert
        return None
    
    def update_alert_status(self, alert_id: str, status: str) -> bool:
        """Update alert status"""
        alert = self.get_alert(alert_id)
        if alert:
            alert.status = status
            alert.updated_at = datetime.utcnow()
            logger.info(f"Updated alert {alert_id} status to {status}")
            return True
        return False
    
    def acknowledge_alert(self, alert_id: str) -> bool:
        """Acknowledge an alert"""
        return self.update_alert_status(alert_id, "acknowledged")
    
    def resolve_alert(self, alert_id: str) -> bool:
        """Resolve an alert"""
        return self.update_alert_status(alert_id, "resolved")
    
    def get_alert_stats(self) -> Dict[str, Any]:
        """Get alert statistics"""
        total_alerts = len(self.alerts_storage)
        active_alerts = len([a for a in self.alerts_storage if a.status == "active"])
        critical_alerts = len([a for a in self.alerts_storage if a.severity == AlertSeverity.CRITICAL])
        warning_alerts = len([a for a in self.alerts_storage if a.severity == AlertSeverity.WARNING])
        
        return {
            'total': total_alerts,
            'active': active_alerts,
            'critical': critical_alerts,
            'warning': warning_alerts,
            'resolved': total_alerts - active_alerts
        }
    
    def cleanup_old_alerts(self, days: int = 30):
        """Clean up old resolved alerts"""
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        initial_count = len(self.alerts_storage)
        
        self.alerts_storage = [
            alert for alert in self.alerts_storage
            if alert.status != "resolved" or alert.created_at > cutoff_date
        ]
        
        removed_count = initial_count - len(self.alerts_storage)
        logger.info(f"Cleaned up {removed_count} old alerts")
        return removed_count


# Create a singleton instance for import
try:
    from .sns_manager import sns_manager
    from .ec2_manager import ec2_manager
    from .cost_explorer import cost_explorer
    alert_manager = AlertManager(sns_manager, ec2_manager, cost_explorer)
except ImportError:
    alert_manager = None

