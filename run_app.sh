#!/bin/bash

echo "🚀 Starting BJCP Study App..."
echo

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    if ! command -v python &> /dev/null; then
        echo "❌ Error: Python is not installed"
        echo "Please install Python 3.7 or higher"
        echo "On Ubuntu/Debian: sudo apt-get install python3"
        echo "On macOS: brew install python3"
        exit 1
    else
        PYTHON_CMD="python"
    fi
else
    PYTHON_CMD="python3"
fi

# Check Python version
PYTHON_VERSION=$($PYTHON_CMD --version 2>&1 | awk '{print $2}')
echo "✅ Found Python: $PYTHON_VERSION"

# Check if styles.json exists
if [ ! -f "styles.json" ]; then
    echo "❌ Error: styles.json not found"
    echo "Please ensure styles.json is in the same directory as this script"
    exit 1
fi

echo "✅ Found styles.json"

# Make the script executable
chmod +x run_app.py

# Run the launcher script
echo "🚀 Running launcher script..."
$PYTHON_CMD run_app.py 