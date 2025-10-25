# backend/utils/config.py
from pydantic_settings import BaseSettings
from typing import Optional
import os

class Settings(BaseSettings):
    # AWS Configuration
    aws_access_key_id: str = ""
    aws_secret_access_key: str = ""
    aws_region: str = "ap-south-1"  # Default to your region
    aws_cost_center: Optional[str] = None
    aws_billing_account: Optional[str] = None
    
    # Azure Configuration  
    azure_subscription_id: str = ""
    azure_tenant_id: str = ""
    azure_client_id: str = ""
    azure_client_secret: str = ""
    azure_resource_group: str = ""
    azure_location: str = "East US"  # Default Azure region
    
    # Azure Cost Management
    azure_billing_account_id: Optional[str] = None
    azure_enrollment_id: Optional[str] = None
    
    # Cloud Provider Selection
    cloud_provider: str = "aws"  # aws, azure, multi
    
    # Application Configuration
    debug: bool = False  # Disable debug mode to reduce logging
    log_level: str = "WARNING"  # Reduce log verbosity
    app_name: str = "Cloud Monitor"
    version: str = "1.0.0"
    
    # Database Configuration (for future use)
    database_url: Optional[str] = None
    
    # Email Configuration for Alerts
    smtp_server: Optional[str] = None
    smtp_port: int = 587
    smtp_username: Optional[str] = None
    smtp_password: Optional[str] = None
    smtp_use_ssl: bool = False
    smtp_debug: bool = False
    
    # Slack Configuration for Alerts
    slack_webhook_url: Optional[str] = None
    slack_channel: Optional[str] = None
    
    # Monitoring Configuration
    monitoring_interval: int = 60  # seconds
    alert_threshold_cpu: float = 80.0
    alert_threshold_memory: float = 80.0
    alert_threshold_disk: float = 85.0
    cost_alert_threshold: float = 100.0  # USD
    
    # ML Configuration
    ml_model_path: str = "models/"
    anomaly_detection_enabled: bool = True
    cost_optimization_enabled: bool = True
    
    # Chaos Monkey Configuration
    chaos_monkey_enabled: bool = True
    chaos_monkey_probability: float = 0.1
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False

# Create global settings instance
settings = Settings()

# Load from environment variables
def load_env_vars():
    """Load environment variables from .env file"""
    # Try multiple possible locations for the .env file
    possible_paths = [
        os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env"),  # backend/.env
        os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), ".env"),  # root/.env
        ".env"  # current directory
    ]
    
    for env_file in possible_paths:
        if os.path.exists(env_file):
            from dotenv import load_dotenv
            load_dotenv(env_file)
            print(f"Loaded environment variables from: {env_file}")
            break
    else:
        print("Warning: No .env file found. AWS credentials may not be loaded.")

# Load environment variables on import
load_env_vars()

def get_config():
    """Get the global configuration instance"""
    return settings
