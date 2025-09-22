# Plant Breeding API Startup Script for Windows

Write-Host "🌱 Starting Plant Breeding Recommendations API..." -ForegroundColor Green

# Check if Python is installed
try {
    $pythonVersion = python --version 2>$null
    Write-Host "✅ $pythonVersion detected" -ForegroundColor Green
} catch {
    Write-Host "❌ Python is not installed. Please install Python 3.8+ first." -ForegroundColor Red
    exit 1
}

# Create virtual environment if it doesn't exist
if (!(Test-Path ".venv")) {
    Write-Host "📦 Creating virtual environment..." -ForegroundColor Yellow
    python -m venv .venv
    Write-Host "✅ Virtual environment created" -ForegroundColor Green
}

# Activate virtual environment
Write-Host "🔧 Activating virtual environment..." -ForegroundColor Yellow
& .venv\Scripts\Activate.ps1

# Install/update dependencies
Write-Host "📦 Installing dependencies..." -ForegroundColor Yellow
pip install -q fastapi uvicorn pandas numpy scikit-learn pydantic python-multipart pathlib

# Check if main.py exists
if (!(Test-Path "main.py")) {
    Write-Host "❌ main.py not found. Make sure you're in the api directory." -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "🚀 Starting API server..." -ForegroundColor Green
Write-Host "   API will be available at: http://localhost:8000" -ForegroundColor Cyan
Write-Host "   API Documentation at: http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host "   Health check at: http://localhost:8000/health" -ForegroundColor Cyan
Write-Host ""
Write-Host "Press Ctrl+C to stop the server" -ForegroundColor Yellow
Write-Host ""

# Start the server
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000