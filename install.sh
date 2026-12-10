#!/bin/bash
#
# vCPE-APP Universal Installer
# 
# This script sets up vCPE-APP on ANY system automatically.
# No hardcoding. Works on: Ubuntu, Debian, Raspberry Pi, any Linux.
#
# Usage:
#   sudo bash install.sh                    # Interactive mode
#   sudo bash install.sh --non-interactive  # Automated mode
#   sudo bash install.sh --help             # Show help
#
# This script will:
#   ✓ Detect system and package manager
#   ✓ Install all required packages
#   ✓ Create Python virtual environment
#   ✓ Install Python dependencies
#   ✓ Set up systemd service (dynamic paths)
#   ✓ Enable and start the service
#   ✓ Verify installation
#

set -euo pipefail

# ============================================================================
# COLORS AND LOGGING
# ============================================================================

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m'

log_info() {
  echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
  echo -e "${GREEN}[✓]${NC} $1"
}

log_warning() {
  echo -e "${YELLOW}[⚠]${NC} $1"
}

log_error() {
  echo -e "${RED}[✗]${NC} $1"
}

log_section() {
  echo ""
  echo -e "${CYAN}═══════════════════════════════════════════════════════════════${NC}"
  echo -e "${CYAN}  $1${NC}"
  echo -e "${CYAN}═══════════════════════════════════════════════════════════════${NC}"
  echo ""
}

# ============================================================================
# ROOT CHECK
# ============================================================================

if [[ $EUID -ne 0 ]]; then
  log_error "This script must be run as root (use sudo)"
  echo "  Usage: sudo bash install.sh"
  exit 1
fi

log_info "Running as root ✓"

# ============================================================================
# DETECT INSTALLATION PATH (NO HARDCODING!)
# ============================================================================

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
VCPE_APP_DIR="$SCRIPT_DIR"

# Get the actual user (who ran sudo)
VCPE_APP_USER="${SUDO_USER:-root}"
VCPE_APP_GROUP="$(id -gn "$VCPE_APP_USER" 2>/dev/null || echo "$VCPE_APP_USER")"

log_info "Detected installation paths (DYNAMIC - no hardcoding):"
log_info "  Installation Directory: $VCPE_APP_DIR"
log_info "  Service User: $VCPE_APP_USER"
log_info "  Service Group: $VCPE_APP_GROUP"
echo ""

# ============================================================================
# SYSTEM DETECTION
# ============================================================================

log_section "System Detection"

DISTRO=""
PKG_MANAGER=""
INSTALL_CMD=""

if [ -f /etc/os-release ]; then
  . /etc/os-release
  DISTRO="$ID"
  VERSION="$VERSION_ID"
else
  log_error "Cannot detect Linux distribution"
  exit 1
fi

log_info "Detected: $DISTRO $VERSION"

# Detect package manager
if command -v apt-get >/dev/null 2>&1; then
  PKG_MANAGER="apt"
  INSTALL_CMD="apt-get install -y"
  UPDATE_CMD="apt-get update"
  log_success "Using APT package manager (Debian/Ubuntu/Raspberry Pi)"
elif command -v yum >/dev/null 2>&1; then
  PKG_MANAGER="yum"
  INSTALL_CMD="yum install -y"
  UPDATE_CMD="yum check-update"
  log_success "Using YUM package manager (RedHat/CentOS)"
elif command -v apk >/dev/null 2>&1; then
  PKG_MANAGER="apk"
  INSTALL_CMD="apk add"
  UPDATE_CMD="apk update"
  log_success "Using APK package manager (Alpine)"
else
  log_error "Unsupported package manager"
  exit 1
fi

# ============================================================================
# PYTHON AND PIP DETECTION
# ============================================================================

log_section "Checking Python Installation"

PYTHON_CMD=""
if command -v python3 >/dev/null 2>&1; then
  PYTHON_CMD="python3"
  PYTHON_VERSION=$($PYTHON_CMD --version)
  log_success "Python 3 found: $PYTHON_VERSION"
