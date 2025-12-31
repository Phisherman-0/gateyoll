#!/bin/bash

# Local AI Coding Agent - Setup Script

set -e

echo "🤖 Local AI Coding Agent - Setup"
echo "=================================="
echo ""

# Check Python version
echo "Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
required_version="3.10"

if ! python3 -c "import sys; exit(0 if sys.version_info >= (3, 10) else 1)"; then
    echo "❌ Error: Python 3.10 or higher is required"
    echo "   Current version: $python_version"
    exit 1
fi

echo "✅ Python version: $python_version"
echo ""

# Create virtual environment
echo "Creating virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✅ Virtual environment created"
else
    echo "✅ Virtual environment already exists"
fi
echo ""

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate
echo "✅ Virtual environment activated"
echo ""

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip -q
echo "✅ pip upgraded"
echo ""

# Install dependencies
echo "Installing core dependencies (this may take a few minutes)..."
echo ""
pip install -r requirements.txt
echo ""
echo "✅ Core dependencies installed"
echo ""

# Ask about optional features
echo "Optional features available:"
echo "  - Semantic search (faiss-cpu, sentence-transformers)"
echo "  - Advanced code analysis (tree-sitter, ast-grep)"
echo ""
read -p "Install optional search features? (y/N): " install_search

if [[ "$install_search" =~ ^[Yy]$ ]]; then
    echo ""
    echo "Installing search features..."
    pip install -r requirements-optional.txt
    echo "✅ Optional features installed"
else
    echo "⏭️  Skipping optional features (you can install later with: pip install -r requirements-optional.txt)"
fi
echo ""

# Check if Ollama is installed
echo "Checking for Ollama..."
if command -v ollama &> /dev/null; then
    echo "✅ Ollama is installed"
    
    # Check if Ollama is running
    if curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
        echo "✅ Ollama server is running"
        
        # List available models
        echo ""
        echo "Available models:"
        ollama list
        
        # Suggest pulling a model if none available
        model_count=$(ollama list | tail -n +2 | wc -l)
        if [ "$model_count" -eq 0 ]; then
            echo ""
            echo "⚠️  No models found. Pulling recommended model..."
            echo "   This may take a few minutes..."
            ollama pull gemma2:2b
            echo "✅ Model downloaded"
        fi
    else
        echo "⚠️  Ollama server is not running"
        echo "   Start it with: ollama serve"
    fi
else
    echo "⚠️  Ollama is not installed"
    echo ""
    echo "   Please install Ollama from: https://ollama.ai"
    echo "   Then run: ollama pull gemma2:2b"
fi
echo ""

# Create necessary directories
echo "Creating directories..."
mkdir -p .agent_index
echo "✅ Directories created"
echo ""

# Run tests
echo "Running tests..."
if python -m pytest tests/ -v > /dev/null 2>&1; then
    echo "✅ All tests passed"
else
    echo "⚠️  Some tests failed (this is okay for initial setup)"
fi
echo ""

echo "=================================="
echo "✅ Setup complete!"
echo ""
echo "To get started:"
echo "  1. Activate the virtual environment: source venv/bin/activate"
echo "  2. Run the agent: agent"
echo "  3. Or get help: agent --help"
echo ""
echo "For VSCode extension:"
echo "  1. cd agent/interfaces/vscode_extension"
echo "  2. npm install"
echo "  3. npm run compile"
echo "  4. Press F5 in VSCode to launch extension"
echo ""
