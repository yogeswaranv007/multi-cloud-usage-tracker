from fastapi import APIRouter, HTTPException, Query, Depends, BackgroundTasks
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from ..models.schemas import (
    ChaosTest, ChaosTestResult, BaseResponse, PaginatedResponse,
    ResourceType, AlertSeverity
)
from ..aws.chaos_manager import ChaosManager
from ..utils.logger import get_logger
from ..utils.config import settings
import asyncio

logger = get_logger("chaos_routes")
router = APIRouter()

# Global chaos manager instance
chaos_manager = ChaosManager()

# Global storage for test results as backup
global_test_results = []

# Simple debug endpoint to check results
@router.get("/debug/simple_results")
async def get_simple_results():
    """Simple endpoint to return all stored results"""
    try:
        # Test chaos_manager method
        manager_results = []
        try:
            manager_results = chaos_manager.get_test_results()
        except Exception as e:
            logger.error(f"Error getting results from chaos_manager: {str(e)}")
        
        return {
            "chaos_manager_results": len(manager_results),
            "global_results": len(global_test_results),
            "global_results_data": [
                {
                    "test_id": r.test_id,
                    "execution_time": r.execution_time.isoformat(),
                    "resource_id": getattr(r, 'resource_id', None)
                } for r in global_test_results
            ]
        }
    except Exception as e:
        import traceback
        logger.error(f"Debug endpoint error: {str(e)}")
        logger.error(f"Traceback: {traceback.format_exc()}")
        return {"error": str(e), "traceback": traceback.format_exc()}

