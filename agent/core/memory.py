"""
Memory system for managing conversation history and context.

Provides short-term and optional long-term memory.
"""

import logging
import json
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class Message:
    """Conversation message."""
    
    def __init__(self, role: str, content: str, metadata: Optional[Dict[str, Any]] = None):
        """
        Initialize message.
        
        Args:
            role: Message role (system, user, assistant, tool)
            content: Message content
            metadata: Optional metadata
        """
        self.role = role
        self.content = content
        self.metadata = metadata or {}
        self.timestamp = datetime.now().isoformat()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dict."""
        return {
            "role": self.role,
            "content": self.content,
            "metadata": self.metadata,
            "timestamp": self.timestamp,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Message":
        """Create from dict."""
        msg = cls(data["role"], data["content"], data.get("metadata"))
        msg.timestamp = data.get("timestamp", datetime.now().isoformat())
        return msg


class Memory:
    """
    Memory system for the agent.
    
    Manages conversation history, context windows, and persistence.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize memory system.
        
        Args:
            config: Configuration dict
        """
        self.config = config or {}
        
        # Memory settings
        self.max_history = self.config.get("memory", {}).get("max_history_messages", 50)
        self.context_window = self.config.get("memory", {}).get("context_window_messages", 20)
        self.summary_threshold = self.config.get("memory", {}).get("memory_summary_threshold", 30)
        
        # Storage
        self.history_file = self.config.get("memory", {}).get("storage", {}).get("history_file", ".agent_history.json")
        
        # Message history
        self.messages: List[Message] = []
        self.summaries: List[str] = []
        
        # Load existing history
        self._load_history()
    
    def add_message(self, role: str, content: str, metadata: Optional[Dict[str, Any]] = None):
        """
        Add a message to history.
        
        Args:
            role: Message role
            content: Message content
            metadata: Optional metadata
        """
        message = Message(role, content, metadata)
        self.messages.append(message)
        
        # Check if we need to summarize
        if len(self.messages) >= self.summary_threshold:
            self._maybe_summarize()
        
        # Trim history if needed
        if len(self.messages) > self.max_history:
            self.messages = self.messages[-self.max_history:]
        
        # Save history
        self._save_history()
    
    def get_context(self, max_messages: Optional[int] = None) -> List[Dict[str, str]]:
        """
        Get recent context for LLM.
        
        Args:
            max_messages: Maximum messages to return (uses context_window if None)
            
        Returns:
            List of message dicts with role and content
        """
        n = max_messages or self.context_window
        recent_messages = self.messages[-n:]
        
        # Convert to LLM format
        context = []
        
        # Add summaries if available
        if self.summaries:
            context.append({
                "role": "system",
                "content": f"Previous conversation summary:\n{self.summaries[-1]}"
            })
        
        # Add recent messages
        for msg in recent_messages:
            context.append({
                "role": msg.role,
                "content": msg.content,
            })
        
        return context
    
    def get_full_history(self) -> List[Message]:
        """
        Get full message history.
        
        Returns:
            List of all messages
        """
        return self.messages.copy()
    
    def clear_history(self):
        """Clear all history."""
        self.messages = []
        self.summaries = []
        self._save_history()
    
    def _maybe_summarize(self):
        """Summarize old messages if threshold reached."""
        # This is a placeholder for summarization logic
        # In a full implementation, you would use the LLM to summarize
        logger.info("Memory threshold reached, consider summarizing old messages")
    
    def _save_history(self):
        """Save history to file."""
        try:
            history_data = {
                "messages": [msg.to_dict() for msg in self.messages],
                "summaries": self.summaries,
            }
            
            with open(self.history_file, 'w') as f:
                json.dump(history_data, f, indent=2)
                
        except Exception as e:
            logger.error(f"Failed to save history: {e}")
    
    def _load_history(self):
        """Load history from file."""
        try:
            if Path(self.history_file).exists():
                with open(self.history_file, 'r') as f:
                    history_data = json.load(f)
                
                self.messages = [Message.from_dict(msg) for msg in history_data.get("messages", [])]
                self.summaries = history_data.get("summaries", [])
                
                logger.info(f"Loaded {len(self.messages)} messages from history")
        except Exception as e:
            logger.error(f"Failed to load history: {e}")
    
    def search_history(self, query: str, max_results: int = 5) -> List[Message]:
        """
        Search message history.
        
        Args:
            query: Search query
            max_results: Maximum results to return
            
        Returns:
            List of matching messages
        """
        query_lower = query.lower()
        matches = []
        
        for msg in self.messages:
            if query_lower in msg.content.lower():
                matches.append(msg)
                if len(matches) >= max_results:
                    break
        
        return matches
