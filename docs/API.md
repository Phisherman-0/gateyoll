# API Documentation

## Core Components

### AgentController

Main orchestrator for the AI coding agent.

```python
from agent.core.agent_controller import AgentController

# Initialize agent
agent = AgentController(config_path="agent.toml")

# Process a message
response = agent.chat("Create a Python web server")

# Index codebase
agent.index_codebase(directory="./src")

# Get agent status
status = agent.get_status()
```

#### Methods

**`__init__(config_path: str = "agent.toml")`**
- Initialize the agent with configuration
- Loads config, initializes LLM, tools, memory, etc.

**`chat(message: str, use_planning: bool = True) -> str`**
- Process a chat message
- Returns agent response
- Automatically uses planning for complex tasks

**`index_codebase(directory: str = ".")`**
- Index directory for semantic search
- Uses patterns from config

**`get_status() -> Dict[str, Any]`**
- Get current agent status
- Returns dict with connection status, models, tools, etc.

---

### OllamaClient

Client for interacting with Ollama API.

```python
from agent.models.ollama_client import OllamaClient

# Initialize client
client = OllamaClient(
    host="http://localhost:11434",
    model="gemma2:2b",
    timeout=120
)

# Chat completion
response = client.chat(
    messages=[{"role": "user", "content": "Hello"}],
    temperature=0.7
)

# Streaming
for chunk in client.chat(messages=[...], stream=True):
    print(chunk, end="")

# Function calling
response = client.chat(
    messages=[...],
    functions=[function_schema]
)
```

#### Methods

**`chat(messages, model=None, temperature=0.7, functions=None, stream=False)`**
- Send chat completion request
- Returns `ChatResponse` or iterator for streaming
- Supports function calling

**`list_models() -> List[str]`**
- List available models

**`pull_model(model: str) -> bool`**
- Download a model

**`check_health() -> bool`**
- Check if Ollama server is running

---

### EmbeddingsClient

Client for generating embeddings and semantic search.

```python
from agent.models.embeddings_client import EmbeddingsClient

# Initialize client
embeddings = EmbeddingsClient(
    host="http://localhost:11434",
    model="nomic-embed-text",
    index_dir=".agent_index"
)

# Generate embedding
vector = embeddings.embed("some text")

# Index a file
embeddings.index_file("src/main.py")

# Index directory
embeddings.index_directory(
    directory="./src",
    include_patterns=["**/*.py"],
    exclude_patterns=["**/test_*.py"]
)

# Search
results = embeddings.search("authentication logic", top_k=5)
for result in results:
    print(f"{result.document.file_path}: {result.score}")
```

#### Methods

**`embed(text: str) -> np.ndarray`**
- Generate embedding vector for text

**`index_file(file_path: str, chunk_size=512, overlap=50)`**
- Index a single file

**`index_directory(directory, include_patterns, exclude_patterns)`**
- Index all matching files in directory

**`search(query: str, top_k=10, threshold=0.5) -> List[SearchResult]`**
- Semantic search across indexed documents

---

### ToolDispatcher

Routes and executes tool calls.

```python
from agent.core.tool_dispatcher import ToolDispatcher

# Initialize dispatcher
dispatcher = ToolDispatcher(config=config)

# Execute a tool
result = dispatcher.execute_tool(
    tool_name="read_file",
    arguments={"path": "main.py"}
)

# Get available tools
tools = dispatcher.list_enabled_tools()

# Get tool schemas for LLM
schemas = dispatcher.get_tool_schemas()
```

#### Methods

**`execute_tool(tool_name: str, arguments: Dict) -> Dict`**
- Execute a tool with arguments
- Returns standardized result dict

**`get_tool_schemas() -> List[Dict]`**
- Get function schemas for all enabled tools

**`list_tools() -> List[str]`**
- List all available tools

**`list_enabled_tools() -> List[str]`**
- List enabled tools only

---

### Memory

Manages conversation history and context.

```python
from agent.core.memory import Memory

# Initialize memory
memory = Memory(config=config)

# Add messages
memory.add_message("user", "Hello")
memory.add_message("assistant", "Hi there!")

# Get context for LLM
context = memory.get_context(max_messages=20)

# Search history
results = memory.search_history("authentication", max_results=5)

# Clear history
memory.clear_history()
```

#### Methods

**`add_message(role: str, content: str, metadata=None)`**
- Add message to history

**`get_context(max_messages=None) -> List[Dict]`**
- Get recent context for LLM
- Returns list of message dicts

**`get_full_history() -> List[Message]`**
- Get complete message history

**`search_history(query: str, max_results=5) -> List[Message]`**
- Search message history

---