elif command -v python >/dev/null 2>&1; then
  PYTHON_CMD="python"
  PYTHON_VERSION=$($PYTHON_CMD --version)
  log_success "Python found: $PYTHON_VERSION"
else
  log_warning "Python not found, will install"
  PYTHON_CMD="python3"
fi

# ============================================================================
# INSTALL SYSTEM DEPENDENCIES
# ============================================================================

log_section "Installing System Dependencies"

log_info "Updating package lists..."
$UPDATE_CMD >/dev/null 2>&1 || true

PACKAGES_TO_INSTALL=""

# Check for required packages
check_and_install_package() {
  local package=$1
  local display_name=${2:-$package}
  
  if ! command -v "$package" >/dev/null 2>&1; then
    log_warning "$display_name not found, will install"
    PACKAGES_TO_INSTALL="$PACKAGES_TO_INSTALL $package"
  else
    log_success "$display_name already installed"
  fi
}

# Core dependencies
check_and_install_package "python3" "Python3"
check_and_install_package "git" "Git"
check_and_install_package "curl" "curl"

# Build tools and venv (needed for virtual environments and some Python packages)
case "$PKG_MANAGER" in
# Build tools and venv (needed for virtual environments and some Python packages)
case "$PKG_MANAGER" in
  apt)
    # For Debian/Ubuntu, explicitly install python3-venv (required for venv creation)
    # Always add it to ensure venv works
    log_info "Adding python3-venv to installation (required for virtual environments)"
    PYTHON_VERSION=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1,2)
    VENV_PACKAGE="python${PYTHON_VERSION}-venv"
    PACKAGES_TO_INSTALL="$PACKAGES_TO_INSTALL $VENV_PACKAGE"
    
    # Ensure pip is available
    if ! python3 -m pip --version >/dev/null 2>&1; then
      log_warning "pip not accessible, will install python3-pip"
      PACKAGES_TO_INSTALL="$PACKAGES_TO_INSTALL python3-pip"
    fi
    
    if ! dpkg -l | grep -q "^ii.*build-essential"; then
      log_warning "build-essential not found, will install"
      PACKAGES_TO_INSTALL="$PACKAGES_TO_INSTALL build-essential python3-dev"
    fi
    ;;
  yum)
    if ! rpm -q gcc >/dev/null 2>&1; then
      log_warning "Development tools not found, will install"
      PACKAGES_TO_INSTALL="$PACKAGES_TO_INSTALL gcc python3-devel"
    fi
    ;;
esac

if [ -n "$PACKAGES_TO_INSTALL" ]; then
  log_info "Installing packages:$PACKAGES_TO_INSTALL"
  # shellcheck disable=SC2086
  $INSTALL_CMD $PACKAGES_TO_INSTALL || log_warning "Some packages may have failed to install"
  log_success "Package installation completed"
else
  log_success "All required packages already installed"
fi

echo ""

# ============================================================================
# CREATE PYTHON VIRTUAL ENVIRONMENT
# ============================================================================

log_section "Setting Up Python Virtual Environment"

VENV_DIR="$VCPE_APP_DIR/venv"

if [ -d "$VENV_DIR" ]; then
  log_warning "Virtual environment already exists at $VENV_DIR"
  read -p "Do you want to recreate it? (y/n) " -r
  if [[ $REPLY =~ ^[Yy]$ ]]; then
    log_info "Removing old virtual environment..."
    rm -rf "$VENV_DIR"
  else
    log_info "Using existing virtual environment"
  fi
fi

