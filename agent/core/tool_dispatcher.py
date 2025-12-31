"""
Tool dispatcher for routing and executing tool calls.

Manages tool registry and execution pipeline.
"""

import logging
from typing import Dict, Any, List, Optional, Callable
from agent.tools.file_tools import FileTools, FILE_TOOLS_SCHEMAS
from agent.tools.patch_tools import PatchTools, PATCH_TOOLS_SCHEMAS
from agent.tools.search_tools import SearchTools, SEARCH_TOOLS_SCHEMAS
from agent.tools.exec_tools import ExecTools, EXEC_TOOLS_SCHEMAS
from agent.tools.git_tools import GitTools, GIT_TOOLS_SCHEMAS

logger = logging.getLogger(__name__)


class ToolDispatcher:
    """
    Dispatcher for routing tool calls to appropriate handlers.
    
    Manages tool registry, validation, and execution.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None, embeddings_client=None):
        """
        Initialize tool dispatcher.
        
        Args:
            config: Configuration dict
            embeddings_client: Optional embeddings client for search tools
        """
        self.config = config or {}
        self.embeddings_client = embeddings_client
        
        # Initialize tool instances
        self.file_tools = FileTools()
        self.patch_tools = PatchTools()
        self.search_tools = SearchTools(embeddings_client=embeddings_client)
        self.exec_tools = ExecTools()
        self.git_tools = GitTools()
        
        # Build tool registry
        self.tools: Dict[str, Callable] = {}
        self._register_tools()
        
        # Get enabled tools from config
        self.enabled_tools = self.config.get("tools", {}).get("enabled", list(self.tools.keys()))
    
    def _register_tools(self):
        """Register all available tools."""
        # File tools
        self.tools["read_file"] = self.file_tools.read_file
        self.tools["write_file"] = self.file_tools.write_file
        self.tools["list_files"] = self.file_tools.list_files
        self.tools["file_exists"] = self.file_tools.file_exists
        self.tools["get_file_info"] = self.file_tools.get_file_info
        
        # Patch tools
        self.tools["apply_patch"] = self.patch_tools.apply_patch
        self.tools["create_patch"] = self.patch_tools.create_patch
        self.tools["validate_patch"] = self.patch_tools.validate_patch
        
        # Search tools
        self.tools["search_codebase"] = self.search_tools.search_codebase
        self.tools["grep_search"] = self.search_tools.grep_search
        self.tools["find_definition"] = self.search_tools.find_definition
        self.tools["find_references"] = self.search_tools.find_references
        
        # Execution tools
        self.tools["run_command"] = self.exec_tools.run_command
        self.tools["run_python"] = self.exec_tools.run_python
        self.tools["run_javascript"] = self.exec_tools.run_javascript
        self.tools["run_bash_script"] = self.exec_tools.run_bash_script
        
        # Git tools
        self.tools["git_diff"] = self.git_tools.git_diff
        self.tools["git_status"] = self.git_tools.git_status
        self.tools["git_commit"] = self.git_tools.git_commit
        self.tools["git_apply_patch"] = self.git_tools.git_apply_patch
        self.tools["git_log"] = self.git_tools.git_log
    
    def get_tool_schemas(self) -> List[Dict[str, Any]]:
        """
        Get function schemas for all enabled tools.
        
        Returns:
            List of function schemas
        """
        all_schemas = (
            FILE_TOOLS_SCHEMAS +
            PATCH_TOOLS_SCHEMAS +
            SEARCH_TOOLS_SCHEMAS +
            EXEC_TOOLS_SCHEMAS +
            GIT_TOOLS_SCHEMAS
        )
        
        # Filter by enabled tools
        enabled_schemas = [
            schema for schema in all_schemas
            if schema["function"]["name"] in self.enabled_tools
        ]
        
        return enabled_schemas
    
    def execute_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a tool with given arguments.
        
        Args:
            tool_name: Name of tool to execute
            arguments: Tool arguments
            
        Returns:
            Tool execution result
        """
        # Check if tool exists
        if tool_name not in self.tools:
            logger.error(f"Unknown tool: {tool_name}")
            return {
                "stdout": "",
                "stderr": f"Unknown tool: {tool_name}",
                "success": False,
                "data": None,
            }
        
        # Check if tool is enabled
        if tool_name not in self.enabled_tools:
            logger.warning(f"Tool disabled: {tool_name}")
            return {
                "stdout": "",
                "stderr": f"Tool is disabled: {tool_name}",
                "success": False,
                "data": None,
            }
        
        # Execute tool
        try:
            logger.info(f"Executing tool: {tool_name} with args: {arguments}")
            tool_func = self.tools[tool_name]
            result = tool_func(**arguments)
            logger.info(f"Tool {tool_name} completed: success={result['success']}")
            return result
        except Exception as e:
            logger.error(f"Error executing tool {tool_name}: {e}")
            return {
                "stdout": "",
                "stderr": f"Tool execution error: {str(e)}",
                "success": False,
                "data": None,
            }
    
    def list_tools(self) -> List[str]:
        """
        List all available tools.
        
        Returns:
            List of tool names
        """
        return list(self.tools.keys())
    
    def list_enabled_tools(self) -> List[str]:
        """
        List enabled tools.
        
        Returns:
            List of enabled tool names
        """
        return self.enabled_tools