# Working results endpoint with different path to avoid routing conflicts
@router.get("/results", response_model=List[ChaosTestResult])
async def get_chaos_test_results(
    test_id: Optional[str] = Query(None, description="Filter by test ID"),
    resource_id: Optional[str] = Query(None, description="Filter by resource ID"),
    status: Optional[str] = Query(None, description="Filter by execution status"),
    hours: int = Query(24, description="Number of hours to look back", ge=1, le=168)
):
    """List chaos test execution results - working endpoint"""
    try:
        logger.info("Getting chaos test results from working endpoint")
        
        # Get all results
        manager_results = chaos_manager.get_test_results()
        all_results = manager_results + global_test_results
        
        # Remove duplicates
        seen = set()
        unique_results = []
        for result in all_results:
            key = (result.test_id, result.execution_time.isoformat())
            if key not in seen:
                seen.add(key)
                unique_results.append(result)
        
        # Apply filters
        if test_id:
            unique_results = [r for r in unique_results if r.test_id == test_id]
        
        if resource_id:
            unique_results = [r for r in unique_results if getattr(r, 'resource_id', None) == resource_id]
        
        if status:
            unique_results = [r for r in unique_results if getattr(r, 'status', None) == status]
        
        # Sort by execution time (newest first)
        unique_results.sort(
            key=lambda x: x.execution_time, 
            reverse=True
        )
        
        return unique_results
        
    except Exception as e:
        import traceback
        logger.error(f"Failed to get chaos test results: {str(e)}")
        logger.error(f"Traceback: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"Failed to get chaos test results: {str(e)}")

# Working tests endpoint 
@router.get("/test-list", response_model=List[ChaosTest])
async def get_chaos_tests_list():
    """List all chaos tests - working endpoint"""
    try:
        logger.info("Getting chaos tests from working endpoint")
        tests = chaos_manager.list_tests()
        return tests
    except Exception as e:
        import traceback
        logger.error(f"Failed to get chaos tests: {str(e)}")
        logger.error(f"Traceback: {traceback.format_exc()}")
        return []

# Working test types endpoint
@router.get("/test-types", response_model=Dict[str, Any])
async def get_chaos_test_types_working():
    """Get chaos test types - working endpoint"""
    try:
        logger.info("Getting chaos test types from working endpoint")
        return {
            "test_types": {
                "cpu_spike": "Simulate high CPU usage",
                "memory_leak": "Simulate memory exhaustion", 
                "disk_fill": "Fill disk space",
                "network_delay": "Add network latency",
                "service_stop": "Stop critical services"
            },
            "failure_types": ["cpu_spike", "memory_leak", "disk_fill", "network_delay", "service_stop"]
        }
    except Exception as e:
        import traceback
        logger.error(f"Failed to get chaos test types: {str(e)}")
        logger.error(f"Traceback: {traceback.format_exc()}")
        return {"test_types": {}, "failure_types": []}

@router.post("/tests", response_model=ChaosTest)
async def create_chaos_test(test: ChaosTest):
    """Create a new chaos test configuration"""
    try:
        logger.info(f"Creating chaos test: {test.name}")
        
        # Validate test configuration
        if test.probability <= 0 or test.probability > 1:
            raise HTTPException(status_code=400, detail="Probability must be between 0 and 1")
        
        if test.resource_type not in ResourceType:
            raise HTTPException(status_code=400, detail="Invalid resource type")
        
        # Create the test
        created_test = chaos_manager.create_chaos_test(
            name=test.name,
            description=test.description,
            resource_type=test.resource_type,
            resource_id=test.resource_id,
            test_type=test.test_type,
            probability=test.probability
        )
        
        logger.info(f"Chaos test created: {created_test.test_id}")
        return created_test
        
    except Exception as e:
        logger.error(f"Failed to create chaos test: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to create chaos test: {str(e)}")

@router.get("/tests", response_model=List[ChaosTest])
async def list_chaos_tests(
    resource_type: Optional[ResourceType] = Query(None, description="Filter by resource type"),
    is_active: Optional[bool] = Query(None, description="Filter by active status"),
    test_type: Optional[str] = Query(None, description="Filter by test type")
):
    """List all chaos tests with optional filtering"""
    try:
        logger.info("Listing chaos tests")
        
        tests = chaos_manager.list_tests()
        
        # Apply filters
        if resource_type:
            tests = [test for test in tests if test.resource_type == resource_type]
        
        if is_active is not None:
            tests = [test for test in tests if test.is_active == is_active]
        
        if test_type:
            tests = [test for test in tests if test.test_type == test_type]
        
        return tests
        
    except Exception as e:
        logger.error(f"Failed to list chaos tests: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to list chaos tests: {str(e)}")

@router.get("/tests/results", response_model=List[ChaosTestResult])
async def list_chaos_test_results(
    test_id: Optional[str] = Query(None, description="Filter by test ID"),
    resource_id: Optional[str] = Query(None, description="Filter by resource ID"),
    status: Optional[str] = Query(None, description="Filter by execution status"),
    hours: int = Query(24, description="Number of hours to look back", ge=1, le=168)
):
    """List chaos test execution results"""
    try:
        logger.info("Listing chaos test results")
        
        end_time = datetime.utcnow()
        start_time = end_time - timedelta(hours=hours)
        logger.info(f"Time window: {start_time} to {end_time}")
        
        logger.info("Getting results from chaos manager...")
        results = chaos_manager.get_test_results()
        logger.info(f"Got {len(results)} results from chaos manager")
        
        logger.info(f"Global test results: {len(global_test_results)}")
        
        # Combine with global results as backup
        all_results = results + global_test_results
        logger.info(f"Total combined results: {len(all_results)}")
        
        # Remove duplicates based on test_id and execution_time
        seen = set()
        unique_results = []
        for result in all_results:
            key = (result.test_id, result.execution_time.isoformat())
            if key not in seen:
                seen.add(key)
                unique_results.append(result)
        
        # Filter by time - handle None start_time and potential future dates
        filtered_results = []
        for result in unique_results:
            time_to_check = result.start_time if result.start_time else result.execution_time
            
            # Allow results that are within the time window OR that appear to be from future
            if time_to_check >= start_time or time_to_check > end_time:
                filtered_results.append(result)
            
        # Apply additional filters
        if test_id:
            filtered_results = [result for result in filtered_results if result.test_id == test_id]
        
        if resource_id:
            filtered_results = [result for result in filtered_results if result.resource_id == resource_id]
        
        if status:
            filtered_results = [result for result in filtered_results if result.status == status]
        
        # Sort by start time (newest first), handle None values  
        filtered_results.sort(
            key=lambda x: x.start_time if x.start_time else x.execution_time, 
            reverse=True
        )
        
        return filtered_results
        
    except Exception as e:
        import traceback
        logger.error(f"Failed to list chaos test results: {str(e)}")
        logger.error(f"Traceback: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"Failed to list chaos test results: {str(e)}")

@router.get("/tests/{test_id}", response_model=ChaosTest)
async def get_chaos_test(test_id: str):
    """Get a specific chaos test by ID"""
    try:
        logger.info(f"Getting chaos test: {test_id}")
        
        test = chaos_manager.get_test(test_id)
        if not test:
            raise HTTPException(status_code=404, detail="Chaos test not found")
        
        return test
        
    except Exception as e:
        logger.error(f"Failed to get chaos test {test_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get chaos test: {str(e)}")

@router.put("/tests/{test_id}", response_model=ChaosTest)
async def update_chaos_test(test_id: str, updated_test: ChaosTest):
    """Update an existing chaos test"""
    try:
        logger.info(f"Updating chaos test: {test_id}")
        
        # Validate test configuration
        if updated_test.probability <= 0 or updated_test.probability > 1:
            raise HTTPException(status_code=400, detail="Probability must be between 0 and 1")
        
        # Update the test
        updated_test.test_id = test_id
        updated_test.updated_at = datetime.utcnow()
        
        result = chaos_manager.update_test(test_id, updated_test)
        if not result:
            raise HTTPException(status_code=404, detail="Chaos test not found")
        
        logger.info(f"Chaos test updated: {test_id}")
        return result
        
    except Exception as e:
        logger.error(f"Failed to update chaos test {test_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to update chaos test: {str(e)}")

@router.delete("/tests/{test_id}", response_model=BaseResponse)
async def delete_chaos_test(test_id: str):
    """Delete a chaos test"""
    try:
        logger.info(f"Deleting chaos test: {test_id}")
        
        success = chaos_manager.delete_test(test_id)
        if not success:
            raise HTTPException(status_code=404, detail="Chaos test not found")
        
        logger.info(f"Chaos test deleted: {test_id}")
        return BaseResponse(
            success=True,
            message=f"Chaos test {test_id} deleted successfully"
        )
        
    except Exception as e:
        logger.error(f"Failed to delete chaos test {test_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to delete chaos test: {str(e)}")

@router.post("/tests/{test_id}/execute", response_model=ChaosTestResult)
async def execute_chaos_test(
    test_id: str,
    background_tasks: BackgroundTasks,
    force_execute: bool = Query(False, description="Force execution regardless of probability")
):
    """Execute a specific chaos test"""
    try:
        logger.info(f"Executing chaos test: {test_id}")
        
        # Get the test configuration
        test = chaos_manager.get_test(test_id)
        if not test:
            raise HTTPException(status_code=404, detail="Chaos test not found")
        
        if not test.is_active:
            raise HTTPException(status_code=400, detail="Cannot execute inactive test")
        
        # Execute the test
        result = chaos_manager.execute_chaos_test(test)
        
        if result:
            logger.info(f"Chaos test {test_id} executed successfully")
            return result
        else:
            raise HTTPException(status_code=500, detail="Failed to execute chaos test")
        
    except Exception as e:
        logger.error(f"Failed to execute chaos test {test_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to execute chaos test: {str(e)}")

@router.post("/tests/execute/batch", response_model=List[ChaosTestResult])
async def execute_batch_chaos_tests(
    background_tasks: BackgroundTasks,
    test_ids: Optional[List[str]] = Query(None, description="Specific test IDs to execute"),
    resource_type: Optional[ResourceType] = Query(None, description="Execute tests for specific resource type"),
    max_tests: int = Query(5, description="Maximum number of tests to execute", ge=1, le=20)
):
    """Execute multiple chaos tests in batch"""
    try:
        logger.info("Executing batch chaos tests")
        
        if test_ids:
            # Execute specific tests
            tests_to_execute = []
            for test_id in test_ids[:max_tests]:
                test = chaos_manager.get_test(test_id)
                if test and test.is_active:
                    tests_to_execute.append(test)
        else:
            # Execute tests based on criteria
            all_tests = chaos_manager.list_tests()
            if resource_type:
                all_tests = [test for test in all_tests if test.resource_type == resource_type]
            
            # Filter active tests and limit by max_tests
            tests_to_execute = [test for test in all_tests if test.is_active][:max_tests]
        
        if not tests_to_execute:
            return []
        
        # Execute tests
        results = []
        for test in tests_to_execute:
            try:
                result = chaos_manager.execute_chaos_test(test)
                if result:
                    results.append(result)
            except Exception as e:
                logger.warning(f"Failed to execute test {test.test_id}: {str(e)}")
                # Create a failed result
                results.append(ChaosTestResult(
                    test_id=test.test_id,
                    execution_id=f"failed_{test.test_id}_{int(datetime.utcnow().timestamp())}",
                    status="failed",
                    start_time=datetime.utcnow(),
                    end_time=datetime.utcnow(),
                    error_message=str(e),
                    resource_impact="unknown",
                    recovery_time=0
                ))
        
        logger.info(f"Executed {len(results)} chaos tests in batch")
        return results
        
    except Exception as e:
        logger.error(f"Failed to execute batch chaos tests: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to execute batch chaos tests: {str(e)}")

@router.post("/tests/execute/scheduled", response_model=BaseResponse)
async def execute_scheduled_chaos_tests(
    background_tasks: BackgroundTasks,
    resource_type: Optional[ResourceType] = Query(None, description="Resource type to test"),
    max_tests: int = Query(10, description="Maximum number of tests to execute", ge=1, le=50)
):
    """Execute scheduled chaos tests based on their probability and schedule"""
    try:
        logger.info("Executing scheduled chaos tests")
        
        # Get all active tests
        all_tests = chaos_manager.list_tests()
        active_tests = [test for test in all_tests if test.is_active]
        
        if resource_type:
            active_tests = [test for test in active_tests if test.resource_type == resource_type]
        
        # Execute tests based on probability
        executed_tests = chaos_manager.run_scheduled_chaos_tests(active_tests[:max_tests])
        
        logger.info(f"Executed {len(executed_tests)} scheduled chaos tests")
        
        return BaseResponse(
            success=True,
            message=f"Executed {len(executed_tests)} scheduled chaos tests"
        )
        
    except Exception as e:
        logger.error(f"Failed to execute scheduled chaos tests: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to execute scheduled chaos tests: {str(e)}")

@router.get("/tests/results/{execution_id}", response_model=ChaosTestResult)
async def get_chaos_test_result(execution_id: str):
    """Get a specific chaos test execution result"""
    try:
        logger.info(f"Getting chaos test result: {execution_id}")
        
        results = chaos_manager.get_test_results()
        for result in results:
            if result.execution_id == execution_id:
                return result
        
        raise HTTPException(status_code=404, detail="Chaos test result not found")
        
    except Exception as e:
        logger.error(f"Failed to get chaos test result {execution_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get chaos test result: {str(e)}")

@router.get("/tests/types", response_model=Dict[str, Any])
async def get_chaos_test_types():
    """Get available chaos test types and their configurations"""
    try:
        logger.info("Getting chaos test types")
        
        test_types = chaos_manager.get_test_types()
        
        return {
            "test_types": test_types,
            "total_types": len(test_types),
            "last_updated": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Failed to get chaos test types: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get chaos test types: {str(e)}")

@router.get("/tests/summary", response_model=Dict[str, Any])
async def get_chaos_tests_summary():
    """Get summary statistics for chaos tests"""
    try:
        logger.info("Getting chaos tests summary")
        
        # Get test statistics
        all_tests = chaos_manager.list_tests()
        active_tests = [test for test in all_tests if test.is_active]
        
        # Get execution statistics
        results = chaos_manager.get_test_results()
        
        total_executions = len(results)
        successful_executions = len([r for r in results if r.status == "completed"])
        failed_executions = len([r for r in results if r.status == "failed"])
        
        # Calculate average recovery time
        completed_results = [r for r in results if r.status == "completed" and r.recovery_time > 0]
        avg_recovery_time = sum(r.recovery_time for r in completed_results) / len(completed_results) if completed_results else 0
        
        # Group by test type
        test_type_counts = {}
        for test in all_tests:
            test_type = test.test_type
            test_type_counts[test_type] = test_type_counts.get(test_type, 0) + 1
        
        # Group by resource type
        resource_type_counts = {}
        for test in all_tests:
            resource_type = test.resource_type.value
            resource_type_counts[resource_type] = resource_type_counts.get(resource_type, 0) + 1
        
        return {
            "total_tests": len(all_tests),
            "active_tests": len(active_tests),
            "total_executions": total_executions,
            "successful_executions": successful_executions,
            "failed_executions": failed_executions,
            "success_rate": (successful_executions / total_executions * 100) if total_executions > 0 else 0,
            "average_recovery_time_seconds": avg_recovery_time,
            "test_type_distribution": test_type_counts,
            "resource_type_distribution": resource_type_counts,
            "last_updated": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Failed to get chaos tests summary: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get chaos tests summary: {str(e)}")

@router.post("/tests/simulate/failure", response_model=ChaosTestResult)
async def simulate_resource_failure(
    resource_id: str,
    failure_type: str = Query(..., description="Type of failure to simulate"),
    duration_minutes: int = Query(5, description="Duration of failure simulation in minutes", ge=1, le=60)
):
    """Simulate a specific type of resource failure"""
    try:
        logger.info(f"Simulating {failure_type} failure for resource {resource_id}")
        
        # Create a temporary test for this simulation
        simulation_test = ChaosTest(
            test_id=f"simulation_{resource_id}_{int(datetime.utcnow().timestamp())}",
            name=f"Manual Failure Simulation - {failure_type}",
            description=f"Manual simulation of {failure_type} failure for resource {resource_id}",
            resource_type=ResourceType.EC2,  # Default to EC2
            resource_id=resource_id,
            test_type=failure_type,
            probability=1.0,  # Always execute
            is_active=True,
            created_at=datetime.utcnow()
        )
        
        # Execute the simulation
        result = chaos_manager.execute_chaos_test(simulation_test)
        
        if result:
            # Store result in global backup as well
            global_test_results.append(result)
            logger.info(f"Failure simulation completed for resource {resource_id}")
            return result
        else:
            raise HTTPException(status_code=500, detail="Failed to simulate failure")
        
    except Exception as e:
        logger.error(f"Failed to simulate failure for resource {resource_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to simulate failure: {str(e)}")

@router.post("/tests/stop/{execution_id}", response_model=BaseResponse)
async def stop_chaos_test_execution(execution_id: str):
    """Stop an ongoing chaos test execution"""
    try:
        logger.info(f"Stopping chaos test execution: {execution_id}")
        
        success = chaos_manager.stop_test_execution(execution_id)
        
        if success:
            logger.info(f"Chaos test execution {execution_id} stopped successfully")
            return BaseResponse(
                success=True,
                message=f"Chaos test execution {execution_id} stopped successfully"
            )
        else:
            raise HTTPException(status_code=404, detail="Chaos test execution not found or already completed")
        
    except Exception as e:
        logger.error(f"Failed to stop chaos test execution {execution_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to stop chaos test execution: {str(e)}")

@router.get("/health", response_model=Dict[str, Any])
async def get_chaos_engineering_health():
    """Get the health status of the chaos engineering system"""
    try:
        logger.info("Checking chaos engineering system health")
        
        # Check if chaos monkey is enabled
        chaos_enabled = settings.chaos_monkey_enabled
        
        # Check if we can access chaos manager
        try:
            test_types = chaos_manager.get_test_types()
            chaos_healthy = len(test_types) > 0
        except Exception:
            chaos_healthy = False
        
        # Check if we can list tests
        try:
            tests = chaos_manager.list_tests()
            tests_healthy = True
        except Exception:
            tests_healthy = False
        
        return {
            "status": "healthy" if chaos_enabled and chaos_healthy and tests_healthy else "unhealthy",
            "chaos_monkey_enabled": chaos_enabled,
            "chaos_manager": "healthy" if chaos_healthy else "unhealthy",
            "test_management": "healthy" if tests_healthy else "unhealthy",
            "probability_threshold": settings.chaos_monkey_probability,
            "timestamp": datetime.utcnow().isoformat(),
            "version": "1.0.0"
        }
        
    except Exception as e:
        logger.error(f"Failed to check chaos engineering health: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to check chaos engineering health: {str(e)}")

@router.post("/tests/reset", response_model=BaseResponse)
async def reset_chaos_test_environment():
    """Reset the chaos testing environment (clear all tests and results)"""
    try:
        logger.info("Resetting chaos test environment")
        
        # This would clear all tests and results
        # In production, you might want to add confirmation or admin checks
        success = chaos_manager.reset_environment()
        
        if success:
            logger.info("Chaos test environment reset successfully")
            return BaseResponse(
                success=True,
                message="Chaos test environment reset successfully"
            )
        else:
            raise HTTPException(status_code=500, detail="Failed to reset chaos test environment")
        
    except Exception as e:
        logger.error(f"Failed to reset chaos test environment: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to reset chaos test environment: {str(e)}")



