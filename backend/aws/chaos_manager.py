# backend/aws/chaos_manager.py
import boto3
import random
import time
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import asyncio
from ..utils.aws_client import get_aws_client, get_aws_resource
from ..utils.logger import get_logger, log_aws_operation
from ..models.schemas import ChaosTest, ChaosTestResult, ResourceType
from ..utils.config import settings

logger = get_logger("chaos_manager")

class ChaosManager:
    """Manages Chaos Monkey testing for cloud resources"""
    
    def __init__(self):
        self.ec2_client = get_aws_client('ec2')
        self.ec2_resource = get_aws_resource('ec2')
        self.cloudwatch_client = get_aws_client('cloudwatch')
        self.ssm_client = get_aws_client('ssm')
        
        # Test history and storage
        self.test_history: List[ChaosTestResult] = []
        self.tests_storage: List[ChaosTest] = []  # In-memory storage for tests
        
        # Test types and their configurations
        self.test_types = {
            'instance_termination': {
                'description': 'Terminate EC2 instance',
                'risk_level': 'high',
                'recovery_time': 300,  # 5 minutes
                'requires_confirmation': True
            },
            'instance_stop': {
                'description': 'Stop EC2 instance',
                'risk_level': 'medium',
                'recovery_time': 60,   # 1 minute
                'requires_confirmation': False
            },
            'network_latency': {
                'description': 'Simulate network latency',
                'risk_level': 'low',
                'recovery_time': 30,   # 30 seconds
                'requires_confirmation': False
            },
            'cpu_spike': {
                'description': 'Simulate CPU spike',
                'risk_level': 'low',
                'recovery_time': 60,   # 1 minute
                'requires_confirmation': False
            },
            'memory_pressure': {
                'description': 'Simulate memory pressure',
                'risk_level': 'medium',
                'recovery_time': 120,  # 2 minutes
                'requires_confirmation': False
            }
        }
    
    def create_chaos_test(self, name: str, description: str, resource_type: ResourceType,
                         resource_id: str, test_type: str, probability: float = 0.1) -> ChaosTest:
        """Create a new chaos test configuration"""
        try:
            if test_type not in self.test_types:
                raise ValueError(f"Invalid test type: {test_type}")
            
            test = ChaosTest(
                test_id=f"chaos_test_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}",
                name=name,
                description=description,
                resource_type=resource_type,
                resource_id=resource_id,
                test_type=test_type,
                probability=probability,
                enabled=True,
                is_active=True,
                created_at=datetime.utcnow()
            )
            
            # Store the test
            self.tests_storage.append(test)
            
            logger.info(f"Created chaos test: {test.test_id} for {resource_id}")
            return test
            
        except Exception as e:
            logger.error(f"Failed to create chaos test: {str(e)}")
            raise
    
    def execute_chaos_test(self, test: ChaosTest) -> ChaosTestResult:
        """Execute a chaos test"""
        try:
            if not test.enabled:
                raise ValueError("Test is disabled")
            
            # Check probability
            if random.random() > test.probability:
                logger.info(f"Chaos test {test.test_id} skipped due to probability")
                return ChaosTestResult(
                    test_id=test.test_id,
                    execution_time=datetime.utcnow(),
                    success=False,
                    details={"reason": "Skipped due to probability"},
                    recovery_time=None,
                    impact_assessment="No impact - test skipped"
                )
            
            logger.warning(f"Executing chaos test: {test.test_id} on {test.resource_id}")
            
            start_time = time.time()
            test_details = {}
            
            # Execute based on test type
            if test.test_type == 'instance_termination':
                result = self._execute_instance_termination(test.resource_id)
                test_details.update(result)
                
            elif test.test_type == 'instance_stop':
                result = self._execute_instance_stop(test.resource_id)
                test_details.update(result)
                
            elif test.test_type == 'network_latency':
                result = self._execute_network_latency(test.resource_id)
                test_details.update(result)
                
            elif test.test_type == 'cpu_spike':
                result = self._execute_cpu_spike(test.resource_id)
                test_details.update(result)
                
            elif test.test_type == 'memory_pressure':
                result = self._execute_memory_pressure(test.resource_id)
                test_details.update(result)
            
            execution_time = time.time() - start_time
            
            # Update test execution count
            test.execution_count += 1
            test.last_executed = datetime.utcnow()
            
            # Create test result
            execution_timestamp = datetime.utcnow()
            test_result = ChaosTestResult(
                test_id=test.test_id,
                execution_time=execution_timestamp,
                success=test_details.get('success', False),
                details=test_details,
                recovery_time=test_details.get('recovery_time'),
                impact_assessment=test_details.get('impact_assessment', 'Unknown impact'),
                start_time=execution_timestamp,
                end_time=execution_timestamp,
                resource_id=test.resource_id,
                status="completed"
            )
            
            # Add to history
            self.test_history.append(test_result)
            
            logger.info(f"Chaos test {test.test_id} completed: {test_result.success}")
            return test_result
            
        except Exception as e:
            logger.error(f"Failed to execute chaos test {test.test_id}: {str(e)}")
            execution_timestamp = datetime.utcnow()
            return ChaosTestResult(
                test_id=test.test_id,
                execution_time=execution_timestamp,
                success=False,
                details={"error": str(e)},
                recovery_time=None,
                impact_assessment="Test execution failed",
                start_time=execution_timestamp,
                end_time=execution_timestamp,
                resource_id=test.resource_id,
                status="failed",
                error_message=str(e)
            )
    
    def _execute_instance_termination(self, instance_id: str) -> Dict[str, Any]:
        """Execute instance termination test"""
        try:
            # Check if instance exists and is running
            response = self.ec2_client.describe_instances(InstanceIds=[instance_id])
            if not response['Reservations']:
                return {
                    'success': False,
                    'reason': 'Instance not found',
                    'impact_assessment': 'No impact - instance not found'
                }
            
            instance = response['Reservations'][0]['Instances'][0]
            if instance['State']['Name'] != 'running':
                return {
                    'success': False,
                    'reason': f"Instance not running (state: {instance['State']['Name']})",
                    'impact_assessment': 'No impact - instance not running'
                }
            
            # Terminate instance
            self.ec2_client.terminate_instances(InstanceIds=[instance_id])
            
            logger.warning(f"Chaos test: Terminated instance {instance_id}")
            
            return {
                'success': True,
                'action': 'instance_terminated',
                'previous_state': instance['State']['Name'],
                'impact_assessment': 'High impact - instance terminated, requires manual recovery',
                'recovery_time': 300  # 5 minutes for manual recovery
            }
            
        except Exception as e:
            logger.error(f"Failed to execute instance termination test: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'impact_assessment': 'Test failed'
            }
    
    def _execute_instance_stop(self, instance_id: str) -> Dict[str, Any]:
        """Execute instance stop test"""
        try:
            # Check if instance exists and is running
            response = self.ec2_client.describe_instances(InstanceIds=[instance_id])
            if not response['Reservations']:
                return {
                    'success': False,
                    'reason': 'Instance not found',
                    'impact_assessment': 'No impact - instance not found'
                }
            
            instance = response['Reservations'][0]['Instances'][0]
            if instance['State']['Name'] != 'running':
                return {
                    'success': False,
                    'reason': f"Instance not running (state: {instance['State']['Name']})",
                    'impact_assessment': 'No impact - instance not running'
                }
            
            # Stop instance
            self.ec2_client.stop_instances(InstanceIds=[instance_id])
            
            logger.warning(f"Chaos test: Stopped instance {instance_id}")
            
            return {
                'success': True,
                'action': 'instance_stopped',
                'previous_state': instance['State']['Name'],
                'impact_assessment': 'Medium impact - instance stopped, can be restarted',
                'recovery_time': 60  # 1 minute to restart
            }
            
        except Exception as e:
            logger.error(f"Failed to execute instance stop test: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'impact_assessment': 'Test failed'
            }
    
    def _execute_network_latency(self, instance_id: str) -> Dict[str, Any]:
        """Execute network latency simulation test"""
        try:
            # This is a simulation - we'll just log it
            # In a real implementation, you might use SSM to inject network delays
            
            logger.warning(f"Chaos test: Simulated network latency for instance {instance_id}")
            
            return {
                'success': True,
                'action': 'network_latency_simulated',
                'simulated_delay': '100ms',
                'impact_assessment': 'Low impact - simulated network delay',
                'recovery_time': 30  # 30 seconds
            }
            
        except Exception as e:
            logger.error(f"Failed to execute network latency test: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'impact_assessment': 'Test failed'
            }
    
    def _execute_cpu_spike(self, instance_id: str) -> Dict[str, Any]:
        """Execute CPU spike simulation test"""
        try:
            # This is a simulation - in real implementation, you might use SSM to run stress tests
            
            logger.warning(f"Chaos test: Simulated CPU spike for instance {instance_id}")
            
            return {
                'success': True,
                'action': 'cpu_spike_simulated',
                'simulated_load': '100%',
                'impact_assessment': 'Low impact - simulated CPU load',
                'recovery_time': 60  # 1 minute
            }
            
        except Exception as e:
            logger.error(f"Failed to execute CPU spike test: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'impact_assessment': 'Test failed'
            }
    
    def _execute_memory_pressure(self, instance_id: str) -> Dict[str, Any]:
        """Execute memory pressure simulation test"""
        try:
            # This is a simulation - in real implementation, you might use SSM to run memory stress tests
            
            logger.warning(f"Chaos test: Simulated memory pressure for instance {instance_id}")
            
            return {
                'success': True,
                'action': 'memory_pressure_simulated',
                'simulated_pressure': '90%',
                'impact_assessment': 'Medium impact - simulated memory pressure',
                'recovery_time': 120  # 2 minutes
            }
            
        except Exception as e:
            logger.error(f"Failed to execute memory pressure test: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'impact_assessment': 'Test failed'
            }
    
    def run_scheduled_chaos_tests(self, tests: List[ChaosTest]) -> List[ChaosTestResult]:
        """Run multiple chaos tests based on their schedules"""
        results = []
        
        for test in tests:
            if test.enabled:
                try:
                    result = self.execute_chaos_test(test)
                    results.append(result)
                    
                    # Add delay between tests to avoid overwhelming the system
                    time.sleep(5)
                    
                except Exception as e:
                    logger.error(f"Failed to run scheduled test {test.test_id}: {str(e)}")
        
        return results
    
    def list_tests(self) -> List[ChaosTest]:
        """List all chaos tests"""
        try:
            logger.info(f"Listing {len(self.tests_storage)} chaos tests")
            return self.tests_storage.copy()  # Return a copy to avoid external modification
            
        except Exception as e:
            logger.error(f"Failed to list chaos tests: {str(e)}")
            return []
    
    def get_test(self, test_id: str) -> Optional[ChaosTest]:
        """Get a specific chaos test by ID"""
        try:
            for test in self.tests_storage:
                if test.test_id == test_id:
                    return test
            return None
        except Exception as e:
            logger.error(f"Failed to get chaos test {test_id}: {str(e)}")
            return None
    
    def update_test(self, test_id: str, updated_test: ChaosTest) -> Optional[ChaosTest]:
        """Update an existing chaos test"""
        try:
            for i, test in enumerate(self.tests_storage):
                if test.test_id == test_id:
                    updated_test.test_id = test_id  # Preserve original ID
                    updated_test.updated_at = datetime.utcnow()
                    self.tests_storage[i] = updated_test
                    logger.info(f"Updated chaos test: {test_id}")
                    return updated_test
            return None
        except Exception as e:
            logger.error(f"Failed to update chaos test {test_id}: {str(e)}")
            return None
    
    def delete_test(self, test_id: str) -> bool:
        """Delete a chaos test"""
        try:
            for i, test in enumerate(self.tests_storage):
                if test.test_id == test_id:
                    del self.tests_storage[i]
                    logger.info(f"Deleted chaos test: {test_id}")
                    return True
            return False
        except Exception as e:
            logger.error(f"Failed to delete chaos test {test_id}: {str(e)}")
            return False
    
    def get_test_results(self) -> List[ChaosTestResult]:
        """Get all test execution results"""
        return self.test_history.copy()
    
    def stop_test_execution(self, execution_id: str) -> bool:
        """Stop an ongoing test execution (placeholder)"""
        # In a real implementation, this would stop running tests
        logger.info(f"Stopping test execution: {execution_id}")
        return True
    
    def reset_environment(self) -> bool:
        """Reset the chaos testing environment"""
        try:
            self.tests_storage.clear()
            self.test_history.clear()
            logger.info("Chaos test environment reset")
            return True
        except Exception as e:
            logger.error(f"Failed to reset chaos environment: {str(e)}")
            return False
    
    def get_test_summary(self) -> Dict[str, Any]:
        """Get summary of all chaos tests"""
        try:
            total_tests = len(self.test_history)
            successful_tests = len([r for r in self.test_history if r.success])
            failed_tests = total_tests - successful_tests
            
            # Group by test type
            test_type_counts = {}
            for result in self.test_history:
                test_type = result.details.get('action', 'unknown')
                test_type_counts[test_type] = test_type_counts.get(test_type, 0) + 1
            
            # Calculate average recovery time
            recovery_times = [r.recovery_time for r in self.test_history if r.recovery_time]
            avg_recovery_time = sum(recovery_times) / len(recovery_times) if recovery_times else 0
            
            summary = {
                'total_tests': total_tests,
                'successful_tests': successful_tests,
                'failed_tests': failed_tests,
                'success_rate': (successful_tests / total_tests * 100) if total_tests > 0 else 0,
                'test_type_distribution': test_type_counts,
                'average_recovery_time': round(avg_recovery_time, 2),
                'last_test_time': self.test_history[-1].execution_time.isoformat() if self.test_history else None,
                'test_history_count': len(self.test_history)
            }
            
            return summary
            
        except Exception as e:
            logger.error(f"Failed to generate test summary: {str(e)}")
            return {
                'total_tests': 0,
                'successful_tests': 0,
                'failed_tests': 0,
                'success_rate': 0,
                'error': str(e)
            }
    
    def cleanup_chaos_tests(self, instance_id: str) -> bool:
        """Clean up any chaos test artifacts for a specific instance"""
        try:
            # This would clean up any temporary resources created during chaos testing
            # For now, just log the cleanup attempt
            
            logger.info(f"Cleaning up chaos test artifacts for instance {instance_id}")
            
            # In a real implementation, you might:
            # - Remove temporary security groups
            # - Clean up temporary IAM roles
            # - Remove temporary tags
            # - Restore original configurations
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to cleanup chaos tests for {instance_id}: {str(e)}")
            return False
    
    def get_recommended_tests(self, resource_type: ResourceType) -> List[Dict[str, Any]]:
        """Get recommended chaos tests for a resource type"""
        recommendations = []
        
        if resource_type == ResourceType.EC2:
            recommendations = [
                {
                    'test_type': 'instance_stop',
                    'description': 'Test instance restart capability',
                    'risk_level': 'medium',
                    'frequency': 'weekly'
                },
                {
                    'test_type': 'network_latency',
                    'description': 'Test network resilience',
                    'risk_level': 'low',
                    'frequency': 'daily'
                },
                {
                    'test_type': 'cpu_spike',
                    'description': 'Test performance under load',
                    'risk_level': 'low',
                    'frequency': 'daily'
                }
            ]
        
        return recommendations
    
    def get_test_types(self) -> Dict[str, Any]:
        """Get available test types and their configurations"""
        return self.test_types

# Global chaos manager instance
chaos_manager = ChaosManager()


