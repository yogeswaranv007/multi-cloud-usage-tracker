# backend/utils/logger.py
import logging
import sys
from pathlib import Path
from .config import settings

def setup_logging():
    """Setup logging configuration for the application"""
    
    # Create logs directory if it doesn't exist
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    
    # Configure logging format
    log_format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    date_format = "%Y-%m-%d %H:%M:%S"
    
    # Handlers
    console_handler = logging.StreamHandler(sys.stdout)
    all_file_handler = logging.FileHandler(log_dir / "cloud_monitor.log")
    error_file_handler = logging.FileHandler(log_dir / "errors.log")
    error_file_handler.setLevel(logging.ERROR)

    # Set root logger level and configure handlers
    logging.basicConfig(
        level=getattr(logging, settings.log_level.upper()),
        format=log_format,
        datefmt=date_format,
        handlers=[
            console_handler,
            all_file_handler,
            error_file_handler,
        ],
    )
    
    # Set specific logger levels
    logging.getLogger("boto3").setLevel(logging.WARNING)
    logging.getLogger("botocore").setLevel(logging.WARNING)
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    
    # Create logger for this application
    logger = logging.getLogger("cloud_monitor")
    logger.info("Logging system initialized successfully")
    
    return logger

def get_logger(name: str) -> logging.Logger:
    """Get a logger instance with the specified name"""
    return logging.getLogger(f"cloud_monitor.{name}")

# Logging decorators for performance monitoring
def log_execution_time(func):
    """Decorator to log function execution time"""
    import time
    import functools
    
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.time()
        logger = get_logger(func.__module__)
        logger.info(f"Starting execution of {func.__name__}")
        
        try:
            result = func(*args, **kwargs)
            execution_time = time.time() - start_time
            logger.info(f"Completed {func.__name__} in {execution_time:.2f} seconds")
            return result
        except Exception as e:
            execution_time = time.time() - start_time
            logger.error(f"Error in {func.__name__} after {execution_time:.2f} seconds: {str(e)}")
            raise
    
    return wrapper

def log_aws_operation(service: str, operation: str):
    """Decorator to log AWS operations"""
    def decorator(func):
        import functools
        
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            logger = get_logger("aws")
            logger.info(f"AWS {service} operation: {operation}")
            
            try:
                result = func(*args, **kwargs)
                logger.info(f"AWS {service} operation {operation} completed successfully")
                return result
            except Exception as e:
                logger.error(f"AWS {service} operation {operation} failed: {str(e)}")
                raise
        
        return wrapper
    return decorator

