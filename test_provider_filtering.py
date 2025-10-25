#!/usr/bin/env python3
"""
Test script to verify Azure AI Intelligence provider filtering
"""
import requests
import json
from datetime import datetime

def test_provider_filtering():
    base_url = "http://localhost:8000/api/v1/ml"
    
    print("🧪 Testing Provider Filtering for AI Intelligence")
    print("=" * 60)
    
    # Test scenarios
    scenarios = [
        ("AWS Only", "aws"),
        ("Azure Only", "azure"),
        ("Both Providers", "aws,azure"),
        ("No Providers (Default)", None)
    ]
    
    endpoints = [
        ("Cost Optimization", "/multi-cloud/cost-optimization"),
        ("Health Score", "/multi-cloud/health-score"),
        ("Resource Recommendations", "/multi-cloud/resource-recommendations")
    ]
    
    for scenario_name, providers in scenarios:
        print(f"\n📊 Testing: {scenario_name}")
        print("-" * 40)
        
        for endpoint_name, endpoint_path in endpoints:
            try:
                url = f"{base_url}{endpoint_path}"
                params = {"providers": providers} if providers else {}
                
                response = requests.get(url, params=params, timeout=10)
                
                if response.status_code == 200:
                    data = response.json()
                    print(f"✅ {endpoint_name}: Success")
                    
                    # Check what providers are mentioned in the response
                    response_text = json.dumps(data).lower()
                    aws_mentions = response_text.count('aws')
                    azure_mentions = response_text.count('azure')
                    
                    print(f"   📈 AWS references: {aws_mentions}")
                    print(f"   📈 Azure references: {azure_mentions}")
                    
                    # Validate provider filtering
                    if providers == "aws" and azure_mentions == 0:
                        print("   ✅ AWS-only filtering working")
                    elif providers == "azure" and aws_mentions == 0:
                        print("   ✅ Azure-only filtering working")
                    elif providers == "aws,azure" and aws_mentions > 0 and azure_mentions > 0:
                        print("   ✅ Multi-provider mode working")
                    elif providers is None:
                        print("   ✅ Default mode (both providers)")
                    else:
                        print(f"   ⚠️  Provider filtering may not be working correctly")
                        
                else:
                    print(f"❌ {endpoint_name}: HTTP {response.status_code}")
                    
            except Exception as e:
                print(f"❌ {endpoint_name}: {str(e)}")
    
    print(f"\n🏁 Provider filtering test completed at {datetime.now()}")

if __name__ == "__main__":
    test_provider_filtering()