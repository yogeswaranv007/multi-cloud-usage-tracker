# backend/models/schemas.py
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum

# Enums
class ResourceType(str, Enum):
    EC2 = "ec2"
    RDS = "rds"
    S3 = "s3"
    LAMBDA = "lambda"
    ECS = "ecs"

class AlertSeverity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class AlertStatus(str, Enum):
    ACTIVE = "active"
    ACKNOWLEDGED = "acknowledged"
    RESOLVED = "resolved"

class AlertType(str, Enum):
    CPU_HIGH = "cpu_high"
    MEMORY_HIGH = "memory_high"
    DISK_HIGH = "disk_high"
    NETWORK_HIGH = "network_high"
    COST_HIGH = "cost_high"
    ANOMALY_DETECTED = "anomaly_detected"
    INSTANCE_DOWN = "instance_down"
    SECURITY_ALERT = "security_alert"
    PERFORMANCE_DEGRADATION = "performance_degradation"

class InstanceState(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    STOPPING = "stopping"
    STOPPED = "stopped"
    SHUTTING_DOWN = "shutting-down"
    TERMINATED = "terminated"

# Base Models
class BaseResponse(BaseModel):
    success: bool
    message: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class PaginatedResponse(BaseResponse):
    total: int
    page: int
    page_size: int
    total_pages: int

# EC2 Models
class EC2Instance(BaseModel):
    instance_id: str
    instance_type: str
    state: InstanceState
    launch_time: datetime
    public_ip: Optional[str] = None
    private_ip: Optional[str] = None
    availability_zone: str
    vpc_id: str
    subnet_id: str
    tags: Dict[str, str] = Field(default_factory=dict)
    platform: Optional[str] = None
    architecture: str
    root_device_type: str
    monitoring_state: str

class EC2Metrics(BaseModel):
    instance_id: str
    timestamp: datetime
    # Generic value for easier consumption in APIs that don't care about metric-specific fields
    value: Optional[float] = None
    cpu_utilization: float = Field(ge=0, le=100)
    memory_utilization: Optional[float] = Field(None, ge=0, le=100)
    disk_utilization: Optional[float] = Field(None, ge=0, le=100)
    network_in: Optional[float] = None
    network_out: Optional[float] = None
    # Unit for the metric value, as returned by CloudWatch (e.g., Percent, Bytes)
    unit: Optional[str] = None

class EC2InstanceRequest(BaseModel):
    instance_type: str = Field(..., description="EC2 instance type")
    image_id: str = Field(..., description="AMI ID")
    key_name: Optional[str] = Field(None, description="Key pair name")
    security_groups: List[str] = Field(default_factory=list)
    subnet_id: str = Field(..., description="Subnet ID")
    tags: Dict[str, str] = Field(default_factory=dict)

# Cost Models
class CostData(BaseModel):
    service: str
    cost: float = Field(ge=0)
    currency: str = "USD"
    date: datetime
    region: Optional[str] = None
    resource_id: Optional[str] = None
    tags: Dict[str, str] = Field(default_factory=dict)

class CostOptimizationSuggestion(BaseModel):
    resource_id: str
    resource_type: ResourceType
    current_cost: float
    potential_savings: float
    recommendation: str
    action: str
    priority: AlertSeverity
    estimated_impact: str
    # Optional fields used by ML routes
    suggestion_id: Optional[str] = None
    suggestion_type: Optional[str] = None
    description: Optional[str] = None
    estimated_monthly_savings: Optional[float] = None
    risk_level: Optional[str] = None
    implementation_effort: Optional[str] = None

class CostAlert(BaseModel):
    alert_id: str
    service: str
    cost_threshold: float
    current_cost: float
    severity: AlertSeverity
    message: str
    timestamp: datetime
    status: AlertStatus = AlertStatus.ACTIVE

# Monitoring Models
class ResourceMetrics(BaseModel):
    resource_id: str
    metric_name: str
    value: float
    unit: str
    timestamp: datetime
    period: int

class ResourceStatus(BaseModel):
    resource_id: str
    resource_type: ResourceType
    status: str
    region: Optional[str] = None
    last_updated: datetime
    metrics: Dict[str, Any] = Field(default_factory=dict)

class MonitoringAlert(BaseModel):
    alert_id: str
    resource_id: str
    resource_type: ResourceType
    alert_type: str
    severity: str
    message: str
    timestamp: datetime
    status: str
    threshold: Optional[float] = None
    current_value: Optional[float] = None

class MonitoringThreshold(BaseModel):
    resource_type: ResourceType
    metric_name: str
    threshold_value: float
    comparison_operator: str = Field(..., pattern=r"^(>|<|>=|<=|==|!=)$")
    severity: AlertSeverity
    enabled: bool = True

# Alert Models
class Alert(BaseModel):
    alert_id: str
    resource_id: str
    resource_type: ResourceType
    # Some routes/components use alert_type to categorize alerts
    alert_type: Optional[str] = None
    metric_name: str
    current_value: float
    threshold_value: float
    severity: AlertSeverity
    message: str
    timestamp: datetime
    status: AlertStatus = AlertStatus.ACTIVE
    acknowledged_by: Optional[str] = None
    acknowledged_at: Optional[datetime] = None
    resolved_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

class AlertRule(BaseModel):
    rule_id: str
    name: str
    description: str
    resource_type: ResourceType
    metric_name: str
    threshold_value: float
    # Some routes use 'threshold' field name
    threshold: float = 0
    comparison_operator: str
    severity: AlertSeverity
    enabled: bool = True
    is_active: bool = True
    notification_channels: List[str] = Field(default_factory=list)
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

class AlertNotification(BaseModel):
    alert_id: str
    channel: str  # email, slack, webhook
    recipients: List[str] = Field(default_factory=list)
    message: str
    status: str = "queued"
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class NotificationChannel(BaseModel):
    channel_id: str
    name: str
    type: str  # email, slack, webhook
    config: Dict[str, Any]
    enabled: bool = True

# ML Models
class AnomalyDetectionResult(BaseModel):
    resource_id: str
    resource_type: ResourceType
    metric_name: str
    timestamp: datetime
    current_value: float
    predicted_value: float
    anomaly_score: float
    is_anomaly: bool
    confidence: float
    severity: AlertSeverity

class CostPrediction(BaseModel):
    service: str
    current_month_cost: float
    predicted_next_month: float
    confidence_interval: Dict[str, float]
    trend: str  # increasing, decreasing, stable
    factors: List[str]

# Chaos Monkey Models
class ChaosTest(BaseModel):
    test_id: str
    name: str
    description: str
    resource_type: ResourceType
    resource_id: str
    test_type: str  # termination, network, cpu_spike
    probability: float = Field(ge=0, le=1)
    enabled: bool = True
    is_active: bool = True
    last_executed: Optional[datetime] = None
    execution_count: int = 0
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

class MLModelInfo(BaseModel):
    name: str
    version: str
    status: str
    last_trained_at: Optional[datetime] = None

class ChaosTestResult(BaseModel):
    test_id: str
    execution_time: datetime
    success: bool
    details: Dict[str, Any]
    recovery_time: Optional[float] = None  # seconds
    impact_assessment: str
    # Optional fields used by some routes for richer execution tracking
    execution_id: Optional[str] = None
    status: Optional[str] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    error_message: Optional[str] = None
    resource_id: Optional[str] = None

# API Request/Response Models
class CreateInstanceRequest(BaseModel):
    instance_type: str
    image_id: str
    key_name: Optional[str] = None
    security_groups: List[str] = Field(default_factory=list)
    subnet_id: str
    tags: Dict[str, str] = Field(default_factory=dict)

class UpdateInstanceRequest(BaseModel):
    instance_type: Optional[str] = None
    tags: Optional[Dict[str, str]] = None

class MonitoringQuery(BaseModel):
    resource_type: ResourceType
    resource_id: Optional[str] = None
    start_time: datetime
    end_time: datetime
    metrics: List[str] = Field(default_factory=list)
    granularity: str = "5Minutes"

class AlertQuery(BaseModel):
    status: Optional[AlertStatus] = None
    severity: Optional[AlertSeverity] = None
    resource_type: Optional[ResourceType] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    page: int = 1
    page_size: int = 50

# Dashboard Models
class DashboardSummary(BaseModel):
    total_instances: int
    running_instances: int
    stopped_instances: int
    total_cost: float
    monthly_cost_trend: List[float]
    active_alerts: int
    critical_alerts: int
    resource_utilization: Dict[str, float]
    cost_by_service: Dict[str, float]

class DashboardMetrics(BaseModel):
    total_resources: int
    running_resources: int
    stopped_resources: int
    total_cost: float
    avg_cpu_utilization: float
    resource_distribution: Dict[str, int]
    last_updated: datetime
    monitoring_period_hours: int
