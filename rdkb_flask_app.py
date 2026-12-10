"""
Flask API for managing rdkb-emu Docker containers remotely
Provides REST endpoints to manage containers, check status, and execute operations
"""

from flask import Flask, jsonify, request, logging, send_from_directory
from functools import wraps
import subprocess
import os
import json
from datetime import datetime

app = Flask(__name__)
app.config['JSON_SORT_KEYS'] = False

# Docker connection configuration
DOCKER_CONFIG = {
    'host': os.getenv('DOCKER_HOST', 'localhost'),
    'port': int(os.getenv('DOCKER_PORT', '2225')),
    'user': os.getenv('DOCKER_USER', 'root'),
    'use_ssh': os.getenv('DOCKER_USE_SSH', 'true').lower() == 'true',
    'password': os.getenv('DOCKER_PASSWORD', 'rdkb1234')  # For SSH
}

# WebPA configuration
WEBPA_CONFIG = {
    'server_container': os.getenv('WEBPA_CONTAINER', 'webpa-server-wan'),
    'server_url': os.getenv('WEBPA_SERVER_URL', 'http://127.0.0.1:8080'),
    'device_id': os.getenv('WEBPA_DEVICE_ID', '023e6abbe001'),
    'timeout': int(os.getenv('WEBPA_TIMEOUT', '20'))
}

# Simple authentication - replace with secure credentials
VALID_USERS = {
    'admin': 'password',  # Changed to 'password' to match dashboard default
    'operator': 'operator_pass'
}

API_KEYS = {}  # For token-based auth after login


def check_auth(username, password):
    """Validate username/password"""
    return username in VALID_USERS and VALID_USERS[username] == password


