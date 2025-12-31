#!/bin/bash

# Quick Install - Minimal Dependencies Only
# No NVIDIA packages, no heavy ML libraries

set -e

echo "🚀 Quick Install - Local AI Agent (Minimal)"
echo "==========================================="
echo ""

# Remove old venv
if [ -d "venv" ]; then
    echo "Removing old virtual environment..."
    rm -rf venv
    echo "✅ Removed"
    echo ""
fi

# Create venv
echo "Creating virtual environment..."
python3 -m venv venv
echo "✅ Created"
echo ""

# Activate
echo "Activating virtual environment..."
source venv/bin/activate
echo "✅ Activated"
echo ""

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip -q
echo "✅ pip upgraded"
echo ""

# Install minimal dependencies
echo "Installing core dependencies..."
echo ""
pip install -r requirements.txt
echo ""
echo "✅ Core dependencies installed"
echo ""

# Check Ollama
echo "Checking for Ollama..."
if command -v ollama &> /dev/null; then
    echo "✅ Ollama is installed"
    
    if curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
        echo "✅ Ollama server is running"
        
        # Check for gemma2:2b
        if ollama list | grep -q "gemma2:2b"; then
            echo "✅ Model gemma2:2b is available"
        else
            echo ""
            echo "Pulling gemma2:2b model..."
            ollama pull gemma2:2b
            echo "✅ Model downloaded"
        fi
    else
        echo "⚠️  Ollama server not running. Start with: ollama serve"
    fi
else
    echo "⚠️  Ollama not installed"
    echo "   Install from: https://ollama.ai"
    echo "   Then run: ollama pull gemma2:2b"
fi
echo ""

echo "==========================================="
echo "✅ Quick install complete!"
echo ""
echo "To start the agent:"
echo "  1. source venv/bin/activate"
echo "  2. python -m agent.interfaces.cli"
echo ""
echo "Optional: Install semantic search features"
echo "  pip install -r requirements-optional.txt"
echo ""
