# Fast Installation Guide

## Quick Install (Minimal - No Heavy Dependencies)

```bash
# Navigate to project
cd "/home/phishers/Documents/Github/Local-agent (GateyOll)"

# Remove old venv if it exists
rm -rf venv

# Create fresh virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate

# Install ONLY core dependencies (fast, no NVIDIA stuff)
pip install -r requirements.txt

# Pull the model
ollama pull gemma2:2b

# Run the agent
python -m agent.interfaces.cli
```

## What's Included in Core Install?

**Minimal requirements.txt includes:**
- `ollama` - LLM client
- `httpx` - HTTP requests
- `rich` - Beautiful CLI
- `click` - CLI framework
- `gitpython` - Git operations
- `pydantic` - Data validation
- `pygments` - Syntax highlighting
- `numpy` - Basic arrays

**Total size:** ~50MB (vs 2GB+ with all dependencies)

## Optional Features

### Add Semantic Search (if you want it later)
```bash
pip install -r requirements-optional.txt
```

This adds:
- `faiss-cpu` - Vector search (CPU only, no NVIDIA)
- `sentence-transformers` - Embeddings

### Add Development Tools
```bash
pip install -r requirements-dev.txt
```

## Using the Agent Without Embeddings

The agent will work fine without semantic search! It will:
- ✅ Use all file tools (read, write, list)
- ✅ Use Git tools (diff, commit, status)
- ✅ Execute code (Python, JavaScript, bash)
- ✅ Use grep for text search
- ⚠️  Skip semantic search (will show warning but continue)

## Run the Agent

```bash
# Make sure venv is activated
source venv/bin/activate

# Run CLI
python -m agent.interfaces.cli

# Or if installed with setup.sh
agent
```

## Troubleshooting

**If setup.sh hangs:** Just cancel it and use the manual install above.

**If you see "embeddings not available":** That's fine! The agent works without it. Install optional features only if you need semantic search.
