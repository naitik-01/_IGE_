#!/usr/bin/env bash
set -e

echo "======================================================="
echo "         AI IMAGE STUDIO — CPU-FIRST LAUNCHER"
echo "======================================================="
echo ""

# Navigate to script directory
cd "$(dirname "$0")"

# Check Python 3
if ! command -v python3 &> /dev/null; then
    echo "[ERROR] python3 could not be found. Please install Python 3.10+."
    exit 1
fi

# Create virtual environment if missing
if [ ! -d ".venv" ]; then
    echo "[INFO] Creating Python virtual environment (.venv)..."
    python3 -m venv .venv
fi

# Activate virtual environment
source .venv/bin/activate

# Install requirements
echo "[INFO] Checking dependencies..."
pip install --upgrade pip
pip install -r requirements.txt --extra-index-url https://download.pytorch.org/whl/cpu

# Function to open browser cross-platform
open_browser() {
    sleep 3
    if command -v xdg-open &> /dev/null; then
        xdg-open "http://localhost:8000"
    elif command -v open &> /dev/null; then
        open "http://localhost:8000"
    fi
}

open_browser &

echo ""
echo "======================================================="
echo "[SUCCESS] Server starting at http://localhost:8000"
echo "First launch will download open-source model (~1.2 GB)."
echo "Press Ctrl+C to stop the application."
echo "======================================================="
echo ""

python3 -m uvicorn app:app --host 0.0.0.0 --port 8000