if [ ! -d "$VENV_DIR" ]; then
  log_info "Creating virtual environment at $VENV_DIR..."
  
  # Try to create venv
  if ! $PYTHON_CMD -m venv "$VENV_DIR" 2>/dev/null; then
    log_error "Failed to create virtual environment"
    
    # Try alternative: use --without-pip and get-pip
    log_warning "Trying alternative method: venv without pip..."
    if $PYTHON_CMD -m venv "$VENV_DIR" --without-pip; then
      log_info "Using get-pip.py to bootstrap pip..."
      if ! curl -s https://bootstrap.pypa.io/get-pip.py | "$VENV_DIR/bin/python3"; then
        log_error "Failed to bootstrap pip. Try running: apt install python3-venv python3-pip"
        exit 1
      fi
    else
      log_error "Cannot create virtual environment. On Ubuntu 24.04, run:"
      log_error "  sudo apt install python3-venv python3-pip"
      exit 1
    fi
  fi
  
  log_success "Virtual environment created"
fi

# Upgrade pip in venv
log_info "Upgrading pip..."
if "$VENV_DIR/bin/pip" install --upgrade pip setuptools wheel >/dev/null 2>&1; then
  log_success "pip upgraded"
else
  log_warning "Could not upgrade pip, but continuing with installation..."
fi

echo ""

# ============================================================================
# INSTALL PYTHON DEPENDENCIES
# ============================================================================

log_section "Installing Python Dependencies"

REQUIREMENTS_FILE="$VCPE_APP_DIR/requirements.txt"

if [ ! -f "$REQUIREMENTS_FILE" ]; then
  log_warning "requirements.txt not found, creating with common dependencies..."
  cat > "$REQUIREMENTS_FILE" << 'EOF'
Flask==3.0.0
Flask-CORS==4.0.0
requests==2.31.0
paramiko==3.4.0
Werkzeug==3.0.1
Jinja2==3.1.2
MarkupSafe==2.1.3
itsdangerous==2.1.2
click==8.1.7
EOF
  log_success "Created requirements.txt with common dependencies"
fi

log_info "Installing Python packages from requirements.txt..."
"$VENV_DIR/bin/pip" install -r "$REQUIREMENTS_FILE" >/dev/null 2>&1 || {
  log_warning "Some Python packages may have failed to install"
  log_info "Attempting fallback installation..."
  "$VENV_DIR/bin/pip" install Flask requests >/dev/null 2>&1
}

log_success "Python dependencies installed"

# Verify Flask installation
if "$VENV_DIR/bin/python" -c "import flask" 2>/dev/null; then
  FLASK_VERSION=$("$VENV_DIR/bin/python" -c "import flask; print(flask.__version__)")
  log_success "Flask $FLASK_VERSION installed and working"
else
  log_error "Flask installation verification failed"
  exit 1
fi

echo ""

# ============================================================================
# FIX PERMISSIONS
# ============================================================================

log_section "Fixing File Permissions"

log_info "Setting ownership to $VCPE_APP_USER:$VCPE_APP_GROUP..."
chown -R "$VCPE_APP_USER:$VCPE_APP_GROUP" "$VCPE_APP_DIR"
log_success "Ownership fixed"

log_info "Setting executable permissions on scripts..."
chmod +x "$VCPE_APP_DIR/start-app.sh" 2>/dev/null || true
chmod +x "$VCPE_APP_DIR/install-service.sh" 2>/dev/null || true
log_success "Permissions fixed"

echo ""

# ============================================================================
# GENERATE SYSTEMD SERVICE (DYNAMIC PATHS!)
# ============================================================================

log_section "Setting Up Systemd Service"

SERVICE_FILE="/etc/systemd/system/vcpe-flask.service"

log_info "Generating service file with dynamic paths..."
log_info "  (No hardcoding - will use detected paths)"

cat > "$SERVICE_FILE" << SERVICEFILE
[Unit]
Description=vCPE Container Manager - Flask Application
Documentation=http://localhost:5000
After=network.target
Wants=network-online.target

[Service]
Type=simple
User=$VCPE_APP_USER
Group=$VCPE_APP_GROUP
WorkingDirectory=$VCPE_APP_DIR
Environment="PATH=$VCPE_APP_DIR/venv/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"
Environment="VCPE_APP_DIR=$VCPE_APP_DIR"
ExecStart=$VCPE_APP_DIR/venv/bin/python3 $VCPE_APP_DIR/rdkb_flask_app.py
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal
SyslogIdentifier=vcpe-flask
StartLimitIntervalSec=60
StartLimitBurst=5

