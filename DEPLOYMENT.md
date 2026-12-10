# Deployment Guide

This guide shows how to deploy vCPE-APP to any Linux system using the universal installer.

## Table of Contents

1. [Quick Start](#quick-start)
2. [Local Installation](#local-installation)
3. [Remote Deployment](#remote-deployment)
4. [Platform-Specific Instructions](#platform-specific-instructions)
5. [Troubleshooting](#troubleshooting)
6. [Verification](#verification)

## Quick Start

```bash
git clone https://github.com/udaybhadauria/vCPE-APP.git
cd vCPE-APP
sudo bash install.sh
```

Access: http://localhost:5000 (admin / password)

## Local Installation

### On Ubuntu / Debian

```bash
# Clone repo
git clone https://github.com/udaybhadauria/vCPE-APP.git
cd vCPE-APP

# Run installer
sudo bash install.sh

# Verify
curl -u admin:password http://localhost:5000/health
```

### On Raspberry Pi

```bash
# Clone repo
git clone https://github.com/udaybhadauria/vCPE-APP.git
cd vCPE-APP

# Run installer (same command!)
sudo bash install.sh

# Verify
curl -u admin:password http://localhost:5000/health
```

### On CentOS / RHEL

```bash
# Clone repo
git clone https://github.com/udaybhadauria/vCPE-APP.git
cd vCPE-APP

# Run installer (same command!)
sudo bash install.sh

# Verify
curl -u admin:password http://localhost:5000/health
```

## Remote Deployment

### Method 1: SSH + Git Clone (Recommended)

Best for production deployments:

```bash
# 1. SSH into remote system
ssh user@remote-host

# 2. Clone repo
git clone https://github.com/udaybhadauria/vCPE-APP.git /opt/vCPE-APP
cd /opt/vCPE-APP

# 3. Install
sudo bash install.sh

# 4. Verify
curl -u admin:password http://localhost:5000/health
```

### Method 2: SCP + Install (Alternative)

```bash
# 1. On your local system
git clone https://github.com/udaybhadauria/vCPE-APP.git

# 2. Copy to remote
scp -r vCPE-APP user@remote-host:/home/user/

# 3. SSH into remote
ssh user@remote-host
cd vCPE-APP

# 4. Install
sudo bash install.sh
```

## Platform-Specific Instructions

### Raspberry Pi OS Deployment

**On Raspberry Pi:**

```bash
# Option A: Direct clone and install
git clone https://github.com/udaybhadauria/vCPE-APP.git /home/pi/vCPE-APP
cd /home/pi/vCPE-APP
sudo bash install.sh

# Option B: From your computer
scp -r vCPE-APP pi@raspberrypi.local:/home/pi/
ssh pi@raspberrypi.local
cd /home/pi/vCPE-APP
sudo bash install.sh
```

**Access from other computers:**
- Get Pi's IP: `hostname -I` (on Pi)
- Access: `http://<pi-ip>:5000`

### Multiple System Deployment

Deploy to multiple systems:

```bash
# System 1 (Raspberry Pi)
ssh pi@pi1.local
git clone https://github.com/udaybhadauria/vCPE-APP.git /home/pi/vCPE-APP
cd /home/pi/vCPE-APP
sudo bash install.sh

# System 2 (Server)
ssh admin@server1.example.com
git clone https://github.com/udaybhadauria/vCPE-APP.git /opt/vCPE-APP
cd /opt/vCPE-APP
sudo bash install.sh

# System 3 (Another Pi)
ssh pi@pi2.local
git clone https://github.com/udaybhadauria/vCPE-APP.git /home/pi/vCPE-APP
cd /home/pi/vCPE-APP
sudo bash install.sh
```

All systems run independently with zero configuration!

## Troubleshooting

### "Permission denied" during install

```bash
# Make sure you use sudo
sudo bash install.sh
```

### "Command not found: python3"

The installer handles this automatically for most systems. If you get this error:

```bash
# Install Python manually
sudo apt-get update
sudo apt-get install -y python3 python3-dev python3-venv

# Then run installer
sudo bash install.sh
```

### "Service won't start"

```bash
# Check logs
sudo journalctl -u vcpe-flask -f

# Restart
sudo systemctl restart vcpe-flask

# Check status
sudo systemctl status vcpe-flask
```

### "Can't connect to localhost:5000"

```bash
# Check if service is running
sudo systemctl status vcpe-flask

# Check logs
sudo journalctl -u vcpe-flask -f

# Restart service
sudo systemctl restart vcpe-flask
sleep 2

# Try again
curl -u admin:password http://localhost:5000/health
```

### "Permission denied when accessing /home/..."

If you get permission errors, the installer may need to run with proper user context:

```bash
# Check who is running the service
sudo systemctl cat vcpe-flask | grep User

# Run installer as that user
sudo bash install.sh
```

## Verification

### Quick Health Check

```bash
# Check service status
sudo systemctl status vcpe-flask

# Should show: active (running)
```

### API Tests

```bash
# Health check
curl -u admin:password http://localhost:5000/health

# Get firmware info
curl -u admin:password http://localhost:5000/firmware

# Should return JSON responses
```

### Web UI Access

```bash
# From local system
firefox http://localhost:5000

# From remote system
firefox http://<hostname>:5000
```

Default credentials: `admin` / `password`

### Log Verification

```bash
# View recent logs
sudo journalctl -u vcpe-flask -n 20

# Follow logs in real-time
sudo journalctl -u vcpe-flask -f

# View full log file
sudo tail -100 /var/log/syslog | grep vcpe-flask
```

## Post-Installation

### Auto-Start Verification

Verify service auto-starts on boot:

```bash
# Should show "enabled"
sudo systemctl is-enabled vcpe-flask

# If not, enable it
sudo systemctl enable vcpe-flask
```

### Firewall Configuration (if needed)

If you need external access:

```bash
# Ubuntu/Debian
sudo ufw allow 5000/tcp

# CentOS/RHEL
sudo firewall-cmd --permanent --add-port=5000/tcp
sudo firewall-cmd --reload

# Check firewall status
sudo ufw status  # or firewall-cmd --list-ports
```

### HTTPS Setup (Optional)

For production, consider using HTTPS with reverse proxy (nginx/Apache):

```bash
# Install nginx
sudo apt-get install -y nginx

# Configure reverse proxy (edit /etc/nginx/sites-available/default)
# This is beyond scope of this guide - refer to nginx documentation
```

## Updating Application

To update to latest version:

```bash
cd /path/to/vCPE-APP
git pull origin main

# If dependencies changed
./venv/bin/pip install -r requirements.txt

# Restart service
sudo systemctl restart vcpe-flask
```

## Uninstallation

To completely remove:

```bash
# Stop service
sudo systemctl stop vcpe-flask

# Disable from auto-start
sudo systemctl disable vcpe-flask

# Remove service file
sudo rm /etc/systemd/system/vcpe-flask.service

# Reload systemd
sudo systemctl daemon-reload

# Remove application folder
sudo rm -rf /path/to/vCPE-APP
```

## Support

For issues or questions, please refer to:
- README.md - Overview
- CHEAT_SHEET.txt - Quick commands
- INSTALL_GUIDE.txt - Detailed installation
- GitHub Issues - Report bugs

---

**Ready to deploy!** 🎉
