# vCPE-APP - Portable Container Management Flask Application

A completely portable Flask-based vCPE (virtual Customer Premises Equipment) container management application that works on any Linux system without hardcoded paths.

## 🎯 Key Features

✅ **100% Portable** - Zero hardcoded paths, works anywhere
✅ **Universal Installer** - Auto-detects system, installs everything
✅ **Multi-Platform** - Ubuntu, Debian, Raspberry Pi, CentOS, Alpine, etc.
✅ **Systemd Integration** - Auto-start on boot
✅ **Easy Deployment** - Clone repo, run install.sh, done!
✅ **Well Documented** - Multiple guides included

## 📋 Supported Systems

- Ubuntu / Debian / Linux Mint
- Raspberry Pi OS
- CentOS / RHEL
- Fedora
- Alpine Linux
- Any Linux with APT, YUM, or APK

## 🚀 Quick Start

### Local Installation (2 commands)

```bash
git clone https://github.com/udaybhadauria/vCPE-APP.git
cd vCPE-APP
sudo bash install.sh
```

Access at: http://localhost:5000
- Username: `admin`
- Password: `password`

### Deploy to Another System (Raspberry Pi example)

```bash
# On your current system
git clone https://github.com/udaybhadauria/vCPE-APP.git
cd vCPE-APP

# Copy to Raspberry Pi
scp -r . pi@192.168.1.100:/home/pi/vCPE-APP

# SSH into Pi
ssh pi@192.168.1.100
cd /home/pi/vCPE-APP

# Install (auto-detects paths)
sudo bash install.sh
```

Access at: http://192.168.1.100:5000

**Works at any path!** Copy to `/home/pi/`, `/opt/`, `/root/`, anywhere!

## 📦 What's Included

| File | Purpose |
|------|---------|
| `install.sh` | ⭐ Universal installer - detects system & paths, installs everything |
| `requirements.txt` | Python dependencies (Flask, requests, paramiko, etc.) |
| `start-app.sh` | Manual startup script (portable, uses dynamic paths) |
| `rdkb_flask_app.py` | Main Flask application |
| `index.html` | Web UI |
| `verify_api.py` | API verification script |
| `client_example.py` | Example API client |
| `vcpe-flask.service` | Systemd service template |
| `README_INSTALLER.md` | Full installer documentation |
| `CHEAT_SHEET.txt` | Quick command reference |
| `INSTALL_GUIDE.txt` | Detailed installation guide |

## 🔧 What install.sh Does

The universal installer automatically:

1. **Detects your system** - Identifies Linux distribution
2. **Detects package manager** - Uses apt, yum, or apk
3. **Installs system packages** - Python, build tools, development headers
4. **Creates Python environment** - Virtual environment for isolation
5. **Installs dependencies** - From requirements.txt
6. **Generates service file** - With YOUR paths (detected, not hardcoded!)
7. **Enables auto-start** - Service starts on boot
8. **Starts service** - Application runs immediately
9. **Verifies** - Tests that everything works

**All in ONE command!**

## 📝 Usage

### Install Locally

```bash
sudo bash install.sh
```

### Check Status

```bash
sudo systemctl status vcpe-flask
```

### View Logs

```bash
sudo journalctl -u vcpe-flask -f
```

### Test API

```bash
curl -u admin:password http://localhost:5000/health
curl -u admin:password http://localhost:5000/firmware
```

### Manual Startup (for development)

```bash
# Activate virtual environment
source venv/bin/activate

# Run app
python rdkb_flask_app.py
```

### Service Management

```bash
# Restart
sudo systemctl restart vcpe-flask

# Stop
sudo systemctl stop vcpe-flask

# Start
sudo systemctl start vcpe-flask

# Disable auto-start (if needed)
sudo systemctl disable vcpe-flask
```

## 🎨 Why It's Portable

**Traditional approach (doesn't work):**
```bash
path = "/home/jool/vCPE-APP"  # Hardcoded - breaks when copied!
```

**Our approach (works everywhere):**
```bash
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"  # Finds itself!
```

The installer detects where it's installed and uses that path everywhere!

**Works at:**
- `/home/jool/vCPE-APP` ✅
- `/home/pi/vCPE-APP` ✅
- `/opt/vCPE-APP` ✅
- `/srv/vCPE-APP` ✅
- Anywhere! ✅

## 🔍 Troubleshooting

### Service won't start?

```bash
sudo journalctl -u vcpe-flask -f
# Check the error messages
```

### Can't connect to localhost:5000?

```bash
sudo systemctl restart vcpe-flask
sleep 3
curl -u admin:password http://localhost:5000/health
```

### Python packages not installed?

```bash
cd /path/to/vCPE-APP
./venv/bin/pip install -r requirements.txt
```

### Service file has wrong path?

```bash
# Just run installer again - it generates a fresh service file
sudo bash install.sh
```

## 📚 Documentation

- **00_READ_ME_FIRST.txt** - Quick start guide
- **CHEAT_SHEET.txt** - Quick command reference
- **INSTALL_GUIDE.txt** - Detailed installation guide
- **README_INSTALLER.md** - Complete installer documentation

## 🛠 How It's Different

### Before (Hardcoded, Not Portable)
❌ Paths hardcoded with `/home/jool/`
❌ Couldn't deploy to other systems
❌ Manual setup required
❌ Service file had hardcoded paths

### After (Dynamic, Fully Portable)
✅ Zero hardcoded paths
✅ Works at any installation location
✅ Automatic setup with one command
✅ Service file generated with correct paths
✅ Ready to deploy to any Linux system

## 🚀 Deployment Workflow

**Step 1: Clone repo**
```bash
git clone https://github.com/udaybhadauria/vCPE-APP.git
cd vCPE-APP
```

**Step 2: Install locally**
```bash
sudo bash install.sh
# App running at http://localhost:5000
```

**Step 3: When ready, deploy elsewhere**
```bash
git clone https://github.com/udaybhadauria/vCPE-APP.git /path/to/vCPE-APP
cd /path/to/vCPE-APP
sudo bash install.sh
# App running at http://newhost:5000
```

**That's it! No configuration, no path changes!**

## 🔐 Configuration

The application looks for configuration files in this order:
1. Environment variable `VCPE_META_RDK_PATH` (full path)
2. Environment variable `VCPE_META_RDK_DIR` (directory path)
3. Relative paths from app directory
4. Common absolute paths (/root/, /opt/, etc.)
5. Defaults

You can set environment variables before starting:
```bash
export VCPE_META_RDK_PATH=/path/to/config/file
sudo bash install.sh
```

## 📋 Requirements

- Linux OS (Ubuntu, Debian, Raspberry Pi, CentOS, Alpine, etc.)
- Python 3.6+
- Sudo access (for installation)
- Internet connection (to download packages)

## 🤝 Future Development

When you need to update the application:

1. **Make changes locally**
   ```bash
   cd /home/jool/vCPE-APP
   # Make your changes
   ```

2. **Test locally**
   ```bash
   sudo bash install.sh
   curl -u admin:password http://localhost:5000/health
   ```

3. **Commit to GitHub**
   ```bash
   git add .
   git commit -m "Your changes"
   git push origin main
   ```

4. **Deploy to any system**
   ```bash
   git clone https://github.com/udaybhadauria/vCPE-APP.git /new/location/
   cd /new/location/
   sudo bash install.sh
   ```

## 📄 License

[Add your license here]

## 👨‍💻 Author

[Your name/organization]

## 📧 Support

For issues, feature requests, or questions, please open an issue on GitHub.

---

**Ready to deploy!** Clone, run install.sh, done! 🎉