def login_required(f):
    """Decorator to require authentication"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        auth = request.authorization
        if not auth:
            return jsonify({'error': 'Authentication required'}), 401
        
        if not check_auth(auth.username, auth.password):
            return jsonify({'error': 'Invalid credentials'}), 401
        
        return f(*args, **kwargs)
    return decorated_function


def run_command(cmd, use_remote=True):
    """Execute shell command locally or remotely via SSH"""
    try:
        if use_remote and DOCKER_CONFIG['use_ssh']:
            # Execute remotely via SSH with sshpass for password authentication
            # Use list form to avoid shell escaping issues
            ssh_cmd_list = [
                'sshpass',
                '-p', DOCKER_CONFIG['password'],
                'ssh',
                '-o', 'StrictHostKeyChecking=no',
                '-p', str(DOCKER_CONFIG['port']),
                f"{DOCKER_CONFIG['user']}@{DOCKER_CONFIG['host']}",
                cmd
            ]
            result = subprocess.run(
                ssh_cmd_list,
                capture_output=True,
                text=True,
                timeout=30
            )
        else:
            # Execute locally
            result = subprocess.run(
                cmd,
                shell=True,
                capture_output=True,
                text=True,
                timeout=30
            )
        return {
            'success': result.returncode == 0,
            'output': result.stdout,
            'error': result.stderr,
            'return_code': result.returncode
        }
    except subprocess.TimeoutExpired:
        return {'success': False, 'error': 'Command timeout'}
    except Exception as e:
        return {'success': False, 'error': str(e)}


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'service': 'rdkb-container-manager'
    })


@app.route('/login', methods=['POST'])
def login():
    """Login and get token (for future use)"""
    data = request.json
    username = data.get('username')
    password = data.get('password')
    
    if not username or not password:
        return jsonify({'error': 'Username and password required'}), 400
    
    if not check_auth(username, password):
        return jsonify({'error': 'Invalid credentials'}), 401
    
    # Generate a simple token (in production, use JWT)
    token = f"{username}_{datetime.now().timestamp()}"
    API_KEYS[token] = username
    
    return jsonify({
        'token': token,
        'message': 'Login successful'
    })


@app.route('/config', methods=['GET'])
@login_required
def get_config():
    """Get current Docker connection configuration"""
    return jsonify({
        'docker_config': {
            'host': DOCKER_CONFIG['host'],
            'port': DOCKER_CONFIG['port'],
            'user': DOCKER_CONFIG['user'],
            'use_ssh': DOCKER_CONFIG['use_ssh']
        },
        'timestamp': datetime.now().isoformat()
    })


@app.route('/config', methods=['POST'])
@login_required
def set_config():
    """Update Docker connection configuration"""
    data = request.json
    if 'host' in data:
        DOCKER_CONFIG['host'] = data['host']
    if 'port' in data:
        DOCKER_CONFIG['port'] = int(data['port'])
    if 'user' in data:
        DOCKER_CONFIG['user'] = data['user']
    if 'use_ssh' in data:
        DOCKER_CONFIG['use_ssh'] = data['use_ssh']
    if 'password' in data:
        DOCKER_CONFIG['password'] = data['password']
    
    return jsonify({
        'message': 'Configuration updated',
        'docker_config': {
            'host': DOCKER_CONFIG['host'],
            'port': DOCKER_CONFIG['port'],
            'user': DOCKER_CONFIG['user'],
            'use_ssh': DOCKER_CONFIG['use_ssh']
        },
        'timestamp': datetime.now().isoformat()
    })


@app.route('/config/test', methods=['POST'])
@login_required
def test_config():
    """Test the Docker connection with current configuration"""
    test_cmd = 'docker ps -q'
    result = run_command(test_cmd)
    return jsonify({
        'connection_test': result,
        'docker_config': {
            'host': DOCKER_CONFIG['host'],
            'port': DOCKER_CONFIG['port'],
            'user': DOCKER_CONFIG['user'],
            'use_ssh': DOCKER_CONFIG['use_ssh']
        },
        'timestamp': datetime.now().isoformat()
    })


@app.route('/containers/list', methods=['GET'])
@login_required
def list_containers():
    """List all containers with their status"""
    result = run_command('docker ps -a --format "table {{.ID}}\t{{.Names}}\t{{.Status}}\t{{.Image}}"')
    
    if not result['success']:
        return jsonify({'error': result['error']}), 500
    
    return jsonify({
        'containers': result['output'],
        'timestamp': datetime.now().isoformat()
    })


@app.route('/containers/running', methods=['GET'])
@login_required
def running_containers():
    """List only running containers"""
    result = run_command('docker ps --format "table {{.ID}}\t{{.Names}}\t{{.Status}}\t{{.Image}}"')
    
    if not result['success']:
        return jsonify({'error': result['error']}), 500
    
    return jsonify({
        'running_containers': result['output'],
        'timestamp': datetime.now().isoformat()
    })


@app.route('/containers/<container_name>/status', methods=['GET'])
@login_required
def container_status(container_name):
    """Get detailed status of a specific container"""
    result = run_command(f'docker inspect {container_name} --format="{{{{.State.Running}}}}\t{{{{.State.Status}}}}\t{{{{.State.ExitCode}}}}"')
    
    if not result['success']:
        return jsonify({'error': f'Container {container_name} not found'}), 404
    
    return jsonify({
        'container': container_name,
        'status': result['output'].strip(),
        'timestamp': datetime.now().isoformat()
    })


@app.route('/containers/<container_name>/start', methods=['POST'])
@login_required
def start_container(container_name):
    """Start a stopped container"""
    result = run_command(f'docker start {container_name}')
    
    if not result['success']:
        return jsonify({'error': result['error']}), 500
    
    return jsonify({
        'action': 'start',
        'container': container_name,
        'success': True,
        'message': f'{container_name} started successfully',
        'timestamp': datetime.now().isoformat()
    })


@app.route('/containers/<container_name>/stop', methods=['POST'])
@login_required
def stop_container(container_name):
    """Stop a running container"""
    result = run_command(f'docker stop {container_name}')
    
    if not result['success']:
        return jsonify({'error': result['error']}), 500
    
    return jsonify({
        'action': 'stop',
        'container': container_name,
        'success': True,
        'message': f'{container_name} stopped successfully',
        'timestamp': datetime.now().isoformat()
    })


@app.route('/containers/<container_name>/restart', methods=['POST'])
@login_required
def restart_container(container_name):
    """Restart a container"""
    result = run_command(f'docker restart {container_name}')
    
    if not result['success']:
        return jsonify({'error': result['error']}), 500
    
    return jsonify({
        'action': 'restart',
        'container': container_name,
        'success': True,
        'message': f'{container_name} restarted successfully',
        'timestamp': datetime.now().isoformat()
    })


@app.route('/containers/<container_name>/logs', methods=['GET'])
@login_required
def container_logs(container_name):
    """Get container logs"""
    lines = request.args.get('lines', 100, type=int)
    result = run_command(f'docker logs --tail {lines} {container_name}')
    
    if not result['success']:
        return jsonify({'error': result['error']}), 500
    
    return jsonify({
        'container': container_name,
        'logs': result['output'],
        'lines': lines,
        'timestamp': datetime.now().isoformat()
    })


@app.route('/rdkb/brlan0', methods=['GET'])
@login_required
def get_brlan0():
    """Get CPE's brlan0 IP address without entering container"""
    # Check if rdkb-emu container exists
    check_result = run_command('docker ps -a --filter "name=rdkb-emu" --format "{{.Names}}"')
    
    if not check_result['success'] or not check_result['output'].strip():
        return jsonify({
            'error': 'rdkb-emu container not found',
            'available_containers': 'Run "docker ps -a" to see available containers',
            'info': 'N/A - Container not running'
        }), 404
    
    result = run_command('docker exec rdkb-emu ip addr show brlan0 2>/dev/null || echo "Cannot access brlan0"')
    
    if not result['success']:
        return jsonify({
            'error': 'Could not retrieve brlan0 info',
            'info': 'Error executing command in container'
        }), 500
    
    return jsonify({
        'interface': 'brlan0',
        'info': result['output'],
        'timestamp': datetime.now().isoformat()
    })


