"""
Patch/diff tools for applying code changes.

Provides tools for creating and applying unified diffs.
"""

import logging
import difflib
from pathlib import Path
from typing import Dict, Any
from unidiff import PatchSet

logger = logging.getLogger(__name__)


class PatchTools:
    """Tools for patch/diff operations."""
    
    @staticmethod
    def apply_patch(path: str, diff: str) -> Dict[str, Any]:
        """
        Apply a unified diff patch to a file.
        
        Args:
            path: File path
            diff: Unified diff string
            
        Returns:
            Result dict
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
            
            # Read original content
            with open(file_path, 'r', encoding='utf-8') as f:
                original = f.read()
            
            # Parse patch
            try:
                patchset = PatchSet(diff)
            except Exception as e:
                return {
                    "stdout": "",
                    "stderr": f"Invalid patch format: {e}",
                    "success": False,
                    "data": None,
                }
            
            # Apply patch
            lines = original.split('\n')
            
            for patched_file in patchset:
                for hunk in patched_file:
                    # Apply hunk
                    target_line = hunk.target_start - 1
                    
                    # Remove old lines
                    for _ in range(hunk.target_length):
                        if target_line < len(lines):
                            lines.pop(target_line)
                    
                    # Add new lines
                    new_lines = [line.value.rstrip('\n') for line in hunk if line.is_added]
                    for i, new_line in enumerate(new_lines):
                        lines.insert(target_line + i, new_line)
            
            # Write patched content
            patched_content = '\n'.join(lines)
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(patched_content)
            
            return {
                "stdout": f"Applied patch to {path}",
                "stderr": "",
                "success": True,
                "data": {
                    "path": str(file_path),
                    "original_size": len(original),
                    "patched_size": len(patched_content),
                }
            }
            
        except Exception as e:
            logger.error(f"Error applying patch to {path}: {e}")
            return {
                "stdout": "",
                "stderr": str(e),
                "success": False,
                "data": None,
            }
    
    @staticmethod
    def create_patch(path: str, old_content: str, new_content: str) -> Dict[str, Any]:
        """
        Create a unified diff patch.
        
        Args:
            path: File path (for patch header)
            old_content: Original content
            new_content: New content
            
        Returns:
            Result dict with diff
        """
        try:
            old_lines = old_content.split('\n')
            new_lines = new_content.split('\n')
            
            diff = difflib.unified_diff(
                old_lines,
                new_lines,
                fromfile=f"a/{path}",
                tofile=f"b/{path}",
                lineterm='',
            )
            
            diff_str = '\n'.join(diff)
            
            return {
                "stdout": f"Created patch for {path}",
                "stderr": "",
                "success": True,
                "data": {
                    "diff": diff_str,
                    "path": path,
                    "changes": len([line for line in diff_str.split('\n') if line.startswith(('+', '-'))]),
                }
            }
            
        except Exception as e:
            logger.error(f"Error creating patch for {path}: {e}")
            return {
                "stdout": "",
                "stderr": str(e),
                "success": False,
                "data": None,
            }
    
    @staticmethod
    def validate_patch(path: str, diff: str) -> Dict[str, Any]:
        """
        Validate that a patch can be applied.
        
        Args:
            path: File path
            diff: Unified diff string
            
        Returns:
            Result dict with validation status
        """
        try:
            file_path = Path(path).resolve()
            
            if not file_path.exists():
                return {
                    "stdout": "",
                    "stderr": f"File not found: {path}",
                    "success": False,
                    "data": {"valid": False, "reason": "File not found"}
                }
            
            # Try to parse patch
            try:
                patchset = PatchSet(diff)
            except Exception as e:
                return {
                    "stdout": "",
                    "stderr": "",
                    "success": True,
                    "data": {"valid": False, "reason": f"Invalid patch format: {e}"}
                }
            
            # Check if patch applies cleanly
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            lines = content.split('\n')
            
            for patched_file in patchset:
                for hunk in patched_file:
                    target_line = hunk.target_start - 1
                    
                    # Check if target lines exist
                    if target_line + hunk.target_length > len(lines):
                        return {
                            "stdout": "",
                            "stderr": "",
                            "success": True,
                            "data": {"valid": False, "reason": "Patch extends beyond file"}
                        }
            
            return {
                "stdout": f"Patch is valid for {path}",
                "stderr": "",
                "success": True,
                "data": {"valid": True, "reason": "Patch can be applied"}
            }
            
        except Exception as e:
            logger.error(f"Error validating patch for {path}: {e}")
            return {
                "stdout": "",
                "stderr": str(e),
                "success": False,
                "data": None,
            }


# Function schemas for tool calling
PATCH_TOOLS_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "apply_patch",
            "description": "Apply a unified diff patch to a file",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Path to the file to patch",
                    },
                    "diff": {
                        "type": "string",
                        "description": "Unified diff string",
                    }
                },
                "required": ["path", "diff"],
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "create_patch",
            "description": "Create a unified diff patch between old and new content",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "File path (for patch header)",
                    },
                    "old_content": {
                        "type": "string",
                        "description": "Original content",
                    },
                    "new_content": {
                        "type": "string",
                        "description": "New content",
                    }
                },
                "required": ["path", "old_content", "new_content"],
            }
        }
    },
]