## Tool APIs

All tools return a standardized result dictionary:

```python
{
    "stdout": str,      # Success message or output
    "stderr": str,      # Error message (empty if success)
    "success": bool,    # Whether operation succeeded
    "data": Any         # Tool-specific result data
}
```

### File Tools

```python
from agent.tools.file_tools import FileTools

# Read file
result = FileTools.read_file("path/to/file.py")
content = result["data"]["content"]

# Write file
result = FileTools.write_file(
    path="new_file.py",
    content="print('hello')",
    create_dirs=True
)

# List files
result = FileTools.list_files(
    directory="./src",
    pattern="*.py",
    recursive=True
)
files = result["data"]["files"]
```

### Search Tools

```python
from agent.tools.search_tools import SearchTools

# Initialize with embeddings client
search = SearchTools(embeddings_client=embeddings)

# Semantic search
result = search.search_codebase(
    query="user authentication",
    top_k=10
)

# Grep search
result = SearchTools.grep_search(
    pattern="TODO",
    directory="./src",
    file_pattern="*.py"
)

# Find definitions
result = SearchTools.find_definition(
    symbol="UserModel",
    directory="./src"
)
```

### Execution Tools

```python
from agent.tools.exec_tools import ExecTools

# Run command
result = ExecTools.run_command(
    command="ls -la",
    cwd="/path/to/dir",
    timeout=30
)

# Run Python code
result = ExecTools.run_python(
    code="print('hello')",
    timeout=10
)

# Run JavaScript
result = ExecTools.run_javascript(
    code="console.log('hello')",
    timeout=10
)
```

### Git Tools

```python
from agent.tools.git_tools import GitTools

# Initialize with repo path
git = GitTools(repo_path=".")

# Get diff
result = git.git_diff(staged=False)
diff = result["data"]["diff"]

# Get status
result = git.git_status()
modified = result["data"]["modified"]

# Create commit
result = git.git_commit(
    message="Add feature",
    files=["src/main.py"]
)
```

---

## Plugin Development

### Creating a Custom Tool

1. Create tool class:

```python
# agent/tools/my_tool.py

from typing import Dict, Any

class MyTool:
    @staticmethod
    def my_function(arg1: str, arg2: int = 10) -> Dict[str, Any]:
        """
        Description of what this tool does.
        
        Args:
            arg1: Description of arg1
            arg2: Description of arg2
            
        Returns:
            Result dict with stdout, stderr, success, data
        """
        try:
            # Tool implementation
            result_data = {"output": f"Processed {arg1} with {arg2}"}
            
            return {
                "stdout": f"Successfully processed {arg1}",
                "stderr": "",
                "success": True,
                "data": result_data
            }
        except Exception as e:
            return {
                "stdout": "",
                "stderr": str(e),
                "success": False,
                "data": None
            }

# Function schema for LLM
MY_TOOL_SCHEMA = {
    "type": "function",
    "function": {
        "name": "my_function",
        "description": "Description for the LLM",
        "parameters": {
            "type": "object",
            "properties": {
                "arg1": {
                    "type": "string",
                    "description": "Argument description"
                },
                "arg2": {
                    "type": "integer",
                    "description": "Optional argument",
                    "default": 10
                }
            },
            "required": ["arg1"]
        }
    }
}
```

2. Register in `tool_dispatcher.py`:

```python
from agent.tools.my_tool import MyTool, MY_TOOL_SCHEMA

class ToolDispatcher:
    def _register_tools(self):
        # ... existing tools ...
        self.tools["my_function"] = MyTool.my_function
    
    def get_tool_schemas(self):
        all_schemas = [
            # ... existing schemas ...
            MY_TOOL_SCHEMA
        ]
        return all_schemas
```

3. Enable in `agent.toml`:

```toml
[tools]
enabled = [
    # ... existing tools ...
    "my_function"
]
```

---

## Configuration Reference

See `agent.toml` for full configuration options.

### Key Configuration Sections

**Models:**
```toml
[models]
primary_model = "gemma2:2b"
fallback_models = ["llama3.1:8b"]
embedding_model = "nomic-embed-text"

[models.parameters]
temperature = 0.7
num_ctx = 8192
```

**Tools:**
```toml
[tools]
enabled = ["read_file", "write_file", ...]

[tools.execution]
max_command_timeout = 60
allow_shell_commands = true
```

**Memory:**
```toml
[memory]
max_history_messages = 50
context_window_messages = 20
```

**Search:**
```toml
[search]
index_directory = ".agent_index"
chunk_size = 512
include_patterns = ["**/*.py", "**/*.js"]
exclude_patterns = ["**/node_modules/**"]
```