@app.route('/rdkb/status', methods=['GET'])
@login_required
def rdkb_status():
    """Get overall rdkb-emu status"""
    ps_result = run_command('docker ps -a')
    
    if not ps_result['success']:
        return jsonify({'error': ps_result['error']}), 500
    
    brlan_result = run_command('docker exec rdkb-emu ip addr show brlan0 2>/dev/null || echo "Container not running"')
    
    return jsonify({
        'rdkb_container': 'rdkb-emu',
        'docker_output': ps_result['output'],
        'brlan0_info': brlan_result['output'],
        'timestamp': datetime.now().isoformat()
    })


@app.route('/rdkb/firmware', methods=['GET'])
@login_required
def get_firmware():
    """Get current vCPE firmware version"""
    firmware_version = None
    
    # Priority 1: Read from config file (most reliable)
    # Try to find container_parameter.txt dynamically
    try:
        # Try multiple possible locations
        possible_paths = [
            '/home/jool/meta-rdk-vcpe/emu-orchestration/container_parameter.txt',
            '/home/ubhada957/meta-rdk-vcpe/emu-orchestration/container_parameter.txt',
            os.path.expanduser('~/meta-rdk-vcpe/emu-orchestration/container_parameter.txt'),
            '/opt/meta-rdk-vcpe/emu-orchestration/container_parameter.txt',
            '/root/meta-rdk-vcpe/emu-orchestration/container_parameter.txt',
        ]
        
        # Also check environment variable
        if 'VCPE_META_RDK_PATH' in os.environ:
            possible_paths.insert(0, os.path.join(os.environ['VCPE_META_RDK_PATH'], 'emu-orchestration', 'container_parameter.txt'))
        
        param_file = None
        for path in possible_paths:
            if os.path.exists(path):
                param_file = path
                break
        
        if param_file:
            with open(param_file, 'r') as f:
                for line in f:
                    if 'rdkb-emu' in line and '.tar.gz' in line:
                        parts = line.split(':')
                        if len(parts) > 1:
                            version = parts[1].strip()
                            version = version.replace('.rootfs.tar.gz', '').replace('.tar.gz', '').strip()
                            if version:
                                firmware_version = version
                                break
    except Exception:
        pass
    
    # Fallback: Try container methods
    if not firmware_version:
        # Try docker inspect
        result = run_command('docker inspect rdkb-emu --format="{{.Config.Image}}" 2>/dev/null')
        if result['success'] and result['output'].strip():
            image_name = result['output'].strip()
            if ':' in image_name:
                firmware_version = image_name.split(':')[1]
            else:
                firmware_version = image_name
    
    if not firmware_version:
        # Try deviceinfo.sh
        result = run_command('docker exec rdkb-emu deviceinfo.sh -fw 2>/dev/null')
        if result['success'] and result['output'].strip():
            firmware_version = result['output'].strip()
    
    if not firmware_version:
        # Try dmcli
        result = run_command('docker exec rdkb-emu dmcli eRT getv Device.DeviceInfo.SoftwareVersion 2>/dev/null')
        if result['success'] and result['output'].strip():
            for line in result['output'].split('\n'):
                if 'value' in line.lower():
                    firmware_version = line.split(':', 1)[-1].strip()
                    break
    
    if not firmware_version:
        firmware_version = "Unable to retrieve firmware version"
    
    return jsonify({
        'firmware_version': firmware_version,
        'container': 'rdkb-emu',
        'timestamp': datetime.now().isoformat()
    })


