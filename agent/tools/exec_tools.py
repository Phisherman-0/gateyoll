"""
Execution tools for running commands and code.

Provides safe execution of shell commands, Python, and JavaScript.
"""

import logging
import subprocess
import tempfile
import os
from pathlib import Path
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)


class ExecTools:
    """Tools for executing commands and code."""
    
    @staticmethod
    def run_command(
        command: str,
        cwd: Optional[str] = None,
        timeout: int = 60,
        env: Optional[Dict[str, str]] = None,
    ) -> Dict[str, Any]:
        """
        Execute shell command.
        
        Args:
            command: Command to execute
            cwd: Working directory
            timeout: Timeout in seconds
            env: Environment variables
            
        Returns:
            Result dict with stdout, stderr, and exit code
        """
        try:
            # Set working directory
            work_dir = Path(cwd).resolve() if cwd else Path.cwd()
            
            # Prepare environment
            exec_env = os.environ.copy()
            if env:
                exec_env.update(env)
            
            # Run command
            result = subprocess.run(
                command,
                shell=True,
                cwd=str(work_dir),
                capture_output=True,
                text=True,
                timeout=timeout,
                env=exec_env,
            )
            
            return {
                "stdout": result.stdout,
                "stderr": result.stderr,
                "success": result.returncode == 0,
                "data": {
                    "exit_code": result.returncode,
                    "command": command,
                    "cwd": str(work_dir),
                }
            }
            
        except subprocess.TimeoutExpired:
            return {
                "stdout": "",
                "stderr": f"Command timed out after {timeout} seconds",
                "success": False,
                "data": {"exit_code": -1}
            }
        except Exception as e:
            logger.error(f"Error executing command '{command}': {e}")
            return {
                "stdout": "",
                "stderr": str(e),
                "success": False,
                "data": {"exit_code": -1}
            }
    
    @staticmethod
    def run_python(code: str, timeout: int = 30) -> Dict[str, Any]:
        """
        Execute Python code.
        
        Args:
            code: Python code to execute
            timeout: Timeout in seconds
            
        Returns:
            Result dict with output
        """
        try:
            # Create temporary file
            with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
                f.write(code)
                temp_file = f.name
            
            try:
                # Run Python script
                result = subprocess.run(
                    ["python3", temp_file],
                    capture_output=True,
                    text=True,
                    timeout=timeout,
                )
                
                return {
                    "stdout": result.stdout,
                    "stderr": result.stderr,
                    "success": result.returncode == 0,
                    "data": {
                        "exit_code": result.returncode,
                        "language": "python",
                    }
                }
            finally:
                # Clean up temp file
                os.unlink(temp_file)
                
        except subprocess.TimeoutExpired:
            return {
                "stdout": "",
                "stderr": f"Python execution timed out after {timeout} seconds",
                "success": False,
                "data": {"exit_code": -1}
            }
        except Exception as e:
            logger.error(f"Error executing Python code: {e}")
            return {
                "stdout": "",
                "stderr": str(e),
                "success": False,
                "data": {"exit_code": -1}
            }
    
    @staticmethod
    def run_javascript(code: str, timeout: int = 30) -> Dict[str, Any]:
        """
        Execute JavaScript code using Node.js.
        
        Args:
            code: JavaScript code to execute
            timeout: Timeout in seconds
            
        Returns:
            Result dict with output
        """
        try:
            # Check if Node.js is available
            node_check = subprocess.run(
                ["which", "node"],
                capture_output=True,
                text=True,
            )
            
            if node_check.returncode != 0:
                return {
                    "stdout": "",
                    "stderr": "Node.js not found. Please install Node.js to run JavaScript.",
                    "success": False,
                    "data": {"exit_code": -1}
                }
            
            # Create temporary file
            with tempfile.NamedTemporaryFile(mode='w', suffix='.js', delete=False) as f:
                f.write(code)
                temp_file = f.name
            
            try:
                # Run JavaScript
                result = subprocess.run(
                    ["node", temp_file],
                    capture_output=True,
                    text=True,
                    timeout=timeout,
                )
                
                return {
                    "stdout": result.stdout,
                    "stderr": result.stderr,
                    "success": result.returncode == 0,
                    "data": {
                        "exit_code": result.returncode,
                        "language": "javascript",
                    }
                }
            finally:
                # Clean up temp file
                os.unlink(temp_file)
                
        except subprocess.TimeoutExpired:
            return {
                "stdout": "",
                "stderr": f"JavaScript execution timed out after {timeout} seconds",
                "success": False,
                "data": {"exit_code": -1}
            }
        except Exception as e:
            logger.error(f"Error executing JavaScript code: {e}")
            return {
                "stdout": "",
                "stderr": str(e),
                "success": False,
                "data": {"exit_code": -1}
            }
    
    @staticmethod
    def run_bash_script(script: str, timeout: int = 60) -> Dict[str, Any]:
        """
        Execute bash script.
        
        Args:
            script: Bash script to execute
            timeout: Timeout in seconds
            
        Returns:
            Result dict with output
        """
        try:
            # Create temporary file
            with tempfile.NamedTemporaryFile(mode='w', suffix='.sh', delete=False) as f:
                f.write(script)
                temp_file = f.name
            
            # Make executable
            os.chmod(temp_file, 0o755)
            
            try:
                # Run script
                result = subprocess.run(
                    ["bash", temp_file],
                    capture_output=True,
                    text=True,
                    timeout=timeout,
                )
                
                return {
                    "stdout": result.stdout,
                    "stderr": result.stderr,
                    "success": result.returncode == 0,
                    "data": {
                        "exit_code": result.returncode,
                        "language": "bash",
                    }
                }
            finally:
                # Clean up temp file
                os.unlink(temp_file)
                
        except subprocess.TimeoutExpired:
            return {
                "stdout": "",
                "stderr": f"Bash execution timed out after {timeout} seconds",
                "success": False,
                "data": {"exit_code": -1}
            }
        except Exception as e:
            logger.error(f"Error executing bash script: {e}")
            return {
                "stdout": "",
                "stderr": str(e),
                "success": False,
                "data": {"exit_code": -1}
            }


# Function schemas for tool calling
EXEC_TOOLS_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "run_command",
            "description": "Execute a shell command",
            "parameters": {
                "type": "object",
                "properties": {
                    "command": {
                        "type": "string",
                        "description": "Command to execute",
                    },
                    "cwd": {
                        "type": "string",
                        "description": "Working directory",
                    },
                    "timeout": {
                        "type": "integer",
                        "description": "Timeout in seconds",
                        "default": 60,
                    }
                },
                "required": ["command"],
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "run_python",
            "description": "Execute Python code",
            "parameters": {
                "type": "object",
                "properties": {
                    "code": {
                        "type": "string",
                        "description": "Python code to execute",
                    },
                    "timeout": {
                        "type": "integer",
                        "description": "Timeout in seconds",
                        "default": 30,
                    }
                },
                "required": ["code"],
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "run_javascript",
            "description": "Execute JavaScript code using Node.js",
            "parameters": {
                "type": "object",
                "properties": {
                    "code": {
                        "type": "string",
                        "description": "JavaScript code to execute",
                    },
                    "timeout": {
                        "type": "integer",
                        "description": "Timeout in seconds",
                        "default": 30,
                    }
                },
                "required": ["code"],
            }
        }
    },
]
