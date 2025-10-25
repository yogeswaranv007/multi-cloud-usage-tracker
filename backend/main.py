# backend/main.py
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
import uvicorn
from contextlib import asynccontextmanager
import logging

# Import routers and utils with support for direct script execution
try:
    from api import ec2_routes, cost_routes, monitoring_routes, alert_routes, ml_routes, chaos_routes, logs_routes, ai_insights_routes, enhanced_alert_routes, optimization_routes, azure_routes, azure_cost_routes, azure_monitor_routes, azure_notification_routes, multi_cloud_routes
    from utils.config import settings
    from utils.logger import setup_logging
    from utils.rate_limit import SimpleRateLimiter
except ImportError:  # Allow running as: python backend/main.py
    import os, sys
    sys.path.append(os.path.dirname(os.path.dirname(__file__)))
    from backend.api import ec2_routes, cost_routes, monitoring_routes, alert_routes, ml_routes, chaos_routes, logs_routes, ai_insights_routes, enhanced_alert_routes, optimization_routes, azure_routes, azure_cost_routes, azure_monitor_routes, azure_notification_routes, multi_cloud_routes
    from backend.utils.config import settings
    from backend.utils.logger import setup_logging
    from backend.utils.rate_limit import SimpleRateLimiter

# Setup logging
setup_logging()
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Starting Cloud Monitor Backend...")
    yield
    # Shutdown
    logger.info("Shutting down Cloud Monitor Backend...")

app = FastAPI(
    title="Cloud Monitor Backend", 
    version="1.0",
    description="Advanced Cloud Resource Monitoring with AI/ML Capabilities",
    lifespan=lifespan
)

# Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["*"]  # Configure appropriately for production
)

# Basic rate limiting
app.add_middleware(SimpleRateLimiter, window_seconds=10, max_requests=100)

# Register routers
app.include_router(multi_cloud_routes.router, tags=["Multi-Cloud Management"])
app.include_router(ec2_routes.router, prefix="/api/v1/ec2", tags=["EC2 Management"])
app.include_router(azure_routes.router, prefix="/api/v1/azure", tags=["Azure Management"])
app.include_router(azure_cost_routes.router, tags=["Azure Cost Management"])
app.include_router(azure_monitor_routes.router, tags=["Azure Monitor"])
app.include_router(azure_notification_routes.router, tags=["Azure Notifications"])
app.include_router(cost_routes.router, prefix="/api/v1/costs", tags=["Cost Management"])
app.include_router(monitoring_routes.router, prefix="/api/v1/monitoring", tags=["Resource Monitoring"])
app.include_router(alert_routes.router, prefix="/api/v1/alerts", tags=["Alerting System"])
app.include_router(enhanced_alert_routes.router, prefix="/api/v1/enhanced-alerts", tags=["Enhanced Alerting"])
app.include_router(ml_routes.router, prefix="/api/v1/ml", tags=["AI/ML Features"])
app.include_router(ai_insights_routes.router, prefix="/api/v1/ai-insights", tags=["AI Insights"])
app.include_router(chaos_routes.router, prefix="/api/v1/chaos", tags=["Chaos Engineering"])
app.include_router(logs_routes.router, prefix="/api/v1/logs", tags=["Log Management"])
app.include_router(optimization_routes.router, tags=["Intelligent Optimization"])

@app.get("/")
def root():
    return {
        "message": "Multi-Cloud Monitor API is running 🚀",
        "version": "1.0",
        "cloud_providers": ["AWS", "Azure"],
        "features": [
            "Multi-Cloud Resource Monitoring",
            "Unified Cost Tracking & Optimization", 
            "AI/ML Anomaly Detection",
            "Cross-Platform Alerting System",
            "Azure & AWS Integration",
            "Real-time Performance Metrics",
            "Intelligent Resource Optimization",
            "Chaos Engineering Testing"
        ],
        "endpoints": {
            "multi_cloud": "/api/multi-cloud",
            "aws": "/api/v1/ec2",
            "azure_vms": "/api/v1/azure",
            "azure_costs": "/api/azure/cost", 
            "azure_monitor": "/api/azure/monitor",
            "documentation": "/docs"
        }
    }

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "cloud-monitor"}

if __name__ == "__main__":
    # Run with full module path so package imports work either way
    uvicorn.run(
        "backend.main:app",
        host="0.0.0.0",
        port=8000,
        reload=False,  # Disable reload to reduce excessive logging
        log_level="warning"  # Reduce log verbosity
    )
