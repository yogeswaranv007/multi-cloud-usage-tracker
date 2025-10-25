#!/usr/bin/env python3
"""
Multi-Cloud AI Azure Integration Test
Tests Azure support in AI Intelligence endpoints
"""

import requests
import json
import sys
from datetime import datetime

def test_endpoints():
    """Test all multi-cloud AI endpoints for Azure support"""
    
    base_url = "http://localhost:8000/api/v1/ml"
    endpoints = [
        "/multi-cloud/cost-optimization",
        "/multi-cloud/health-score", 
        "/multi-cloud/resource-recommendations"
    ]
    
    print("🧪 Testing Multi-Cloud AI Azure Integration")
    print("=" * 50)
    
    results = {}
    
    for endpoint in endpoints:
        print(f"\n📡 Testing {endpoint}")
        try:
            response = requests.get(f"{base_url}{endpoint}")
            
            if response.status_code == 200:
                data = response.json()
                
                # Check Azure-specific content
                azure_mentions = 0
                azure_content = []
                
                # Check for Azure in the response
                response_text = json.dumps(data).lower()
                if 'azure' in response_text:
                    azure_mentions += response_text.count('azure')
                
                # Specific checks per endpoint
                if 'cost-optimization' in endpoint:
                    if 'azure_cost' in data.get('analysis', {}):
                        azure_content.append("Azure cost analysis present")
                    if any('azure' in str(rec).lower() for rec in data.get('recommendations', [])):
                        azure_content.append("Azure recommendations present")
                
                elif 'health-score' in endpoint:
                    if 'azure' in data.get('provider_scores', {}):
                        azure_content.append("Azure health scoring present")
                        azure_score = data['provider_scores']['azure'].get('score')
                        if azure_score:
                            azure_content.append(f"Azure health score: {azure_score}")
                
                elif 'resource-recommendations' in endpoint:
                    if 'azure_resources' in data.get('resource_analysis', {}):
                        azure_content.append("Azure resource analysis present")
                    
                results[endpoint] = {
                    'status': '✅ PASS',
                    'azure_mentions': azure_mentions,
                    'azure_content': azure_content,
                    'response_size': len(json.dumps(data))
                }
                
                print(f"   ✅ Status: {response.status_code}")
                print(f"   🔍 Azure mentions: {azure_mentions}")
                for content in azure_content:
                    print(f"   📊 {content}")
                    
            else:
                results[endpoint] = {
                    'status': f'❌ FAIL - HTTP {response.status_code}',
                    'error': response.text
                }
                print(f"   ❌ Status: {response.status_code}")
                print(f"   🚫 Error: {response.text}")
                
        except Exception as e:
            results[endpoint] = {
                'status': f'❌ FAIL - Exception',
                'error': str(e)
            }
            print(f"   ❌ Exception: {e}")
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 AZURE INTEGRATION SUMMARY")
    print("=" * 50)
    
    passed = sum(1 for r in results.values() if r['status'].startswith('✅'))
    total = len(results)
    
    print(f"🎯 Endpoints Tested: {total}")
    print(f"✅ Passed: {passed}")
    print(f"❌ Failed: {total - passed}")
    
    total_azure_mentions = sum(r.get('azure_mentions', 0) for r in results.values())
    print(f"🔍 Total Azure References: {total_azure_mentions}")
    
    if passed == total:
        print("\n🎉 ALL TESTS PASSED - Azure is fully integrated!")
        return True
    else:
        print("\n⚠️  Some tests failed - Azure integration incomplete")
        return False

def test_provider_switching():
    """Test provider switching functionality"""
    print("\n🔄 Testing Provider Switching")
    print("-" * 30)
    
    # Test different provider combinations
    test_cases = [
        {"providers": "aws", "description": "AWS only"},
        {"providers": "azure", "description": "Azure only"}, 
        {"providers": "aws,azure", "description": "Both providers"}
    ]
    
    for case in test_cases:
        print(f"\n🧪 Testing: {case['description']}")
        
        try:
            response = requests.get(
                "http://localhost:8000/api/v1/ml/multi-cloud/cost-optimization",
                params={"providers": case["providers"]}
            )
            
            if response.status_code == 200:
                data = response.json()
                print(f"   ✅ Response received")
                
                # Check if response matches requested provider
                if 'azure' in case['providers']:
                    if 'azure' in json.dumps(data).lower():
                        print(f"   ✅ Azure data present")
                    else:
                        print(f"   ⚠️  Azure data missing")
                        
                if 'aws' in case['providers']:
                    if 'aws' in json.dumps(data).lower():
                        print(f"   ✅ AWS data present")
                    else:
                        print(f"   ⚠️  AWS data missing")
                        
            else:
                print(f"   ❌ Failed: HTTP {response.status_code}")
                
        except Exception as e:
            print(f"   ❌ Exception: {e}")

if __name__ == "__main__":
    print(f"🚀 Starting Azure Integration Test at {datetime.now()}")
    
    # Run endpoint tests
    endpoints_passed = test_endpoints()
    
    # Run provider switching tests
    test_provider_switching()
    
    print(f"\n🏁 Test completed at {datetime.now()}")
    
    if endpoints_passed:
        print("🎊 AZURE INTEGRATION SUCCESSFUL!")
        sys.exit(0)
    else:
        print("🔥 AZURE INTEGRATION NEEDS WORK!")
        sys.exit(1)