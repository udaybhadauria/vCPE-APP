#!/usr/bin/env python3
"""
Verification script to test Flask API locally before deployment
Run this on the Linux VM after starting the Flask app
"""

import requests
import json
import sys
from time import sleep

API_URL = "http://localhost:5000"
USERNAME = "admin"
PASSWORD = "secure_password_here"

class bcolors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

def print_test(name, passed, details=""):
    status = f"{bcolors.GREEN}✓ PASS{bcolors.ENDC}" if passed else f"{bcolors.RED}✗ FAIL{bcolors.ENDC}"
    print(f"  {status} - {name}")
    if details:
        print(f"      {details}")

def print_header(text):
    print(f"\n{bcolors.BOLD}{bcolors.BLUE}{'='*70}{bcolors.ENDC}")
    print(f"{bcolors.BOLD}{bcolors.BLUE}{text:^70}{bcolors.ENDC}")
    print(f"{bcolors.BOLD}{bcolors.BLUE}{'='*70}{bcolors.ENDC}\n")

def test_connectivity():
    """Test basic connectivity to Flask app"""
    print_header("1. CONNECTIVITY TESTS")
    
    try:
        response = requests.get(f"{API_URL}/health", timeout=5)
        print_test("Flask app is running", response.status_code == 200)
        return True
    except requests.exceptions.ConnectionError:
        print_test("Flask app is running", False, "Cannot connect to localhost:5000")
        print(f"{bcolors.RED}  ERROR: Make sure Flask app is running with:${bcolors.ENDC}")
        print(f"{bcolors.RED}    python3 rdkb_flask_app.py${bcolors.ENDC}")
        return False
    except Exception as e:
        print_test("Flask app is running", False, str(e))
        return False

def test_health_check():
    """Test health check endpoint"""
    print_header("2. HEALTH CHECK")
    
    try:
        response = requests.get(f"{API_URL}/health")
        passed = response.status_code == 200
        print_test("Health endpoint (no auth)", passed)
        
        if passed:
            data = response.json()
            print_test("Response contains status", 'status' in data)
            print_test("Response contains timestamp", 'timestamp' in data)
            print_test("Status is 'healthy'", data.get('status') == 'healthy')
        return passed
    except Exception as e:
        print_test("Health endpoint", False, str(e))
        return False

def test_info_endpoint():
    """Test info/documentation endpoint"""
    print_header("3. INFO ENDPOINT")
    
    try:
        response = requests.get(f"{API_URL}/info")
        passed = response.status_code == 200
        print_test("Info endpoint (no auth)", passed)
        
        if passed:
            data = response.json()
            print_test("Response has endpoints", 'endpoints' in data)
            print_test("Response has version", 'version' in data)
        return passed
    except Exception as e:
        print_test("Info endpoint", False, str(e))
        return False

def test_authentication():
    """Test authentication mechanisms"""
    print_header("4. AUTHENTICATION TESTS")
    
    # Test without auth
    try:
        response = requests.get(f"{API_URL}/containers/list")
        no_auth_works = response.status_code == 401
        print_test("401 returned when no auth provided", no_auth_works)
    except Exception as e:
        print_test("401 returned when no auth provided", False, str(e))
        no_auth_works = False
    
    # Test with wrong password
    try:
        response = requests.get(
            f"{API_URL}/containers/list",
            auth=("admin", "wrong_password")
        )
        wrong_password = response.status_code == 401
        print_test("401 returned for wrong password", wrong_password)
    except Exception as e:
        print_test("401 returned for wrong password", False, str(e))
        wrong_password = False
    
    # Test with correct password
    try:
        response = requests.get(
            f"{API_URL}/containers/list",
            auth=(USERNAME, PASSWORD)
        )
        correct_password = response.status_code in [200, 500]  # 500 means auth passed but docker error
        print_test("Request succeeds with correct credentials", correct_password)
        return correct_password
    except Exception as e:
        print_test("Request succeeds with correct credentials", False, str(e))
        return False

def test_docker_commands():
    """Test Docker command execution"""
    print_header("5. DOCKER FUNCTIONALITY TESTS")
    
    auth = (USERNAME, PASSWORD)
    
    # Test container listing
    try:
        response = requests.get(f"{API_URL}/containers/list", auth=auth)
        list_works = response.status_code == 200
        print_test("Container listing endpoint", list_works)
        
        if list_works:
            data = response.json()
            print_test("Response contains containers field", 'containers' in data)
    except Exception as e:
        print_test("Container listing endpoint", False, str(e))
        list_works = False
    
    # Test running containers
    try:
        response = requests.get(f"{API_URL}/containers/running", auth=auth)
        running_works = response.status_code == 200
        print_test("Running containers endpoint", running_works)
    except Exception as e:
        print_test("Running containers endpoint", False, str(e))
        running_works = False
    
    # Test brlan0 endpoint (might fail if rdkb-emu not running)
    try:
        response = requests.get(f"{API_URL}/rdkb/brlan0", auth=auth)
        brlan0_works = response.status_code in [200, 500]  # 500 if container not running
        print_test("brlan0 endpoint (if container running)", brlan0_works)
    except Exception as e:
        print_test("brlan0 endpoint", False, str(e))
        brlan0_works = False
    
    return list_works and running_works

