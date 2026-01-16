#!/bin/bash

# Quick Start Script for Simple-TTS Pipeline

echo "================================================"
echo "Simple-TTS Pipeline - Quick Start"
echo "================================================"

# Check if in demo directory
if [ ! -f "config.json" ]; then
    echo "Error: Please run this script from the demo/ directory"
    exit 1
fi

# Step 1: Install dependencies
echo ""
echo "Step 1: Installing Python dependencies..."
pip install docx2python openai requests python-dotenv lameenc

echo ""
echo "✓ All Python dependencies installed (no system dependencies required!)"

# Step 2: Setup .env file
echo ""
echo "Step 2: Setting up .env file..."
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "✓ Created .env file from template"
    echo ""
    echo "⚠️  IMPORTANT: Edit .env and add your API keys:"
    echo "   - DEEPSEEK_API_KEY (from https://platform.deepseek.com/)"
    echo "   - DASHSCOPE_API_KEY (from https://dashscope.aliyun.com/)"
    echo ""
    echo "After adding your API keys, run this script again."
    exit 0
else
    echo "✓ .env file exists"
fi

# Step 3: Test setup
echo ""
echo "Step 3: Testing setup..."
python test_setup.py

# Check test result
if [ $? -eq 0 ]; then
    echo ""
    echo "================================================"
    echo "✅ Setup complete! You're ready to go."
    echo "================================================"
    echo ""
    echo "Usage:"
    echo "  python pipeline.py path/to/document.docx"
    echo ""
    echo "Example:"
    echo "  python pipeline.py ../listening_problem.docx"
    echo ""
else
    echo ""
    echo "================================================"
    echo "❌ Setup incomplete. Please fix the issues above."
    echo "================================================"
fi
