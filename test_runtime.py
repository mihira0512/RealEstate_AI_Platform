"""
Runtime Test Suite - Start API and Test Live Endpoints
Tests actual runtime behavior of the MHPP system
"""

import requests
import time
import sys
from pathlib import Path

API_BASE = "http://localhost:8000"
TEST_RESULTS = []

def test_endpoint(method: str, endpoint: str, data: dict = None, expected_status: int = 200):
    """Test a single API endpoint"""
    url = f"{API_BASE}{endpoint}"
    
    try:
        if method.upper() == "GET":
            response = requests.get(url, timeout=5)
        elif method.upper() == "POST":
            response = requests.post(url, json=data, timeout=5)
        
        success = response.status_code == expected_status
        status_symbol = "✓" if success else "✗"
        
        print(f"  {status_symbol} {method.upper()} {endpoint} -> {response.status_code}")
        
        TEST_RESULTS.append({
            "endpoint": endpoint,
            "method": method,
            "status": response.status_code,
            "expected": expected_status,
            "passed": success
        })
        
        return success, response
    
    except requests.exceptions.ConnectionError:
        print(f"  ✗ {method.upper()} {endpoint} -> CONNECTION REFUSED (Is server running?)")
        TEST_RESULTS.append({
            "endpoint": endpoint,
            "method": method,
            "status": "CONNECTION_ERROR",
            "expected": expected_status,
            "passed": False
        })
        return False, None
    
    except Exception as e:
        print(f"  ✗ {method.upper()} {endpoint} -> ERROR: {str(e)}")
        TEST_RESULTS.append({
            "endpoint": endpoint,
            "method": method,
            "status": f"ERROR: {str(e)}",
            "expected": expected_status,
            "passed": False
        })
        return False, None


def run_runtime_tests():
    """Run comprehensive runtime tests"""
    
    print("\n" + "="*70)
    print("RUNTIME API TESTS")
    print("="*70)
    print("\nChecking if API server is running at http://localhost:8000")
    print("If not running, start with: uvicorn services.api.app.main:app --reload\n")
    
    # Test 1: Health Check
    print("\n[1/7] Health Check")
    print("-" * 70)
    test_endpoint("GET", "/health")
    
    # Test 2: Authentication
    print("\n[2/7] Authentication Endpoints")
    print("-" * 70)
    test_endpoint("GET", "/api/v1/auth/test-login")
    
    success, response = test_endpoint("POST", "/api/v1/auth/login", {
        "username": "demo_user",
        "password": "demo123"
    })
    
    token = None
    if success and response:
        try:
            token = response.json().get("access_token")
            print(f"    → Token obtained: {token[:20]}...")
        except:
            pass
    
    # Test 3: Prediction Endpoints
    print("\n[3/7] Prediction Endpoints")
    print("-" * 70)
    
    # Test predict/raw with mock embedding (expects List[List[float]])
    test_endpoint("POST", "/predict/raw", [[0.1] * 2304])
    
    # Test 4: Property Endpoints
    print("\n[4/7] Property Endpoints")
    print("-" * 70)
    test_endpoint("GET", "/property/1")  # Expect 200 with mock data
    
    test_endpoint("POST", "/property/search", {
        "location": "Melbourne, VIC",
        "price_range": (300000, 1000000),
        "features": {"bedrooms": 3}
    })
    
    # Test 5: Market Endpoints
    print("\n[5/7] Market Endpoints")
    print("-" * 70)
    test_endpoint("GET", "/market/trends?location=Melbourne")
    test_endpoint("GET", "/market/macro")
    
    # Test 6: Geo Endpoints
    print("\n[6/7] Geo Endpoints")
    print("-" * 70)
    test_endpoint("GET", "/geo/nearby?latitude=-37.8136&longitude=144.9631&radius_km=1.0")
    test_endpoint("GET", "/geo/pois/1")
    
    # Test 7: Explainability
    print("\n[7/7] Explainability Endpoints")
    print("-" * 70)
    test_endpoint("POST", "/explain/1?embedding=" + ",".join(["0.1"]*10), expected_status=422)  # Simplified test - full embedding too long for URL
    
    # Summary
    print("\n" + "="*70)
    print("TEST SUMMARY")
    print("="*70)
    
    passed = sum(1 for t in TEST_RESULTS if t["passed"])
    total = len(TEST_RESULTS)
    
    print(f"\nTotal Tests: {total}")
    print(f"Passed: {passed} ✓")
    print(f"Failed: {total - passed} ✗")
    print(f"Success Rate: {(passed/total*100):.1f}%")
    
    if passed < total:
        print("\n⚠️  Some tests failed. Make sure:")
        print("   1. API server is running: uvicorn services.api.app.main:app --reload")
        print("   2. All dependencies installed: pip install -r services/api/requirements.txt")
        print("   3. Check terminal output for errors")
    else:
        print("\n🎉 ALL RUNTIME TESTS PASSED!")
    
    return passed == total


if __name__ == "__main__":
    success = run_runtime_tests()
    sys.exit(0 if success else 1)
