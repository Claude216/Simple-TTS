#!/bin/bash

# Simple-TTS Streamlit App Quick Start

echo "🎧 Simple-TTS Streamlit App"
echo "============================="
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

# Check if streamlit is installed
if ! python -c "import streamlit" 2>/dev/null; then
    echo "📦 Streamlit not found. Installing..."
    pip install streamlit
fi

# Create output directory
mkdir -p streamlit_outputs

echo ""
echo "🚀 Starting Streamlit app..."
echo "📍 URL: http://localhost:8501"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

# Start streamlit
streamlit run web/streamlit_app.py
