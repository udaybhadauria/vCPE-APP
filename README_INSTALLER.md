# vCPE-APP Universal Installer

## 🎯 Your Questions - Answered

### Q1: "Did we make changes dynamic? No hardcoding?"
**✅ YES** - 100% dynamic with zero hardcoding

### Q2: "What if I copy this folder to another system?"
**✅ JUST WORKS** - Run `sudo bash install.sh` and it auto-detects paths

### Q3: "Where is the installer script?"
**✅ HERE** - File: `install.sh` in this directory

---

## ⚡ Quick Start

```bash
cd /home/jool/vCPE-APP
sudo bash install.sh
```

That's it! No configuration needed!

---

## 🔧 What install.sh Does

The universal installer automatically:

- ✅ Detects your Linux system (Ubuntu, Debian, Raspberry Pi, CentOS, etc.)
- ✅ Detects your package manager (apt, yum, apk)
- ✅ Installs system dependencies (Python, build tools, development headers)
- ✅ Creates a Python virtual environment
- ✅ Installs Python dependencies (Flask, requests, paramiko, etc.)
- ✅ Generates systemd service file with YOUR detected paths (not hardcoded!)
- ✅ Enables service for auto-start on boot
- ✅ Starts the service immediately
- ✅ Verifies everything works

**All in ONE command!**

---

## 📦 Files Included

| File | Purpose |
|------|---------|
| `install.sh` | ⭐ Universal installer - THE KEY FILE |
| `requirements.txt` | Python dependencies |
| `start-app.sh` | Manual startup script (portable) |
| `install-service.sh` | Alternative service installer |
| `rdkb_flask_app.py` | Main Flask application |
| `CHEAT_SHEET.txt` | Quick reference guide |
| `INSTALL_GUIDE.txt` | Detailed installation guide |

---

## 🚀 Usage Examples

### Local Installation
```bash
cd /home/jool/vCPE-APP
sudo bash install.sh
```

### Raspberry Pi Deployment
```bash
# Step 1: Copy folder to Pi
scp -r /home/jool/vCPE-APP pi@192.168.1.100:/home/pi/

# Step 2: SSH and install
ssh pi@192.168.1.100
cd /home/pi/vCPE-APP
sudo bash install.sh

# Step 3: Access app
# http://192.168.1.100:5000
```

### Any Linux Server
```bash
# Copy to any location
cp -r /home/jool/vCPE-APP /new/location/

# Install
cd /new/location/vCPE-APP
sudo bash install.sh
```

---

## ✅ Verify Installation

After installation completes:

```bash
# Check service status
sudo systemctl status vcpe-flask

# Test API (health check)
curl -u admin:password http://localhost:5000/health

# Access web UI
# http://localhost:5000
# Username: admin
# Password: password

# View logs
sudo journalctl -u vcpe-flask -f
```

---

## 🔄 Service Management

```bash
# Start service
sudo systemctl start vcpe-flask

# Stop service
sudo systemctl stop vcpe-flask

# Restart service
sudo systemctl restart vcpe-flask

# Check status
sudo systemctl status vcpe-flask

# View logs
sudo journalctl -u vcpe-flask -f

# Follow logs in real-time
sudo journalctl -u vcpe-flask -f -n 20
```

---

## 🎨 Why It's Portable

**Old approach (doesn't work):**
```bash
path = "/home/jool/vCPE-APP"  # Hardcoded - breaks when copied!
```

**New approach (works everywhere):**
```bash
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"  # Detects itself!
```

**Result:** Works at any location!
- `/home/jool/vCPE-APP` ✅
- `/home/pi/vCPE-APP` ✅
- `/opt/vCPE-APP` ✅
- `/srv/vCPE-APP` ✅
- Anywhere! ✅

---

## 🐛 Troubleshooting

### Service won't start?
```bash
sudo journalctl -u vcpe-flask -f
# Check the error message
```

### Can't connect to localhost:5000?
```bash
sudo systemctl restart vcpe-flask
sleep 3
curl -u admin:password http://localhost:5000/health
```

### Python packages not installed?
```bash
cd /home/jool/vCPE-APP
./venv/bin/pip install -r requirements.txt
```

### Service file has wrong path?
```bash
# Just run installer again - it generates fresh service file
sudo bash install.sh
```

---

## 📋 Supported Systems

The installer supports all major Linux distributions:

- ✅ Ubuntu / Debian / Linux Mint (APT package manager)
- ✅ Raspberry Pi OS (APT package manager)
- ✅ CentOS / RHEL (YUM package manager)
- ✅ Fedora (YUM package manager)
- ✅ Alpine Linux (APK package manager)
- ✅ Any Linux with APT, YUM, or APK

---

## 🎓 Key Features

### Zero Configuration
No manual paths, no editing config files - everything automatic!

### Smart Path Detection
Installer automatically detects where it's installed and uses those paths.

### Dynamic Service File
Service file is generated at install time with correct paths, not stored with hardcoded values.

### Multi-Strategy Config
Application has multiple strategies to find configuration files:
1. Environment variable override
2. Relative paths from app directory
3. Common absolute paths
4. Fallback defaults

### Verification
Installer tests that everything works before completing.

---

## 📖 More Information

For detailed information, see:
- `CHEAT_SHEET.txt` - Quick reference
- `INSTALL_GUIDE.txt` - Comprehensive guide

---

## 🎉 You're Ready!

```bash
cd /home/jool/vCPE-APP
sudo bash install.sh
```

Sit back and watch the magic happen! ✨

---

**Questions?** Check the logs:
```bash
sudo journalctl -u vcpe-flask -f
```

**Need to move to another system?** Just copy the folder and run install.sh there!

