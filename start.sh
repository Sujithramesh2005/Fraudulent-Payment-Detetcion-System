#!/bin/bash

echo "======================================"
echo "Starting Fraud Detection API"
echo "======================================"
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Error: Virtual environment not found."
    echo "Please run ./install.sh first."
    exit 1
fi

# Check if models exist
if [ ! -d "models" ]; then
    echo "Error: Model files not found."
    echo "Please run ./install.sh first to train the model."
    exit 1
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Start the application
echo "Starting Flask application..."
echo ""
echo "The application will be available at:"
echo "  http://localhost:5000"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

python app.py
