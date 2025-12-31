"""
Search tools for codebase exploration.

Provides semantic search and text pattern matching.
"""

import logging
import re
import subprocess
from pathlib import Path
from typing import Dict, Any, List, Optional

logger = logging.getLogger(__name__)


class SearchTools:
    """Tools for searching codebase."""
    
    def __init__(self, embeddings_client=None):
        """
        Initialize search tools.
        
        Args:
            embeddings_client: Optional embeddings client for semantic search
        """
        self.embeddings_client = embeddings_client
    
    def search_codebase(
        self,
        query: str,
        file_pattern: str = "*",
        top_k: int = 10,
    ) -> Dict[str, Any]:
        """
        Semantic search across codebase.
        
        Args:
            query: Search query
            file_pattern: File pattern to filter
            top_k: Number of results
            
        Returns:
            Result dict with search results
        """
        if not self.embeddings_client:
            return {
                "stdout": "",
                "stderr": "Embeddings client not available",
                "success": False,
                "data": None,
            }
        
        try:
            results = self.embeddings_client.search(query, top_k=top_k)
            
            # Filter by file pattern if specified
            if file_pattern != "*":
                import fnmatch
                results = [
                    r for r in results
                    if fnmatch.fnmatch(r.document.file_path, file_pattern)
                ]
            
            search_results = []
            for result in results:
                search_results.append({
                    "file": result.document.file_path,
                    "content": result.document.content,
                    "score": result.score,
                    "start_line": result.document.start_line,
                    "end_line": result.document.end_line,
                })
            
            return {
                "stdout": f"Found {len(search_results)} results for '{query}'",
                "stderr": "",
                "success": True,
                "data": {
                    "results": search_results,
                    "query": query,
                    "count": len(search_results),
                }
            }
            
        except Exception as e:
            logger.error(f"Error in semantic search: {e}")
            return {
                "stdout": "",
                "stderr": str(e),
                "success": False,
                "data": None,
            }
    
    @staticmethod
    def grep_search(
        pattern: str,
        directory: str = ".",
        file_pattern: str = "*",
        case_sensitive: bool = True,
        max_results: int = 100,
    ) -> Dict[str, Any]:
        """
        Text pattern search using grep.
        
        Args:
            pattern: Search pattern (regex)
            directory: Directory to search
            file_pattern: File pattern to filter
            case_sensitive: Case-sensitive search
            max_results: Maximum results to return
            
        Returns:
            Result dict with matches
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
            
            # Build grep command
            cmd = ["grep", "-rn"]
            if not case_sensitive:
                cmd.append("-i")
            cmd.extend(["--include", file_pattern])
            cmd.extend([pattern, str(dir_path)])
            
            # Run grep
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=30,
            )
            
            # Parse results
            matches = []
            for line in result.stdout.split('\n')[:max_results]:
                if line:
                    parts = line.split(':', 2)
                    if len(parts) >= 3:
                        matches.append({
                            "file": parts[0],
                            "line": int(parts[1]) if parts[1].isdigit() else 0,
                            "content": parts[2],
                        })
            
            return {
                "stdout": f"Found {len(matches)} matches for pattern '{pattern}'",
                "stderr": "",
                "success": True,
                "data": {
                    "matches": matches,
                    "pattern": pattern,
                    "count": len(matches),
                }
            }
            
        except subprocess.TimeoutExpired:
            return {
                "stdout": "",
                "stderr": "Search timed out",
                "success": False,
                "data": None,
            }
        except Exception as e:
            logger.error(f"Error in grep search: {e}")
            return {
                "stdout": "",
                "stderr": str(e),
                "success": False,
                "data": None,
            }
    
    @staticmethod
    def find_definition(symbol: str, directory: str = ".") -> Dict[str, Any]:
        """
        Find symbol definitions.
        
        Args:
            symbol: Symbol name to find
            directory: Directory to search
            
        Returns:
            Result dict with definitions
        """
        # Search for common definition patterns
        patterns = [
            f"def {symbol}",  # Python function
            f"class {symbol}",  # Python class
            f"function {symbol}",  # JavaScript function
            f"const {symbol}",  # JavaScript const
            f"let {symbol}",  # JavaScript let
            f"var {symbol}",  # JavaScript var
        ]
        
        all_matches = []
        
        for pattern in patterns:
            result = SearchTools.grep_search(
                pattern=pattern,
                directory=directory,
                case_sensitive=True,
                max_results=20,
            )
            
            if result["success"] and result["data"]:
                all_matches.extend(result["data"]["matches"])
        
        return {
            "stdout": f"Found {len(all_matches)} definitions for '{symbol}'",
            "stderr": "",
            "success": True,
            "data": {
                "definitions": all_matches,
                "symbol": symbol,
                "count": len(all_matches),
            }
        }
    
    @staticmethod
    def find_references(symbol: str, directory: str = ".") -> Dict[str, Any]:
        """
        Find symbol references.
        
        Args:
            symbol: Symbol name to find
            directory: Directory to search
            
        Returns:
            Result dict with references
        """
        # Search for symbol usage
        result = SearchTools.grep_search(
            pattern=f"\\b{symbol}\\b",
            directory=directory,
            case_sensitive=True,
            max_results=100,
        )
        
        if result["success"] and result["data"]:
            return {
                "stdout": f"Found {result['data']['count']} references to '{symbol}'",
                "stderr": "",
                "success": True,
                "data": {
                    "references": result["data"]["matches"],
                    "symbol": symbol,
                    "count": result["data"]["count"],
                }
            }
        
        return result


# Function schemas for tool calling
SEARCH_TOOLS_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "search_codebase",
            "description": "Semantic search across the codebase using embeddings",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Search query",
                    },
                    "file_pattern": {
                        "type": "string",
                        "description": "File pattern to filter results",
                        "default": "*",
                    },
                    "top_k": {
                        "type": "integer",
                        "description": "Number of results to return",
                        "default": 10,
                    }
                },
                "required": ["query"],
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "grep_search",
            "description": "Search for text patterns using grep",
            "parameters": {
                "type": "object",
                "properties": {
                    "pattern": {
                        "type": "string",
                        "description": "Search pattern (regex)",
                    },
                    "directory": {
                        "type": "string",
                        "description": "Directory to search",
                        "default": ".",
                    },
                    "file_pattern": {
                        "type": "string",
                        "description": "File pattern to filter",
                        "default": "*",
                    },
                    "case_sensitive": {
                        "type": "boolean",
                        "description": "Case-sensitive search",
                        "default": True,
                    }
                },
                "required": ["pattern"],
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "find_definition",
            "description": "Find symbol definitions in the codebase",
            "parameters": {
                "type": "object",
                "properties": {
                    "symbol": {
                        "type": "string",
                        "description": "Symbol name to find",
                    },
                    "directory": {
                        "type": "string",
                        "description": "Directory to search",
                        "default": ".",
                    }
                },
                "required": ["symbol"],
            }
        }
    },
]
