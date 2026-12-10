#!/bin/bash

# vCPE Flask App Startup Script
# Usage: ./start-app.sh
# Or: bash start-app.sh
# Or to run in background: nohup bash start-app.sh > flask.log 2>&1 &

echo "╔════════════════════════════════════════════════════════════════════════════╗"
echo "║          Starting vCPE Container Manager Flask Application                 ║"
echo "╚════════════════════════════════════════════════════════════════════════════╝"
echo ""

# Navigate to app directory
cd /home/jool/vCPE-APP

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "⚠️  Virtual environment not found. Creating one..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "✓ Activating virtual environment..."
source venv/bin/activate

# Check if requirements are installed
echo "✓ Checking dependencies..."
python3 -c "import flask" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "⚠️  Installing dependencies..."
    pip install -r requirements.txt
fi

echo ""
echo "✓ Starting Flask application..."
echo ""
echo "════════════════════════════════════════════════════════════════════════════"
echo ""

# Start Flask app
python3 rdkb_flask_app.py

# Keep shell open if running interactively
# If run with nohup, this will be ignored anyway
