# backend/api/azure_routes.py
"""
Azure API routes with demo fallback (same pattern as your AWS routes)
"""
from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any
import logging

from ..azure.vm_manager import azure_vm_manager
from ..utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter()

@router.get("/vms")
async def list_azure_vms(resource_group: str = None) -> Dict[str, Any]:
    """List Azure Virtual Machines (or demo VMs if not configured)"""
    try:
        vms = azure_vm_manager.list_vms(resource_group)
        
        vm_list = []
        for vm in vms:
            vm_dict = {
                "vm_id": vm.vm_id,
                "name": vm.name,
                "state": vm.state,
                "vm_size": vm.vm_size,
                "location": vm.location,
                "resource_group": vm.resource_group,
                "os_type": vm.os_type,
                "private_ip": vm.private_ip,
                "public_ip": vm.public_ip,
                "tags": vm.tags or {},
                "created_time": vm.created_time.isoformat() if vm.created_time else None
            }
            vm_list.append(vm_dict)
        
        return {
            "success": True,
            "data": vm_list,
            "count": len(vm_list),
            "message": f"Retrieved {len(vm_list)} Azure VMs" + (" (demo data)" if not azure_vm_manager.compute_client else "")
        }
        
    except Exception as e:
        logger.error(f"Error fetching Azure VMs: {str(e)}")
        # Return empty list instead of 500 error when Azure credentials are missing
        return {
            "success": False,
            "data": [],
            "count": 0,
            "error": str(e),
            "message": "Azure credentials not available, no VMs to display"
        }

@router.get("/vms/{vm_id}/metrics")
async def get_azure_vm_metrics(
    vm_id: str, 
    metric_name: str = "Percentage CPU",
    hours: int = 1
) -> Dict[str, Any]:
    """Get Azure VM metrics (or demo metrics if not configured)"""
    try:
        metrics = azure_vm_manager.get_vm_metrics(vm_id, metric_name, hours)
        
        return {
            "success": True,
            "data": metrics,
            "vm_id": vm_id,
            "metric_name": metric_name,
            "hours": hours,
            "message": f"Retrieved {len(metrics)} metric points" + (" (demo data)" if not azure_vm_manager.monitor_client else "")
        }
        
    except Exception as e:
        logger.error(f"Error fetching Azure VM metrics: {str(e)}")
        return {
            "success": False,
            "data": [],
            "error": str(e),
            "message": "Failed to retrieve Azure VM metrics"
        }

@router.get("/health")
async def azure_health_check() -> Dict[str, Any]:
    """Check Azure service health"""
    return {
        "service": "azure-integration",
        "status": "healthy",
        "azure_configured": bool(azure_vm_manager.compute_client),
        "demo_mode": not bool(azure_vm_manager.compute_client),
        "message": "Azure integration ready" + (" (using demo data)" if not azure_vm_manager.compute_client else " (real Azure API)")
    }