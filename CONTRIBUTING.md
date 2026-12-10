# Contributing to vCPE-APP

This document explains how to maintain and update vCPE-APP going forward.

## Development Workflow

### 1. Local Development

```bash
# Navigate to your local repository
cd /home/jool/vCPE-APP

# Make changes to files
# Edit rdkb_flask_app.py, start-app.sh, etc.
```

### 2. Test Locally

```bash
# Remove old installation if testing changes
sudo systemctl stop vcpe-flask
sudo rm -rf /etc/systemd/system/vcpe-flask.service
sudo systemctl daemon-reload

# Test the installer
cd /home/jool/vCPE-APP
sudo bash install.sh

# Verify it works
curl -u admin:password http://localhost:5000/health
```

### 3. Commit Changes

```bash
cd /home/jool/vCPE-APP
git add .
git commit -m "Describe your changes here"
git push origin main
```

### 4. Deploy to Other Systems

```bash
# Option A: SSH into remote system
ssh user@remote-system
git clone https://github.com/udaybhadauria/vCPE-APP.git /path/to/vCPE-APP
cd /path/to/vCPE-APP
sudo bash install.sh

# Option B: Copy existing folder
scp -r /home/jool/vCPE-APP user@remote-system:/path/
ssh user@remote-system
cd /path/to/vCPE-APP
sudo bash install.sh
```

## File Organization

```
vCPE-APP/
├── install.sh                 # Universal installer (DO NOT MODIFY PATH LOGIC)
├── start-app.sh              # Startup script (uses dynamic paths)
├── requirements.txt          # Python dependencies
├── rdkb_flask_app.py         # Main Flask application
├── index.html                # Web UI
├── verify_api.py             # API test script
├── client_example.py         # Example API client
├── vcpe-flask.service        # Systemd service template
├── README.md                 # Project overview
├── DEPLOYMENT.md             # Deployment guide
├── INSTALL_GUIDE.txt         # Installation details
├── CHEAT_SHEET.txt           # Quick reference
├── 00_READ_ME_FIRST.txt      # First-time user guide
├── README_INSTALLER.md       # Installer documentation
├── .gitignore                # Git ignore rules
└── CONTRIBUTING.md           # This file
```

## Important Guidelines

### ✅ DO:

- **Use dynamic paths** - Never hardcode `/home/jool/` or any absolute paths
- **Use $(cd "$(dirname "$0")" && pwd)** - For detecting script location
- **Test on multiple systems** - Ubuntu, Debian, Raspberry Pi, CentOS
- **Update documentation** - If you change behavior
- **Create .gitignore entries** - For temporary files
- **Keep installer portable** - Installer must work at ANY path

### ❌ DON'T:

- **Hardcode paths** - Don't use `/home/jool/vCPE-APP`
- **Assume package manager** - Don't assume apt; handle yum and apk too
- **Store service files** - Generate them dynamically in install.sh
- **Break backward compatibility** - Unless absolutely necessary
- **Add binary files** - Use .gitignore for large files
- **Commit passwords** - Use environment variables instead

## Common Changes

### Adding a Python Dependency

1. Add to `requirements.txt`
   ```
   new-package==1.0.0
   ```

2. Test locally
   ```bash
   cd /home/jool/vCPE-APP
   ./venv/bin/pip install -r requirements.txt
   ```

3. Commit and push
   ```bash
   git add requirements.txt
   git commit -m "Add new-package dependency"
   git push origin main
   ```

4. On other systems, the installer will install it automatically

### Modifying Application Code

1. Edit `rdkb_flask_app.py`

2. Test locally
   ```bash
   cd /home/jool/vCPE-APP
   source venv/bin/activate
   python rdkb_flask_app.py
   ```

3. Test with installer
   ```bash
   sudo bash install.sh
   curl -u admin:password http://localhost:5000/health
   ```

4. Commit and push
   ```bash
   git add rdkb_flask_app.py
   git commit -m "Describe your changes"
   git push origin main
   ```

### Updating Documentation

1. Edit the relevant .md or .txt file

2. Commit and push
   ```bash
   git add README.md
   git commit -m "Update documentation"
   git push origin main
   ```

## Testing Checklist

Before pushing changes:

- [ ] Code works locally
- [ ] Installer runs successfully
- [ ] Service starts and runs
- [ ] API responds to health check
- [ ] Documentation is updated
- [ ] No hardcoded paths in changes
- [ ] Tested on multiple systems (if possible)
- [ ] Commit message is clear

## Installer Maintenance

The `install.sh` script is critical. When updating it:

1. **Test extensively** - Run on different systems
2. **Maintain path detection** - Don't break SCRIPT_DIR detection
3. **Keep package detection** - Support apt, yum, apk
4. **Document changes** - Add comments for complex logic
5. **Test edge cases** - Different Python versions, missing packages, etc.

## Branching Strategy

For simple changes:
```bash
# Just commit to main
git commit -m "..."
git push origin main
```

For major changes:
```bash
# Create feature branch
git checkout -b feature/your-feature
# Make changes
git commit -m "..."
git push origin feature/your-feature

# When ready, create Pull Request on GitHub
# After review, merge to main
```

## Release Checklist

Before major releases:

- [ ] All tests passing
- [ ] Documentation updated
- [ ] README.md reflects changes
- [ ] DEPLOYMENT.md has new procedures (if any)
- [ ] Commit message explains all changes
- [ ] Tested on Ubuntu, Debian, Raspberry Pi, CentOS
- [ ] Version tag created (if applicable)

```bash
# Create a release tag
git tag -a v1.0.0 -m "Release version 1.0.0"
git push origin v1.0.0
```

## Troubleshooting During Development

### "Permission denied" on install.sh

```bash
chmod +x /home/jool/vCPE-APP/install.sh
```

### Python import errors

```bash
cd /home/jool/vCPE-APP
./venv/bin/pip install -r requirements.txt
```

### Service file issues

The service file is generated by install.sh, not stored in git. If service fails:

```bash
# Check generated service file
sudo cat /etc/systemd/system/vcpe-flask.service

# Service should reference your actual installation path
# If it has hardcoded paths, run install.sh again
sudo bash /path/to/vCPE-APP/install.sh
```

### Git conflicts

If you have local changes and need to pull updates:

```bash
# Save local changes
git stash

# Pull updates
git pull origin main

# Restore local changes
git stash pop

# Fix conflicts and commit
git add .
git commit -m "Resolve merge conflicts"
git push origin main
```

## Questions or Issues?

1. Check DEPLOYMENT.md for setup issues
2. Check README.md for usage questions
3. Check INSTALL_GUIDE.txt for installation help
4. Create GitHub issue for bugs
5. Create GitHub discussion for questions

---

Happy coding! 🎉
