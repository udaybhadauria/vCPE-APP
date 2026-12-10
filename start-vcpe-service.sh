#!/bin/bash
# Wrapper script for systemd service execution
# This ensures the Flask app starts correctly with proper environment

set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

# Activate virtual environment and run the app
source venv/bin/activate
exec python3 rdkb_flask_app.py
