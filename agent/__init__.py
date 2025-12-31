"""
Local AI Coding Agent

A fully local AI coding agent with CLI and VSCode extension support.
Powered by Ollama for local LLM inference.
"""

__version__ = "0.1.0"
__author__ = "Local Agent Team"

from agent.core.agent_controller import AgentController

__all__ = ["AgentController"]
