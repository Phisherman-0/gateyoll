"""Tests for file tools."""

import pytest
from pathlib import Path
import tempfile
import os
from agent.tools.file_tools import FileTools


class TestFileTools:
    """Test file operations."""
    
    def test_read_file(self, tmp_path):
        """Test reading a file."""
        # Create test file
        test_file = tmp_path / "test.txt"
        test_content = "Hello, World!"
        test_file.write_text(test_content)
        
        # Read file
        result = FileTools.read_file(str(test_file))
        
        assert result["success"] is True
        assert result["data"]["content"] == test_content
        assert result["data"]["lines"] == 1
    
    def test_read_nonexistent_file(self):
        """Test reading a file that doesn't exist."""
        result = FileTools.read_file("/nonexistent/file.txt")
        
        assert result["success"] is False
        assert "not found" in result["stderr"].lower()
    
    def test_write_file(self, tmp_path):
        """Test writing a file."""
        test_file = tmp_path / "output.txt"
        test_content = "Test content"
        
        result = FileTools.write_file(str(test_file), test_content)
        
        assert result["success"] is True
        assert test_file.read_text() == test_content
    
    def test_write_file_create_dirs(self, tmp_path):
        """Test writing a file with directory creation."""
        test_file = tmp_path / "subdir" / "output.txt"
        test_content = "Test content"
        
        result = FileTools.write_file(str(test_file), test_content, create_dirs=True)
        
        assert result["success"] is True
        assert test_file.exists()
        assert test_file.read_text() == test_content
    
    def test_list_files(self, tmp_path):
        """Test listing files."""
        # Create test files
        (tmp_path / "file1.txt").write_text("content1")
        (tmp_path / "file2.txt").write_text("content2")
        (tmp_path / "file3.py").write_text("content3")
        
        # List all files
        result = FileTools.list_files(str(tmp_path))
        
        assert result["success"] is True
        assert result["data"]["count"] == 3
        
        # List only .txt files
        result = FileTools.list_files(str(tmp_path), pattern="*.txt")
        
        assert result["success"] is True
        assert result["data"]["count"] == 2
    
    def test_file_exists(self, tmp_path):
        """Test checking file existence."""
        test_file = tmp_path / "exists.txt"
        test_file.write_text("content")
        
        # File exists
        result = FileTools.file_exists(str(test_file))
        assert result["success"] is True
        assert result["data"]["exists"] is True
        
        # File doesn't exist
        result = FileTools.file_exists(str(tmp_path / "nonexistent.txt"))
        assert result["success"] is True
        assert result["data"]["exists"] is False
    
    def test_get_file_info(self, tmp_path):
        """Test getting file information."""
        test_file = tmp_path / "info.txt"
        test_content = "Test content"
        test_file.write_text(test_content)
        
        result = FileTools.get_file_info(str(test_file))
        
        assert result["success"] is True
        assert result["data"]["name"] == "info.txt"
        assert result["data"]["size"] == len(test_content)
        assert result["data"]["is_file"] is True
