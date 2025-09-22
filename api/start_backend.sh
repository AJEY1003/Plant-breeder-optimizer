#!/bin/bash

# Plant Breeding API Startup Script

echo "🌱 Starting Plant Breeding Recommendations API..."

# Check if Python is installed
if ! command -v python &> /dev/null; then
    echo "❌ Python is not installed. Please install Python 3.8+ first."
    exit 1
fi

# Check Python version
PYTHON_VERSION=$(python -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
echo "✅ Python $PYTHON_VERSION detected"

# Create virtual environment if it doesn't exist
if [ ! -d ".venv" ]; then
    echo "📦 Creating virtual environment..."
    python -m venv .venv
    echo "✅ Virtual environment created"
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
    source .venv/Scripts/activate
else
    source .venv/bin/activate
fi

# Install/update dependencies
echo "📦 Installing dependencies..."
pip install -q fastapi uvicorn pandas numpy scikit-learn pydantic python-multipart pathlib

# Check if main.py exists
if [ ! -f "main.py" ]; then
    echo "❌ main.py not found. Make sure you're in the api directory."
    exit 1
fi

echo ""
echo "🚀 Starting API server..."
echo "   API will be available at: http://localhost:8000"
echo "   API Documentation at: http://localhost:8000/docs"
echo "   Health check at: http://localhost:8000/health"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

# Start the server
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000