@app.route('/containers/<container_name>/exec', methods=['POST'])
@login_required
def execute_in_container(container_name):
    """Execute a command inside a container"""
    data = request.json
    command = data.get('command')
    
    if not command:
        return jsonify({'error': 'Command required'}), 400
    
    # Safety check: prevent certain dangerous commands
    dangerous_cmds = ['rm -rf /', 'dd if=', 'fork bomb']
    if any(dangerous in command for dangerous in dangerous_cmds):
        return jsonify({'error': 'Command not allowed for security reasons'}), 403
    
    result = run_command(f'docker exec {container_name} {command}')
    
    return jsonify({
        'container': container_name,
        'command': command,
        'output': result['output'],
        'error': result['error'],
        'success': result['success'],
        'timestamp': datetime.now().isoformat()
    })


@app.route('/info', methods=['GET'])
def info():
    """API documentation"""
    return jsonify({
        'name': 'RDKB Container Manager API',
        'version': '1.0.0',
        'description': 'Remote management API for rdkb-emu Docker containers',
        'endpoints': {
            'health': 'GET /health - Health check',
            'ui': 'GET / or /ui - Web UI Dashboard',
            'login': 'POST /login - Login with credentials',
            'list_containers': 'GET /containers/list - List all containers',
            'running_containers': 'GET /containers/running - List running containers',
            'container_status': 'GET /containers/<name>/status - Get container status',
            'start_container': 'POST /containers/<name>/start - Start a container',
            'stop_container': 'POST /containers/<name>/stop - Stop a container',
            'restart_container': 'POST /containers/<name>/restart - Restart a container',
            'container_logs': 'GET /containers/<name>/logs?lines=100 - Get logs',
            'execute_in_container': 'POST /containers/<name>/exec - Execute command',
            'get_brlan0': 'GET /rdkb/brlan0 - Get CPE brlan0 address',
            'rdkb_status': 'GET /rdkb/status - Get overall rdkb-emu status',
            'get_firmware': 'GET /rdkb/firmware - Get current vCPE firmware version'
        }
    })


@app.route('/', methods=['GET'])
@app.route('/ui', methods=['GET'])
def serve_ui():
    """Serve the web UI dashboard"""
    try:
        # Get the directory where this script is located
        script_dir = os.path.dirname(os.path.abspath(__file__))
        return send_from_directory(script_dir, 'index.html')
    except Exception as e:
        return jsonify({'error': 'UI not found', 'message': str(e)}), 404


@app.route('/<path:filename>')
def serve_static(filename):
    """Serve static files (CSS, JS, etc)"""
    try:
        script_dir = os.path.dirname(os.path.abspath(__file__))
        return send_from_directory(script_dir, filename)
    except Exception as e:
        return jsonify({'error': 'File not found'}), 404


# ============ WebPA Endpoints ============

@app.route('/webpa/config', methods=['GET'])
@login_required
def webpa_config():
    """Get WebPA configuration"""
    return jsonify({
        'webpa_config': {
            'server_container': WEBPA_CONFIG['server_container'],
            'server_url': WEBPA_CONFIG['server_url'],
            'device_id': WEBPA_CONFIG['device_id'],
            'timeout': WEBPA_CONFIG['timeout']
        },
        'timestamp': datetime.now().isoformat()
    })