def test_rdkb_specific():
    """Test RDKB-specific endpoints"""
    print_header("6. RDKB-SPECIFIC ENDPOINTS")
    
    auth = (USERNAME, PASSWORD)
    
    # Test rdkb status
    try:
        response = requests.get(f"{API_URL}/rdkb/status", auth=auth)
        status_works = response.status_code == 200
        print_test("RDKB status endpoint", status_works)
        
        if status_works:
            data = response.json()
            print_test("Response contains rdkb_container field", 'rdkb_container' in data)
            print_test("Response contains docker_output field", 'docker_output' in data)
    except Exception as e:
        print_test("RDKB status endpoint", False, str(e))
        status_works = False
    
    return status_works

def test_error_handling():
    """Test error handling"""
    print_header("7. ERROR HANDLING")
    
    auth = (USERNAME, PASSWORD)
    
    # Test non-existent endpoint
    try:
        response = requests.get(f"{API_URL}/nonexistent", auth=auth)
        four_oh_four = response.status_code == 404
        print_test("404 for non-existent endpoint", four_oh_four)
    except Exception as e:
        print_test("404 for non-existent endpoint", False, str(e))
        four_oh_four = False
    
    # Test invalid container name
    try:
        response = requests.get(
            f"{API_URL}/containers/nonexistent_container/status",
            auth=auth
        )
        invalid_container = response.status_code in [404, 500]
        print_test("Error handling for invalid container", invalid_container)
    except Exception as e:
        print_test("Error handling for invalid container", False, str(e))
        invalid_container = False
    
    return four_oh_four and invalid_container

def test_response_format():
    """Test JSON response format"""
    print_header("8. RESPONSE FORMAT")
    
    auth = (USERNAME, PASSWORD)
    
    try:
        response = requests.get(f"{API_URL}/containers/list", auth=auth)
        is_json = response.headers.get('content-type', '').startswith('application/json')
        print_test("Response is valid JSON", is_json)
        
        if is_json:
            data = response.json()
            print_test("Response is a dictionary", isinstance(data, dict))
            print_test("Response has timestamp", 'timestamp' in data)
            
            # Check JSON formatting
            json_str = json.dumps(data, indent=2)
            is_readable = len(json_str) > 10
            print_test("JSON is properly formatted", is_readable)
        return is_json
    except Exception as e:
        print_test("Response format", False, str(e))
        return False

def test_stress():
    """Simple stress test"""
    print_header("9. STRESS TEST (10 requests)")
    
    auth = (USERNAME, PASSWORD)
    successful = 0
    failed = 0
    times = []
    
    try:
        import time
        for i in range(10):
            start = time.time()
            try:
                response = requests.get(
                    f"{API_URL}/health",
                    timeout=5
                )
                elapsed = time.time() - start
                times.append(elapsed)
                if response.status_code == 200:
                    successful += 1
                else:
                    failed += 1
            except:
                failed += 1
        
        print_test(f"Successful requests: {successful}/10", successful >= 9)
        if times:
            avg_time = sum(times) / len(times)
            print_test(f"Average response time: {avg_time:.3f}s", True)
            print_test("Response time < 500ms", avg_time < 0.5)
        
        return successful >= 9
    except Exception as e:
        print_test("Stress test", False, str(e))
        return False

def main():
    """Run all tests"""
    print(f"\n{bcolors.BOLD}{bcolors.CYAN}")
    print("╔" + "═"*68 + "╗")
    print("║" + " RDKB Container Manager API - Verification Script ".center(68) + "║")
    print("╚" + "═"*68 + "╝")
    print(f"{bcolors.ENDC}\n")
    
    # Store test results
    results = []
    
    # Run tests
    if not test_connectivity():
        print(f"\n{bcolors.RED}{bcolors.BOLD}✗ Cannot connect to Flask app - Aborting tests{bcolors.ENDC}")
        return 1
    
    results.append(("Health Check", test_health_check()))
    results.append(("Info Endpoint", test_info_endpoint()))
    results.append(("Authentication", test_authentication()))
    results.append(("Docker Commands", test_docker_commands()))
    results.append(("RDKB Endpoints", test_rdkb_specific()))
    results.append(("Error Handling", test_error_handling()))
    results.append(("Response Format", test_response_format()))
    results.append(("Stress Test", test_stress()))
    
    # Summary
    print_header("TEST SUMMARY")
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = f"{bcolors.GREEN}✓{bcolors.ENDC}" if result else f"{bcolors.RED}✗{bcolors.ENDC}"
        print(f"  {status} {test_name}")
    
    print(f"\n  Overall: {passed}/{total} test groups passed")
    
    if passed == total:
        print(f"\n{bcolors.GREEN}{bcolors.BOLD}✓ All tests passed! Flask API is ready to use.{bcolors.ENDC}\n")
        return 0
    else:
        print(f"\n{bcolors.YELLOW}{bcolors.BOLD}⚠ Some tests failed. Check output above for details.{bcolors.ENDC}\n")
        return 1

if __name__ == "__main__":
    sys.exit(main())
