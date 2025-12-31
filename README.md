# 🤖 Local AI Coding Agent

A **fully local** AI coding assistant with CLI and VSCode extension, powered by [Ollama](https://ollama.ai) for complete privacy and offline operation.

## ✨ Features

- 🏠 **100% Local** - All processing happens on your machine
- 🧠 **Smart Reasoning** - ReAct pattern with multi-step planning
- 🛠️ **Comprehensive Tools** - File ops, Git, code execution, semantic search
- 💬 **Modern CLI** - Beautiful TUI with syntax highlighting
- 🔌 **VSCode Extension** - Integrated coding assistant
- 🔍 **Semantic Search** - Project-wide code understanding
- 📝 **Memory System** - Conversation history and context
- 🎯 **Self-Correcting** - Reflects and adjusts approach

## 🚀 Quick Start

### Prerequisites

- **Python 3.10+**
- **Ollama** - [Install from ollama.ai](https://ollama.ai)
- **Node.js 18+** (for VSCode extension)

### Installation

#### Quick Install (Recommended - Minimal Dependencies)

```bash
# Clone the repository
git clone <repo-url>
cd Local-agent

# Run quick install (no heavy dependencies)
chmod +x quick-install.sh
./quick-install.sh

# Activate virtual environment
source venv/bin/activate

# Start the agent
python -m agent.interfaces.cli
```

**What's included:** Core features only (~50MB)
- File operations, Git tools, code execution
- CLI interface with syntax highlighting
- Text-based search (grep)

**Optional:** Add semantic search later with:
```bash
pip install -r requirements-optional.txt
```

#### Full Install (All Features)

```bash
# Run full setup script
chmod +x setup.sh
./setup.sh

# Pull a model (if not done automatically)
ollama pull gemma2:2b
```

**What's included:** All features (~2GB+)
- Everything from quick install
- Semantic search with embeddings
- Advanced code analysis tools

### Usage

#### CLI Mode

```bash
# Start the agent
agent

# Index your codebase for semantic search
agent --index --directory .

# Use custom config
agent --config my-agent.toml
```

#### VSCode Extension

```bash
# Navigate to extension directory
cd agent/interfaces/vscode_extension

# Install dependencies
npm install

# Compile extension
npm run compile

# Open in VSCode and press F5 to launch
```

## 📖 Documentation

### CLI Commands

| Command | Description |
|---------|-------------|
| `/help` | Show available commands |
| `/status` | Display agent status |
| `/index [dir]` | Index directory for search |
| `/tools` | List available tools |
| `/clear` | Clear conversation history |
| `/quit` or `q` | Exit the agent |

### Example Interactions

```
You: Create a Python web server with authentication

Agent: I'll help you create a Python web server with authentication.
Let me break this down into steps:
1. Create the main server file
2. Implement authentication middleware
3. Add example routes
4. Create requirements file

[Agent proceeds to create files and explain each step]
```

```
You: Find all TODO comments in the codebase

Agent: I'll search for TODO comments across your project.
[Agent uses grep_search tool and presents results]
```

## 🛠️ Available Tools

The agent has access to these tools:

**File Operations:**
- `read_file` - Read file contents
- `write_file` - Write/create files
- `list_files` - List directory contents
- `file_exists` - Check file existence
- `get_file_info` - Get file metadata

**Code Modification:**
- `apply_patch` - Apply unified diffs
- `create_patch` - Generate diffs
- `validate_patch` - Verify patch applicability

**Search:**
- `search_codebase` - Semantic search
- `grep_search` - Pattern matching
- `find_definition` - Find symbol definitions
- `find_references` - Find symbol usage

**Execution:**
- `run_command` - Execute shell commands
- `run_python` - Run Python code
- `run_javascript` - Run JavaScript (Node.js)
- `run_bash_script` - Execute bash scripts

**Git:**
- `git_diff` - Get diff output
- `git_status` - Repository status
- `git_commit` - Create commits
- `git_apply_patch` - Apply patches
- `git_log` - View commit history

## ⚙️ Configuration

Edit `agent.toml` to customize:

```toml
[models]
primary_model = "qwen2.5-coder:7b"
embedding_model = "nomic-embed-text"

[models.parameters]
temperature = 0.7
num_ctx = 8192

[tools]
enabled = ["read_file", "write_file", "run_command", ...]

[ui]
theme = "dark"
show_thinking = false
syntax_highlighting = true
```

## 🏗️ Architecture

```
┌─────────────────────────────────────────────┐
│           User Interface Layer              │
│  ┌──────────────┐      ┌─────────────────┐ │
│  │  CLI (Rich)  │      │ VSCode Extension│ │
│  └──────────────┘      └─────────────────┘ │
└─────────────────────────────────────────────┘
                    │
┌─────────────────────────────────────────────┐
│          Agent Controller Layer             │
│  ┌──────────────────────────────────────┐  │
│  │      Agent Controller                │  │
│  │  • Orchestrates all components       │  │
│  │  • Manages conversation flow         │  │
│  └──────────────────────────────────────┘  │
└─────────────────────────────────────────────┘
                    │
┌─────────────────────────────────────────────┐
│         Reasoning & Planning Layer          │
│  ┌─────────────┐  ┌──────────┐  ┌────────┐ │
│  │ Reasoning   │  │ Planner  │  │ Memory │ │
│  │ Loop (ReAct)│  │          │  │        │ │
│  └─────────────┘  └──────────┘  └────────┘ │
└─────────────────────────────────────────────┘
                    │
┌─────────────────────────────────────────────┐
│            Execution Layer                  │
│  ┌──────────────────────────────────────┐  │
│  │      Tool Dispatcher                 │  │
│  │  ┌────────┐ ┌────────┐ ┌──────────┐ │  │
│  │  │  File  │ │ Search │ │   Exec   │ │  │
│  │  │  Tools │ │ Tools  │ │   Tools  │ │  │
│  │  └────────┘ └────────┘ └──────────┘ │  │
│  │  ┌────────┐ ┌────────┐              │  │
│  │  │  Git   │ │ Patch  │              │  │
│  │  │  Tools │ │ Tools  │              │  │
│  │  └────────┘ └────────┘              │  │
│  └──────────────────────────────────────┘  │
└─────────────────────────────────────────────┘
                    │
┌─────────────────────────────────────────────┐
│              Model Layer                    │
│  ┌─────────────┐      ┌─────────────────┐  │
│  │   Ollama    │      │   Embeddings    │  │
│  │   Client    │      │     Client      │  │
│  └─────────────┘      └─────────────────┘  │
└─────────────────────────────────────────────┘
```

## 🧪 Testing

```bash
# Run all tests
pytest tests/ -v

# Run specific test file
pytest tests/test_tools.py -v

# Run with coverage
pytest tests/ --cov=agent --cov-report=html
```

## 🔧 Development

### Project Structure

```
Local-agent/
├── agent/
│   ├── core/              # Core agent logic
│   │   ├── agent_controller.py
│   │   ├── reasoning_loop.py
│   │   ├── planner.py
│   │   ├── tool_dispatcher.py
│   │   └── memory.py
│   ├── models/            # LLM integration
│   │   ├── ollama_client.py
│   │   └── embeddings_client.py
│   ├── tools/             # Tool implementations
│   │   ├── file_tools.py
│   │   ├── patch_tools.py
│   │   ├── search_tools.py
│   │   ├── exec_tools.py
│   │   └── git_tools.py
│   └── interfaces/        # User interfaces
│       ├── cli.py
│       └── vscode_extension/
├── tests/                 # Test suite
├── docs/                  # Documentation
├── agent.toml            # Configuration
├── pyproject.toml        # Python project config
└── setup.sh              # Setup script
```

### Adding Custom Tools

Create a new tool in `agent/tools/`:

```python
class MyTool:
    @staticmethod
    def my_function(arg1: str) -> Dict[str, Any]:
        """Tool description."""
        return {
            "stdout": "Success message",
            "stderr": "",
            "success": True,
            "data": {"result": "value"}
        }

# Add function schema
MY_TOOL_SCHEMA = {
    "type": "function",
    "function": {
        "name": "my_function",
        "description": "What this tool does",
        "parameters": {
            "type": "object",
            "properties": {
                "arg1": {"type": "string", "description": "Argument description"}
            },
            "required": ["arg1"]
        }
    }
}
```

Register in `tool_dispatcher.py`:
```python
self.tools["my_function"] = MyTool.my_function
```

## 🤝 Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

MIT License - see LICENSE file for details

## 🙏 Acknowledgments

- [Ollama](https://ollama.ai) - Local LLM inference
- [Rich](https://rich.readthedocs.io/) - Terminal formatting
- [VSCode Extension API](https://code.visualstudio.com/api)

## 🛣️ Roadmap

- [ ] Web interface
- [ ] Plugin system for custom tools
- [ ] Long-term memory with vector DB
- [ ] Multi-agent collaboration
- [ ] Code review mode
- [ ] Automated testing generation
- [ ] Documentation generation
- [ ] Performance profiling tools

## 📞 Support

For issues and questions:
- Open an issue on GitHub
- Check the [documentation](docs/)
- Review [examples](docs/EXAMPLES.md)

---

**Built with ❤️ for developers who value privacy and local-first software**
