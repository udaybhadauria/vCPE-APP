#!/usr/bin/env python3
"""
Client script to interact with the RDKB Container Manager API
Examples for testing various endpoints
"""

import requests
import json
import sys
from requests.auth import HTTPBasicAuth

# Configuration
API_BASE_URL = "http://localhost:5000"
USERNAME = "admin"
PASSWORD = "secure_password_here"


class RDKBClient:
    def __init__(self, base_url, username, password):
        self.base_url = base_url
        self.username = username
        self.password = password
        self.auth = HTTPBasicAuth(username, password)
    
    def _request(self, method, endpoint, json_data=None, params=None):
        """Make HTTP request with authentication"""
        url = f"{self.base_url}{endpoint}"
        try:
            if method == 'GET':
                response = requests.get(url, auth=self.auth, params=params)
            elif method == 'POST':
                response = requests.post(url, auth=self.auth, json=json_data)
            else:
                raise ValueError(f"Unsupported method: {method}")
            
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error: {e}")
            return None
    
    def health_check(self):
        """Check API health"""
        return self._request('GET', '/health')
    
    def list_containers(self):
        """List all containers"""
        return self._request('GET', '/containers/list')
    
    def running_containers(self):
        """List running containers"""
        return self._request('GET', '/containers/running')
    
    def container_status(self, container_name):
        """Get container status"""
        return self._request('GET', f'/containers/{container_name}/status')
    
    def start_container(self, container_name):
        """Start a container"""
        return self._request('POST', f'/containers/{container_name}/start')
    
    def stop_container(self, container_name):
        """Stop a container"""
        return self._request('POST', f'/containers/{container_name}/stop')
    
    def restart_container(self, container_name):
        """Restart a container"""
        return self._request('POST', f'/containers/{container_name}/restart')
    
    def get_logs(self, container_name, lines=100):
        """Get container logs"""
        return self._request('GET', f'/containers/{container_name}/logs', params={'lines': lines})
    
    def get_brlan0(self):
        """Get CPE brlan0 IP address"""
        return self._request('GET', '/rdkb/brlan0')
    
    def rdkb_status(self):
        """Get rdkb-emu overall status"""
        return self._request('GET', '/rdkb/status')
    
    def execute_command(self, container_name, command):
        """Execute command in container"""
        return self._request('POST', f'/containers/{container_name}/exec', json_data={'command': command})


def print_response(response, title="Response"):
    """Pretty print JSON response"""
    if response:
        print(f"\n{'='*60}")
        print(f"{title}")
        print(f"{'='*60}")
        print(json.dumps(response, indent=2))
    else:
        print("Failed to get response")


def main():
    """Test various API endpoints"""
    
    client = RDKBClient(API_BASE_URL, USERNAME, PASSWORD)
    
    print("RDKB Container Manager - API Client Test")
    print(f"Connecting to: {API_BASE_URL}\n")
    
    # Test 1: Health check
    print("1. Health Check...")
    response = client.health_check()
    print_response(response, "Health Check")
    
    # Test 2: List all containers
    print("\n2. Listing all containers...")
    response = client.list_containers()
    print_response(response, "All Containers")
    
    # Test 3: List running containers
    print("\n3. Listing running containers...")
    response = client.running_containers()
    print_response(response, "Running Containers")
    
    # Test 4: Get rdkb-emu status
    print("\n4. Getting rdkb-emu status...")
    response = client.rdkb_status()
    print_response(response, "RDKB Status")
    
    # Test 5: Get brlan0 address
    print("\n5. Getting brlan0 IP address...")
    response = client.get_brlan0()
    print_response(response, "brlan0 Address")
    
    # Test 6: Check specific container status
    print("\n6. Checking rdkb-emu container status...")
    response = client.container_status('rdkb-emu')
    print_response(response, "rdkb-emu Status")
    
    # Test 7: Get logs (optional)
    print("\n7. Getting rdkb-emu logs (last 50 lines)...")
    response = client.get_logs('rdkb-emu', lines=50)
    print_response(response, "rdkb-emu Logs")
    
    # Test 8: Execute command in container
    print("\n8. Executing 'ip addr' in rdkb-emu...")
    response = client.execute_command('rdkb-emu', 'ip addr')
    print_response(response, "Command Execution Result")


if __name__ == '__main__':
    main()
