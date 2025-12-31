"""
Git tools for version control operations.

Provides tools for Git operations like diff, status, commit, and patch.
"""

import logging
import subprocess
from pathlib import Path
from typing import Dict, Any, Optional, List
import git

logger = logging.getLogger(__name__)


class GitTools:
    """Tools for Git operations."""
    
    def __init__(self, repo_path: str = "."):
        """
        Initialize Git tools.
        
        Args:
            repo_path: Path to Git repository
        """
        self.repo_path = Path(repo_path).resolve()
        try:
            self.repo = git.Repo(self.repo_path, search_parent_directories=True)
        except git.InvalidGitRepositoryError:
            self.repo = None
            logger.warning(f"Not a git repository: {repo_path}")
    
    def git_diff(self, staged: bool = False, file_path: Optional[str] = None) -> Dict[str, Any]:
        """
        Get git diff output.
        
        Args:
            staged: Show staged changes
            file_path: Specific file to diff
            
        Returns:
            Result dict with diff output
        """
        if not self.repo:
            return {
                "stdout": "",
                "stderr": "Not a git repository",
                "success": False,
                "data": None,
            }
        
        try:
            if staged:
                diff = self.repo.git.diff('--cached', file_path or '')
            else:
                diff = self.repo.git.diff(file_path or '')
            
            return {
                "stdout": diff,
                "stderr": "",
                "success": True,
                "data": {
                    "diff": diff,
                    "staged": staged,
                    "file": file_path,
                }
            }
            
        except Exception as e:
            logger.error(f"Error getting git diff: {e}")
            return {
                "stdout": "",
                "stderr": str(e),
                "success": False,
                "data": None,
            }
    
    def git_status(self) -> Dict[str, Any]:
        """
        Get git status.
        
        Returns:
            Result dict with status information
        """
        if not self.repo:
            return {
                "stdout": "",
                "stderr": "Not a git repository",
                "success": False,
                "data": None,
            }
        
        try:
            status = self.repo.git.status('--short')
            
            # Parse status
            modified = []
            added = []
            deleted = []
            untracked = []
            
            for line in status.split('\n'):
                if not line:
                    continue
                
                status_code = line[:2]
                file_path = line[3:]
                
                if status_code.strip() == 'M':
                    modified.append(file_path)
                elif status_code.strip() == 'A':
                    added.append(file_path)
                elif status_code.strip() == 'D':
                    deleted.append(file_path)
                elif status_code.strip() == '??':
                    untracked.append(file_path)
            
            return {
                "stdout": status,
                "stderr": "",
                "success": True,
                "data": {
                    "status": status,
                    "modified": modified,
                    "added": added,
                    "deleted": deleted,
                    "untracked": untracked,
                    "clean": len(modified) + len(added) + len(deleted) + len(untracked) == 0,
                }
            }
            
        except Exception as e:
            logger.error(f"Error getting git status: {e}")
            return {
                "stdout": "",
                "stderr": str(e),
                "success": False,
                "data": None,
            }
    
    def git_commit(self, message: str, files: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Create a git commit.
        
        Args:
            message: Commit message
            files: Specific files to commit (None for all staged)
            
        Returns:
            Result dict
        """
        if not self.repo:
            return {
                "stdout": "",
                "stderr": "Not a git repository",
                "success": False,
                "data": None,
            }
        
        try:
            # Stage files if specified
            if files:
                self.repo.index.add(files)
            
            # Create commit
            commit = self.repo.index.commit(message)
            
            return {
                "stdout": f"Created commit {commit.hexsha[:7]}: {message}",
                "stderr": "",
                "success": True,
                "data": {
                    "commit_hash": commit.hexsha,
                    "message": message,
                    "files": files or [],
                }
            }
            
        except Exception as e:
            logger.error(f"Error creating commit: {e}")
            return {
                "stdout": "",
                "stderr": str(e),
                "success": False,
                "data": None,
            }
    
    def git_apply_patch(self, diff: str) -> Dict[str, Any]:
        """
        Apply a patch to the repository.
        
        Args:
            diff: Unified diff string
            
        Returns:
            Result dict
        """
        if not self.repo:
            return {
                "stdout": "",
                "stderr": "Not a git repository",
                "success": False,
                "data": None,
            }
        
        try:
            # Apply patch using git apply
            self.repo.git.apply(diff, input=diff)
            
            return {
                "stdout": "Applied patch successfully",
                "stderr": "",
                "success": True,
                "data": {
                    "patch_applied": True,
                }
            }
            
        except Exception as e:
            logger.error(f"Error applying patch: {e}")
            return {
                "stdout": "",
                "stderr": str(e),
                "success": False,
                "data": None,
            }
    
    def git_log(self, n: int = 10) -> Dict[str, Any]:
        """
        Get recent commit history.
        
        Args:
            n: Number of commits to retrieve
            
        Returns:
            Result dict with commit history
        """
        if not self.repo:
            return {
                "stdout": "",
                "stderr": "Not a git repository",
                "success": False,
                "data": None,
            }
        
        try:
            commits = []
            for commit in list(self.repo.iter_commits())[:n]:
                commits.append({
                    "hash": commit.hexsha,
                    "short_hash": commit.hexsha[:7],
                    "message": commit.message.strip(),
                    "author": str(commit.author),
                    "date": commit.committed_datetime.isoformat(),
                })
            
            return {
                "stdout": f"Retrieved {len(commits)} commits",
                "stderr": "",
                "success": True,
                "data": {
                    "commits": commits,
                    "count": len(commits),
                }
            }
            
        except Exception as e:
            logger.error(f"Error getting git log: {e}")
            return {
                "stdout": "",
                "stderr": str(e),
                "success": False,
                "data": None,
            }


# Function schemas for tool calling
GIT_TOOLS_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "git_diff",
            "description": "Get git diff output",
            "parameters": {
                "type": "object",
                "properties": {
                    "staged": {
                        "type": "boolean",
                        "description": "Show staged changes",
                        "default": False,
                    },
                    "file_path": {
                        "type": "string",
                        "description": "Specific file to diff",
                    }
                },
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "git_status",
            "description": "Get git repository status",
            "parameters": {
                "type": "object",
                "properties": {},
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "git_commit",
            "description": "Create a git commit",
            "parameters": {
                "type": "object",
                "properties": {
                    "message": {
                        "type": "string",
                        "description": "Commit message",
                    },
                    "files": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Files to commit",
                    }
                },
                "required": ["message"],
            }
        }
    },
]
