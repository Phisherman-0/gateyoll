"""
File operation tools for the agent.

Provides tools for reading, writing, and managing files.
"""

import os
import logging
from pathlib import Path
from typing import Dict, Any, List, Optional
import fnmatch

logger = logging.getLogger(__name__)


class FileTools:
    """Tools for file operations."""
    
    @staticmethod
    def read_file(path: str) -> Dict[str, Any]:
        """
        Read file contents.
        
        Args:
            path: File path
            
        Returns:
            Result dict with stdout, stderr, success, and data
        """
        try:
            file_path = Path(path).resolve()
            
            if not file_path.exists():
                return {
                    "stdout": "",
                    "stderr": f"File not found: {path}",
                    "success": False,
                    "data": None,
                }
            
            if not file_path.is_file():
                return {
                    "stdout": "",
                    "stderr": f"Not a file: {path}",
                    "success": False,
                    "data": None,
                }
            
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            return {
                "stdout": f"Read {len(content)} characters from {path}",
                "stderr": "",
                "success": True,
                "data": {
                    "content": content,
                    "path": str(file_path),
                    "size": len(content),
                    "lines": len(content.split('\n')),
                }
            }
            
        except UnicodeDecodeError:
            return {
                "stdout": "",
                "stderr": f"Cannot read binary file: {path}",
                "success": False,
                "data": None,
            }
        except Exception as e:
            logger.error(f"Error reading file {path}: {e}")
            return {
                "stdout": "",
                "stderr": str(e),
                "success": False,
                "data": None,
            }
    
    @staticmethod
    def write_file(path: str, content: str, create_dirs: bool = True) -> Dict[str, Any]:
        """
        Write content to file.
        
        Args:
            path: File path
            content: Content to write
            create_dirs: Create parent directories if needed
            
        Returns:
            Result dict
        """
        try:
            file_path = Path(path).resolve()
            
            # Create parent directories
            if create_dirs:
                file_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            return {
                "stdout": f"Wrote {len(content)} characters to {path}",
                "stderr": "",
                "success": True,
                "data": {
                    "path": str(file_path),
                    "size": len(content),
                    "lines": len(content.split('\n')),
                }
            }
            
        except Exception as e:
            logger.error(f"Error writing file {path}: {e}")
            return {
                "stdout": "",
                "stderr": str(e),
                "success": False,
                "data": None,
            }
    
    @staticmethod
    def list_files(directory: str = ".", pattern: str = "*", recursive: bool = False) -> Dict[str, Any]:
        """
        List files in directory.
        
        Args:
            directory: Directory path
            pattern: Glob pattern
            recursive: Search recursively
            
        Returns:
            Result dict with file list
        """
        try:
            dir_path = Path(directory).resolve()
            
            if not dir_path.exists():
                return {
                    "stdout": "",
                    "stderr": f"Directory not found: {directory}",
                    "success": False,
                    "data": None,
                }
            
            if not dir_path.is_dir():
                return {
                    "stdout": "",
                    "stderr": f"Not a directory: {directory}",
                    "success": False,
                    "data": None,
                }
            
            files = []
            
            if recursive:
                for file_path in dir_path.rglob(pattern):
                    if file_path.is_file():
                        files.append({
                            "path": str(file_path),
                            "name": file_path.name,
                            "size": file_path.stat().st_size,
                            "is_dir": False,
                        })
            else:
                for file_path in dir_path.glob(pattern):
                    files.append({
                        "path": str(file_path),
                        "name": file_path.name,
                        "size": file_path.stat().st_size if file_path.is_file() else 0,
                        "is_dir": file_path.is_dir(),
                    })
            
            return {
                "stdout": f"Found {len(files)} items in {directory}",
                "stderr": "",
                "success": True,
                "data": {
                    "files": files,
                    "count": len(files),
                }
            }
            
        except Exception as e:
            logger.error(f"Error listing directory {directory}: {e}")
            return {
                "stdout": "",
                "stderr": str(e),
                "success": False,
                "data": None,
            }
    
    @staticmethod
    def file_exists(path: str) -> Dict[str, Any]:
        """
        Check if file exists.
        
        Args:
            path: File path
            
        Returns:
            Result dict
        """
        try:
            file_path = Path(path).resolve()
            exists = file_path.exists()
            
            return {
                "stdout": f"File {'exists' if exists else 'does not exist'}: {path}",
                "stderr": "",
                "success": True,
                "data": {
                    "exists": exists,
                    "path": str(file_path),
                }
            }
            
        except Exception as e:
            logger.error(f"Error checking file {path}: {e}")
            return {
                "stdout": "",
                "stderr": str(e),
                "success": False,
                "data": None,
            }
    
    @staticmethod
    def get_file_info(path: str) -> Dict[str, Any]:
        """
        Get file metadata.
        
        Args:
            path: File path
            
        Returns:
            Result dict with file info
        """
        try:
            file_path = Path(path).resolve()
            
            if not file_path.exists():
                return {
                    "stdout": "",
                    "stderr": f"File not found: {path}",
                    "success": False,
                    "data": None,
                }
            
            stat = file_path.stat()
            
            return {
                "stdout": f"Got info for {path}",
                "stderr": "",
                "success": True,
                "data": {
                    "path": str(file_path),
                    "name": file_path.name,
                    "size": stat.st_size,
                    "is_file": file_path.is_file(),
                    "is_dir": file_path.is_dir(),
                    "modified": stat.st_mtime,
                    "created": stat.st_ctime,
                }
            }
            
        except Exception as e:
            logger.error(f"Error getting file info {path}: {e}")
            return {
                "stdout": "",
                "stderr": str(e),
                "success": False,
                "data": None,
            }


# Function schemas for tool calling
FILE_TOOLS_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Read the contents of a file",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Path to the file to read",
                    }
                },
                "required": ["path"],
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "Write content to a file",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Path to the file to write",
                    },
                    "content": {
                        "type": "string",
                        "description": "Content to write to the file",
                    },
                    "create_dirs": {
                        "type": "boolean",
                        "description": "Create parent directories if needed",
                        "default": True,
                    }
                },
                "required": ["path", "content"],
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "list_files",
            "description": "List files in a directory",
            "parameters": {
                "type": "object",
                "properties": {
                    "directory": {
                        "type": "string",
                        "description": "Directory path",
                        "default": ".",
                    },
                    "pattern": {
                        "type": "string",
                        "description": "Glob pattern to match files",
                        "default": "*",
                    },
                    "recursive": {
                        "type": "boolean",
                        "description": "Search recursively",
                        "default": False,
                    }
                },
            }
        }
    },
]