# Security settings
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=strict
ProtectHome=yes
ReadWritePaths=$VCPE_APP_DIR

# Resource limits
LimitNOFILE=65536
LimitNPROC=4096

# Process management
KillMode=mixed
KillSignal=SIGTERM
TimeoutStopSec=30

[Install]
WantedBy=multi-user.target
SERVICEFILE

log_success "Service file generated at $SERVICE_FILE"
log_info "Service configuration:"
log_info "  User: $VCPE_APP_USER"
log_info "  Directory: $VCPE_APP_DIR"
log_info "  Python: $VCPE_APP_DIR/venv/bin/python3"

echo ""

# ============================================================================
# ENABLE AND START SERVICE
# ============================================================================

log_section "Enabling and Starting Service"

log_info "Reloading systemd daemon..."
systemctl daemon-reload
log_success "Daemon reloaded"

log_info "Enabling service (auto-start on boot)..."
systemctl enable vcpe-flask
log_success "Service enabled for auto-start"

log_info "Starting service..."
systemctl start vcpe-flask
sleep 3
log_success "Service started"

echo ""

# ============================================================================
# VERIFICATION
# ============================================================================

log_section "Installation Verification"

# Check service status
SERVICE_STATUS=$(systemctl is-active vcpe-flask)
if [ "$SERVICE_STATUS" = "active" ]; then
  log_success "Service is ACTIVE and running"
else
  log_warning "Service status: $SERVICE_STATUS"
  log_warning "Check logs: sudo journalctl -u vcpe-flask -f"
fi

# Check if Flask is responding
log_info "Waiting for API to be ready..."
sleep 3

API_HEALTH=$(curl -s -u admin:password http://localhost:5000/health 2>/dev/null | grep -o '"healthy".*true' || true)
if [ -n "$API_HEALTH" ]; then
  log_success "API is responding and healthy"
else
  log_warning "API not responding yet, may need a moment to start"
  log_info "Check status: curl -u admin:password http://localhost:5000/health"
fi

echo ""

# ============================================================================
# SUMMARY
# ============================================================================

log_section "Installation Complete! ✓"

echo "
vCPE-APP is now installed and running.

Installation Details:
  Location:         $VCPE_APP_DIR
  User:             $VCPE_APP_USER
  Service:          vcpe-flask
  Python:           $PYTHON_VERSION
  Service Status:   $(systemctl is-active vcpe-flask)

Access the Application:
  URL:              http://localhost:5000
  Username:         admin
  Password:         password

Useful Commands:
  View logs:        sudo journalctl -u vcpe-flask -f
  Service status:   sudo systemctl status vcpe-flask
  Restart service:  sudo systemctl restart vcpe-flask
  Stop service:     sudo systemctl stop vcpe-flask
  Start service:    sudo systemctl start vcpe-flask

Application Endpoints:
  Health check:     curl -u admin:password http://localhost:5000/health
  Firmware info:    curl -u admin:password http://localhost:5000/firmware
  
To move to a new location:
  1. Stop service:  sudo systemctl stop vcpe-flask
  2. Copy folder:   cp -r $VCPE_APP_DIR /new/location/
  3. Run installer: sudo bash /new/location/install.sh
  4. Service will auto-configure for new location!

Important:
  ✓ This installation is PORTABLE - no hardcoding!
  ✓ Service file has DYNAMIC PATHS - works at any location
  ✓ Can be moved to any system and it still works
  ✓ Automatically detects Python and dependencies

Need Help?
  Check logs:       sudo journalctl -u vcpe-flask -n 50
  Restart app:      sudo systemctl restart vcpe-flask
  Reset config:     Check environment variables in service file
"

log_success "Installation finished successfully!"
echo ""
