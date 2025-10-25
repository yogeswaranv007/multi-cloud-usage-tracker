#!/usr/bin/env python3
"""
Multi-Cloud Integration Test Suite
Comprehensive testing for AWS and Azure integration in cloud monitoring system
"""
import os
import sys
import asyncio
import requests
from typing import Dict, List, Any
from datetime import datetime, timedelta

# Add backend directory to Python path
backend_path = os.path.join(os.path.dirname(__file__), 'backend')
if backend_path not in sys.path:
    sys.path.insert(0, backend_path)

# Import backend modules
try:
    from utils.cloud_provider_factory import MultiCloudFactory, CloudProviderType
    from utils.config import Config
    from utils.logger import get_logger
except ImportError as e:
    print(f"Error importing backend modules: {e}")
    print("Make sure you're running this from the cloud_monitor root directory")
    sys.exit(1)

logger = get_logger(__name__)

class MultiCloudTester:
    """Comprehensive testing for multi-cloud integration"""
    
    def __init__(self):
        self.base_url = "http://localhost:8000"
        self.factory = MultiCloudFactory()
        self.test_results = {
            'backend_tests': {},
            'api_tests': {},
            'frontend_tests': {}
        }
    
    async def run_all_tests(self):
        """Run complete test suite"""
        print("🚀 Starting Multi-Cloud Integration Test Suite")
        print("=" * 60)
        
        # Test backend components
        await self.test_backend_components()
        
        # Test API endpoints
        await self.test_api_endpoints()
        
        # Test frontend integration
        await self.test_frontend_integration()
        
        # Generate report
        self.generate_test_report()
    
    async def test_backend_components(self):
        """Test backend multi-cloud components"""
        print("\n📦 Testing Backend Components")
        print("-" * 40)
        
        # Test factory initialization
        await self.test_factory_initialization()
        
        # Test AWS provider
        await self.test_aws_provider()
        
        # Test Azure provider
        await self.test_azure_provider()
        
        # Test multi-cloud operations
        await self.test_multi_cloud_operations()
    
    async def test_factory_initialization(self):
        """Test cloud provider factory"""
        test_name = "factory_initialization"
        try:
            # Test AWS provider creation
            aws_provider = self.factory.get_provider(CloudProviderType.AWS)
            assert aws_provider is not None, "AWS provider should not be None"
            
            # Test Azure provider creation
            azure_provider = self.factory.get_provider(CloudProviderType.AZURE)
            assert azure_provider is not None, "Azure provider should not be None"
            
            # Test multi-cloud provider
            multi_provider = self.factory.get_provider(CloudProviderType.MULTI_CLOUD)
            assert multi_provider is not None, "Multi-cloud provider should not be None"
            
            self.test_results['backend_tests'][test_name] = {
                'status': 'PASSED',
                'message': 'All cloud providers initialized successfully'
            }
            print(f"✅ {test_name}: PASSED")
            
        except Exception as e:
            self.test_results['backend_tests'][test_name] = {
                'status': 'FAILED',
                'message': f'Factory initialization failed: {str(e)}'
            }
            print(f"❌ {test_name}: FAILED - {str(e)}")
    
    async def test_aws_provider(self):
        """Test AWS provider functionality"""
        test_name = "aws_provider"
        try:
            aws_provider = self.factory.get_provider(CloudProviderType.AWS)
            
            # Test resource listing
            resources = await aws_provider.list_compute_resources()
            assert isinstance(resources, list), "Resources should be a list"
            
            # Test cost analysis
            costs = await aws_provider.get_cost_analysis()
            assert isinstance(costs, dict), "Costs should be a dictionary"
            assert 'total_cost' in costs, "Costs should include total_cost"
            
            # Test health monitoring
            health = await aws_provider.get_health_status()
            assert isinstance(health, dict), "Health should be a dictionary"
            assert 'status' in health, "Health should include status"
            
            self.test_results['backend_tests'][test_name] = {
                'status': 'PASSED',
                'message': f'AWS provider working - {len(resources)} resources found'
            }
            print(f"✅ {test_name}: PASSED - {len(resources)} resources found")
            
        except Exception as e:
            self.test_results['backend_tests'][test_name] = {
                'status': 'FAILED',
                'message': f'AWS provider test failed: {str(e)}'
            }
            print(f"❌ {test_name}: FAILED - {str(e)}")
    
    async def test_azure_provider(self):
        """Test Azure provider functionality"""
        test_name = "azure_provider"
        try:
            azure_provider = self.factory.get_provider(CloudProviderType.AZURE)
            
            # Test resource listing
            resources = await azure_provider.list_compute_resources()
            assert isinstance(resources, list), "Resources should be a list"
            
            # Test cost analysis
            costs = await azure_provider.get_cost_analysis()
            assert isinstance(costs, dict), "Costs should be a dictionary"
            assert 'total_cost' in costs, "Costs should include total_cost"
            
            # Test health monitoring
            health = await azure_provider.get_health_status()
            assert isinstance(health, dict), "Health should be a dictionary"
            assert 'status' in health, "Health should include status"
            
            self.test_results['backend_tests'][test_name] = {
                'status': 'PASSED',
                'message': f'Azure provider working - {len(resources)} resources found'
            }
            print(f"✅ {test_name}: PASSED - {len(resources)} resources found")
            
        except Exception as e:
            self.test_results['backend_tests'][test_name] = {
                'status': 'FAILED',
                'message': f'Azure provider test failed: {str(e)}'
            }
            print(f"❌ {test_name}: FAILED - {str(e)}")
    
    async def test_multi_cloud_operations(self):
        """Test multi-cloud operations"""
        test_name = "multi_cloud_operations"
        try:
            multi_provider = self.factory.get_provider(CloudProviderType.MULTI_CLOUD)
            
            # Test combined resource listing
            resources = await multi_provider.list_compute_resources()
            assert isinstance(resources, list), "Resources should be a list"
            
            # Test combined cost analysis
            costs = await multi_provider.get_cost_analysis()
            assert isinstance(costs, dict), "Costs should be a dictionary"
            assert 'providers' in costs, "Multi-cloud costs should include providers breakdown"
            
            # Test combined health status
            health = await multi_provider.get_health_status()
            assert isinstance(health, dict), "Health should be a dictionary"
            assert 'providers' in health, "Multi-cloud health should include providers status"
            
            self.test_results['backend_tests'][test_name] = {
                'status': 'PASSED',
                'message': f'Multi-cloud operations working - {len(resources)} total resources'
            }
            print(f"✅ {test_name}: PASSED - {len(resources)} total resources")
            
        except Exception as e:
            self.test_results['backend_tests'][test_name] = {
                'status': 'FAILED',
                'message': f'Multi-cloud operations failed: {str(e)}'
            }
            print(f"❌ {test_name}: FAILED - {str(e)}")
    
    async def test_api_endpoints(self):
        """Test API endpoints"""
        print("\n🌐 Testing API Endpoints")
        print("-" * 40)
        
        endpoints_to_test = [
            # Multi-cloud endpoints
            ('/api/multi-cloud/providers', 'GET', 'multi_cloud_providers'),
            ('/api/multi-cloud/dashboard', 'GET', 'multi_cloud_dashboard'),
            ('/api/multi-cloud/costs', 'GET', 'multi_cloud_costs'),
            ('/api/multi-cloud/health', 'GET', 'multi_cloud_health'),
            
            # AWS endpoints
            ('/api/aws/ec2/instances', 'GET', 'aws_ec2_instances'),
            ('/api/aws/costs/summary', 'GET', 'aws_cost_summary'),
            
            # Azure endpoints
            ('/api/azure/vms', 'GET', 'azure_vms'),
            ('/api/azure/costs/summary', 'GET', 'azure_cost_summary'),
            ('/api/azure/monitor/metrics', 'GET', 'azure_monitor_metrics'),
            
            # Health checks
            ('/health', 'GET', 'general_health'),
        ]
        
        for endpoint, method, test_name in endpoints_to_test:
            await self.test_api_endpoint(endpoint, method, test_name)
    
    async def test_api_endpoint(self, endpoint: str, method: str, test_name: str):
        """Test individual API endpoint"""
        try:
            url = f"{self.base_url}{endpoint}"
            
            if method == 'GET':
                response = requests.get(url, timeout=10)
            else:
                raise ValueError(f"Unsupported method: {method}")
            
            if response.status_code == 200:
                data = response.json()
                self.test_results['api_tests'][test_name] = {
                    'status': 'PASSED',
                    'status_code': response.status_code,
                    'response_size': len(str(data)),
                    'message': f'Endpoint responding correctly'
                }
                print(f"✅ {test_name}: PASSED (Status: {response.status_code})")
            else:
                self.test_results['api_tests'][test_name] = {
                    'status': 'FAILED',
                    'status_code': response.status_code,
                    'message': f'Unexpected status code: {response.status_code}'
                }
                print(f"❌ {test_name}: FAILED (Status: {response.status_code})")
                
        except requests.exceptions.ConnectionError:
            self.test_results['api_tests'][test_name] = {
                'status': 'FAILED',
                'message': 'Connection refused - API server may not be running'
            }
            print(f"❌ {test_name}: FAILED - Connection refused")
        except Exception as e:
            self.test_results['api_tests'][test_name] = {
                'status': 'FAILED',
                'message': f'Error: {str(e)}'
            }
            print(f"❌ {test_name}: FAILED - {str(e)}")
    
    async def test_frontend_integration(self):
        """Test frontend integration"""
        print("\n🎨 Testing Frontend Integration")
        print("-" * 40)
        
        # Check if frontend files exist
        frontend_files = [
            'frontend/src/components/Dashboard/MultiCloudDashboard.jsx',
            'frontend/src/components/Azure/AzureResources.jsx',
            'frontend/src/components/Azure/AzureCostDashboard.jsx',
            'frontend/src/components/Common/ProviderSwitcher.jsx',
            'frontend/src/services/ApiService.js'
        ]
        
        for file_path in frontend_files:
            test_name = f"frontend_file_{os.path.basename(file_path)}"
            if os.path.exists(file_path):
                self.test_results['frontend_tests'][test_name] = {
                    'status': 'PASSED',
                    'message': f'Frontend file exists: {file_path}'
                }
                print(f"✅ {test_name}: PASSED")
            else:
                self.test_results['frontend_tests'][test_name] = {
                    'status': 'FAILED',
                    'message': f'Frontend file missing: {file_path}'
                }
                print(f"❌ {test_name}: FAILED - File missing")
        
        # Test frontend build
        await self.test_frontend_build()
    
    async def test_frontend_build(self):
        """Test frontend build process"""
        test_name = "frontend_build"
        try:
            import subprocess
            
            # Change to frontend directory
            original_dir = os.getcwd()
            os.chdir('frontend')
            
            try:
                # Test npm install
                result = subprocess.run(['npm', 'install'], 
                                      capture_output=True, 
                                      text=True, 
                                      timeout=60)
                
                if result.returncode == 0:
                    # Test build
                    result = subprocess.run(['npm', 'run', 'build'], 
                                          capture_output=True, 
                                          text=True, 
                                          timeout=60)
                    
                    if result.returncode == 0:
                        self.test_results['frontend_tests'][test_name] = {
                            'status': 'PASSED',
                            'message': 'Frontend builds successfully'
                        }
                        print(f"✅ {test_name}: PASSED")
                    else:
                        self.test_results['frontend_tests'][test_name] = {
                            'status': 'FAILED',
                            'message': f'Build failed: {result.stderr}'
                        }
                        print(f"❌ {test_name}: FAILED - Build error")
                else:
                    self.test_results['frontend_tests'][test_name] = {
                        'status': 'FAILED',
                        'message': f'npm install failed: {result.stderr}'
                    }
                    print(f"❌ {test_name}: FAILED - Install error")
                    
            finally:
                os.chdir(original_dir)
                
        except FileNotFoundError:
            self.test_results['frontend_tests'][test_name] = {
                'status': 'SKIPPED',
                'message': 'npm not found - skipping frontend build test'
            }
            print(f"⏭️  {test_name}: SKIPPED - npm not available")
        except Exception as e:
            self.test_results['frontend_tests'][test_name] = {
                'status': 'FAILED',
                'message': f'Unexpected error: {str(e)}'
            }
            print(f"❌ {test_name}: FAILED - {str(e)}")
    
    def generate_test_report(self):
        """Generate comprehensive test report"""
        print("\n📊 Test Results Summary")
        print("=" * 60)
        
        total_tests = 0
        passed_tests = 0
        failed_tests = 0
        skipped_tests = 0
        
        for category, tests in self.test_results.items():
            print(f"\n{category.replace('_', ' ').title()}:")
            print("-" * 30)
            
            for test_name, result in tests.items():
                status = result['status']
                message = result['message']
                
                if status == 'PASSED':
                    emoji = "✅"
                    passed_tests += 1
                elif status == 'FAILED':
                    emoji = "❌"
                    failed_tests += 1
                else:  # SKIPPED
                    emoji = "⏭️"
                    skipped_tests += 1
                
                total_tests += 1
                print(f"  {emoji} {test_name}: {status}")
                if message:
                    print(f"     {message}")
        
        # Overall summary
        print(f"\n📈 Overall Results:")
        print("-" * 20)
        print(f"Total Tests: {total_tests}")
        print(f"Passed: {passed_tests}")
        print(f"Failed: {failed_tests}")
        print(f"Skipped: {skipped_tests}")
        
        if total_tests > 0:
            success_rate = (passed_tests / (total_tests - skipped_tests)) * 100 if (total_tests - skipped_tests) > 0 else 0
            print(f"Success Rate: {success_rate:.1f}%")
        
        # Recommendations
        print(f"\n💡 Recommendations:")
        if failed_tests == 0:
            print("  🎉 All tests passed! Your multi-cloud integration is working perfectly.")
        else:
            print(f"  🔧 {failed_tests} test(s) failed. Review the error messages above.")
            print("  📚 Check the AZURE_SETUP.md file for configuration guidance.")
            print("  🏃 Ensure backend API server is running on http://localhost:8000")
            print("  🔑 Verify your Azure/AWS credentials are properly configured.")
        
        # Save report to file
        report_file = f"test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        try:
            import json
            with open(report_file, 'w') as f:
                json.dump({
                    'timestamp': datetime.now().isoformat(),
                    'summary': {
                        'total': total_tests,
                        'passed': passed_tests,
                        'failed': failed_tests,
                        'skipped': skipped_tests,
                        'success_rate': success_rate if total_tests > 0 else 0
                    },
                    'results': self.test_results
                }, f, indent=2)
            print(f"\n📁 Detailed report saved to: {report_file}")
        except Exception as e:
            print(f"⚠️  Could not save report file: {str(e)}")

async def main():
    """Main test function"""
    tester = MultiCloudTester()
    await tester.run_all_tests()

if __name__ == "__main__":
    asyncio.run(main())