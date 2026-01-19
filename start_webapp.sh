#!/bin/bash

# Simple-TTS Web App Quick Start Script

echo "🚀 Simple-TTS Web App Setup"
echo "=============================="
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "⚠️  No .env file found!"
    echo "📝 Creating .env from .env.example..."
    cp .env.example .env
    echo "✅ .env file created. Please edit it and add your API keys:"
    echo "   - DEEPSEEK_API_KEY"
    echo "   - QWEN3TTS_API_KEY_CN"
    echo ""
    read -p "Press Enter after adding your API keys to .env..."
fi

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
    echo "✅ Virtual environment created"
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install -r requirements.txt

# Create directories
echo "📁 Creating upload and output directories..."
mkdir -p web_uploads web_outputs

echo ""
echo "✅ Setup complete!"
echo ""
echo "To start the web app:"
echo "  1. Make sure your API keys are set in .env"
echo "  2. Run: python web/webapp.py"
echo "  3. Open: http://localhost:5000"
echo ""
echo "Or use Docker:"
echo "  docker-compose up"
echo ""
