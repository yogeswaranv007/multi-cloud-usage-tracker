from fastapi import APIRouter, HTTPException, Query
from typing import List, Dict, Any, Optional
from datetime import datetime
import os
from pathlib import Path
from ..utils.logger import get_logger
from ..models.schemas import BaseResponse

logger = get_logger("logs_routes")
router = APIRouter()

@router.get("/recent", response_model=Dict[str, Any])
async def get_recent_logs(
    lines: int = Query(200, description="Number of lines to retrieve", ge=1, le=1000),
    include_errors: bool = Query(True, description="Include error logs")
):
    """Get recent log entries from application logs"""
    try:
        logger.info(f"Fetching recent logs: {lines} lines, include_errors: {include_errors}")
        
        log_data = {
            "application_logs": [],
            "error_logs": [],
            "total_lines": 0,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        # Read application logs
        app_log_path = Path("logs/cloud_monitor.log")
        if app_log_path.exists():
            try:
                with open(app_log_path, 'r', encoding='utf-8', errors='replace') as f:
                    all_lines = f.readlines()
                    # Get last N lines
                    recent_lines = all_lines[-lines:] if len(all_lines) > lines else all_lines
                    log_data["application_logs"] = [line.strip() for line in recent_lines if line.strip()]
                    log_data["total_lines"] += len(log_data["application_logs"])
            except Exception as e:
                logger.warning(f"Failed to read application logs: {str(e)}")
                log_data["application_logs"] = [f"Error reading logs: {str(e)}"]
        
        # Read error logs if requested
        if include_errors:
            error_log_path = Path("logs/errors.log")
            if error_log_path.exists():
                try:
                    with open(error_log_path, 'r', encoding='utf-8', errors='replace') as f:
                        all_lines = f.readlines()
                        # Get last N lines
                        recent_lines = all_lines[-lines:] if len(all_lines) > lines else all_lines
                        log_data["error_logs"] = [line.strip() for line in recent_lines if line.strip()]
                        log_data["total_lines"] += len(log_data["error_logs"])
                except Exception as e:
                    logger.warning(f"Failed to read error logs: {str(e)}")
                    log_data["error_logs"] = [f"Error reading error logs: {str(e)}"]
        
        return log_data
        
    except Exception as e:
        logger.error(f"Failed to get recent logs: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get recent logs: {str(e)}")

@router.get("/search", response_model=Dict[str, Any])
async def search_logs(
    q: str = Query(..., description="Search query"),
    max_hits: int = Query(200, description="Maximum number of results", ge=1, le=1000),
    errors_only: bool = Query(False, description="Search only error logs")
):
    """Search through log entries"""
    try:
        logger.info(f"Searching logs for: '{q}', max_hits: {max_hits}, errors_only: {errors_only}")
        
        search_results = {
            "query": q,
            "results": [],
            "total_matches": 0,
            "searched_files": [],
            "timestamp": datetime.utcnow().isoformat()
        }
        
        # Determine which files to search
        files_to_search = []
        if not errors_only:
            app_log_path = Path("logs/cloud_monitor.log")
            if app_log_path.exists():
                files_to_search.append(("application", app_log_path))
        
        error_log_path = Path("logs/errors.log")
        if error_log_path.exists():
            files_to_search.append(("error", error_log_path))
        
        search_results["searched_files"] = [f[0] for f in files_to_search]
        
        # Search through files
        for log_type, log_path in files_to_search:
            try:
                with open(log_path, 'r', encoding='utf-8', errors='replace') as f:
                    lines = f.readlines()
                    
                    for line_num, line in enumerate(lines, 1):
                        if q.lower() in line.lower():
                            search_results["results"].append({
                                "file": log_type,
                                "line_number": line_num,
                                "content": line.strip(),
                                "timestamp": _extract_timestamp(line)
                            })
                            
                            if len(search_results["results"]) >= max_hits:
                                break
                    
                    if len(search_results["results"]) >= max_hits:
                        break
                        
            except Exception as e:
                logger.warning(f"Failed to search {log_type} logs: {str(e)}")
                search_results["results"].append({
                    "file": log_type,
                    "line_number": 0,
                    "content": f"Error searching {log_type} logs: {str(e)}",
                    "timestamp": None
                })
        
        search_results["total_matches"] = len(search_results["results"])
        
        return search_results
        
    except Exception as e:
        logger.error(f"Failed to search logs: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to search logs: {str(e)}")

@router.get("/health", response_model=Dict[str, Any])
async def get_logs_health():
    """Get the health status of the logging system"""
    try:
        logger.info("Checking logs system health")
        
        # Check if log files exist and are readable
        app_log_path = Path("logs/cloud_monitor.log")
        error_log_path = Path("logs/errors.log")
        
        app_log_healthy = app_log_path.exists() and app_log_path.is_file()
        error_log_healthy = error_log_path.exists() and error_log_path.is_file()
        
        # Check log directory
        log_dir = Path("logs")
        log_dir_healthy = log_dir.exists() and log_dir.is_dir()
        
        # Get log file sizes
        app_log_size = app_log_path.stat().st_size if app_log_healthy else 0
        error_log_size = error_log_path.stat().st_size if error_log_healthy else 0
        
        return {
            "status": "healthy" if log_dir_healthy and (app_log_healthy or error_log_healthy) else "unhealthy",
            "log_directory": "healthy" if log_dir_healthy else "unhealthy",
            "application_log": {
                "healthy": app_log_healthy,
                "size_bytes": app_log_size,
                "path": str(app_log_path)
            },
            "error_log": {
                "healthy": error_log_healthy,
                "size_bytes": error_log_size,
                "path": str(error_log_path)
            },
            "timestamp": datetime.utcnow().isoformat(),
            "version": "1.0.0"
        }
        
    except Exception as e:
        logger.error(f"Failed to check logs health: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to check logs health: {str(e)}")

def _extract_timestamp(log_line: str) -> Optional[str]:
    """Extract timestamp from log line"""
    try:
        # Try to extract timestamp from log format: "2025-09-10 09:01:04 - ..."
        if " - " in log_line:
            timestamp_part = log_line.split(" - ")[0]
            # Validate it looks like a timestamp
            if len(timestamp_part) >= 19 and timestamp_part[4] == "-" and timestamp_part[7] == "-":
                return timestamp_part
    except Exception:
        pass
    return None