@app.route('/webpa/get', methods=['POST'])
@login_required
def webpa_get():
    """Get WebPA parameter value"""
    data = request.json
    parameter = data.get('parameter')
    device_id = data.get('device_id', WEBPA_CONFIG['device_id'])
    
    if not parameter:
        return jsonify({'error': 'parameter is required'}), 400
    
    # Build JSON payload
    payload = {
        "device_id": device_id,
        "command": "get",
        "parameter": parameter
    }
    
    payload_json = json.dumps(payload)
    # Escape double quotes for the shell since we'll use double quotes for the -d parameter
    payload_json_escaped = payload_json.replace('"', '\\"')
    
    docker_cmd = f'docker exec {WEBPA_CONFIG["server_container"]} curl -s -X POST {WEBPA_CONFIG["server_url"]}/v1/request -H "Content-Type: application/json" -d "{payload_json_escaped}"'
    
    result = run_command(docker_cmd, use_remote=True)
    
    if result['success']:
        try:
            # Parse and return the JSON response
            response_data = json.loads(result['output'])
            return jsonify({
                'success': True,
                'device_id': device_id,
                'parameter': parameter,
                'response': response_data,
                'timestamp': datetime.now().isoformat()
            })
        except json.JSONDecodeError as e:
            return jsonify({
                'success': False,
                'error': f'Invalid JSON response: {str(e)}',
                'raw_output': result['output']
            }), 500
    else:
        return jsonify({
            'success': False,
            'error': result['error'],
            'output': result['output']
        }), 500


@app.route('/webpa/set', methods=['POST'])
@login_required
def webpa_set():
    """Set WebPA parameter value"""
    data = request.json
    parameter = data.get('parameter')
    value = data.get('value')
    device_id = data.get('device_id', WEBPA_CONFIG['device_id'])
    data_type = data.get('dataType', 0)
    timeout = data.get('timeout', WEBPA_CONFIG['timeout'])
    
    if not parameter or value is None:
        return jsonify({'error': 'parameter and value are required'}), 400
    
    # Build JSON payload
    payload = {
        "device_id": device_id,
        "command": "set",
        "parameter": parameter,
        "value": str(value),
        "dataType": data_type,
        "timeout": timeout
    }
    
    payload_json = json.dumps(payload)
    # Escape double quotes for the shell since we'll use double quotes for the -d parameter
    payload_json_escaped = payload_json.replace('"', '\\"')
    
    docker_cmd = f'docker exec {WEBPA_CONFIG["server_container"]} curl -s -X POST {WEBPA_CONFIG["server_url"]}/v1/request -H "Content-Type: application/json" -d "{payload_json_escaped}"'
    
    result = run_command(docker_cmd, use_remote=True)
    
    if result['success']:
        try:
            # Parse and return the JSON response
            response_data = json.loads(result['output'])
            return jsonify({
                'success': True,
                'device_id': device_id,
                'parameter': parameter,
                'value': value,
                'response': response_data,
                'timestamp': datetime.now().isoformat()
            })
        except json.JSONDecodeError as e:
            return jsonify({
                'success': False,
                'error': f'Invalid JSON response: {str(e)}',
                'raw_output': result['output']
            }), 500
    else:
        return jsonify({
            'success': False,
            'error': result['error'],
            'output': result['output']
        }), 500


@app.route('/webpa/devices', methods=['GET', 'POST'])
@login_required
def webpa_devices():
    """Get list of devices connected to WebPA server"""
    curl_cmd = f"curl -s {WEBPA_CONFIG['server_url']}/v1/devices"
    
    result = run_command(f"docker exec {WEBPA_CONFIG['server_container']} {curl_cmd}")
    
    if result['success']:
        try:
            response_data = json.loads(result['output'])
            return jsonify({
                'success': True,
                'devices': response_data,
                'timestamp': datetime.now().isoformat()
            })
        except json.JSONDecodeError:
            return jsonify({
                'success': False,
                'error': 'Invalid JSON response from WebPA server',
                'raw_output': result['output']
            }), 500
    else:
        return jsonify({
            'success': False,
            'error': result['error'],
            'output': result['output']
        }), 500


@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found', 'path': request.path}), 404


@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500


if __name__ == '__main__':
    # WARNING: Never run with debug=True in production!
    # In production, use Gunicorn, uWSGI, or similar
    app.run(
        host='0.0.0.0',  # Listen on all interfaces
        port=5000,
        debug=False,
        threaded=True
    )
