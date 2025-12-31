"""
Rich TUI-based CLI interface for the agent.

Provides modern terminal interface with syntax highlighting and streaming.
"""

import sys
import logging
from typing import Optional
import click
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from rich.live import Live
from rich.layout import Layout
from rich.text import Text
from rich.prompt import Prompt
from rich.syntax import Syntax
from rich.table import Table
from rich import box
from agent.core.agent_controller import AgentController

logger = logging.getLogger(__name__)


class AgentCLI:
    """CLI interface for the agent."""
    
    def __init__(self, config_path: str = "agent.toml"):
        """
        Initialize CLI.
        
        Args:
            config_path: Path to configuration file
        """
        self.console = Console()
        self.agent = None
        self.config_path = config_path
        
    def initialize_agent(self):
        """Initialize the agent controller."""
        with self.console.status("[bold cyan]Initializing agent...", spinner="dots"):
            try:
                self.agent = AgentController(config_path=self.config_path)
                self.console.print("✅ [bold green]Agent initialized successfully!")
                
                # Show status
                status = self.agent.get_status()
                if not status["ollama_connected"]:
                    self.console.print(
                        "[bold yellow]⚠️  Warning: Ollama server not running. Please start Ollama to use the agent.",
                        style="yellow"
                    )
                else:
                    self.console.print(f"[green]Connected to Ollama with {len(status['available_models'])} models")
                
            except Exception as e:
                self.console.print(f"[bold red]❌ Failed to initialize agent: {e}")
                sys.exit(1)
    
    def show_welcome(self):
        """Display welcome message."""
        welcome_text = """
# 🤖 Local AI Coding Agent

A fully local AI coding assistant powered by Ollama.

**Commands:**
- Type your request naturally
- `/help` - Show help
- `/status` - Show agent status
- `/index` - Index current directory
- `/clear` - Clear conversation history
- `/quit` or `q` - Exit

**Examples:**
- "Create a Python web server"
- "Refactor this function to use async/await"
- "Find all TODO comments in the codebase"
"""
        
        self.console.print(Panel(
            Markdown(welcome_text),
            title="[bold cyan]Welcome",
            border_style="cyan",
            box=box.ROUNDED,
        ))
    
    def show_help(self):
        """Display help information."""
        table = Table(title="Available Commands", box=box.ROUNDED)
        table.add_column("Command", style="cyan", no_wrap=True)
        table.add_column("Description", style="white")
        
        commands = [
            ("/help", "Show this help message"),
            ("/status", "Show agent status and configuration"),
            ("/index [dir]", "Index directory for semantic search"),
            ("/clear", "Clear conversation history"),
            ("/tools", "List available tools"),
            ("/quit, q", "Exit the agent"),
        ]
        
        for cmd, desc in commands:
            table.add_row(cmd, desc)
        
        self.console.print(table)
    
    def show_status(self):
        """Display agent status."""
        status = self.agent.get_status()
        
        table = Table(title="Agent Status", box=box.ROUNDED)
        table.add_column("Property", style="cyan")
        table.add_column("Value", style="white")
        
        table.add_row("Ollama Connected", "✅ Yes" if status["ollama_connected"] else "❌ No")
        table.add_row("Available Models", str(len(status["available_models"])))
        table.add_row("Enabled Tools", str(len(status["enabled_tools"])))
        table.add_row("Memory Size", f"{status['memory_size']} messages")
        table.add_row("Indexed Documents", str(status["indexed_documents"]))
        
        self.console.print(table)
        
        if status["available_models"]:
            self.console.print("\n[bold]Available Models:[/bold]")
            for model in status["available_models"][:5]:  # Show first 5
                self.console.print(f"  • {model}")
    
    def show_tools(self):
        """Display available tools."""
        tools = self.agent.tool_dispatcher.list_enabled_tools()
        
        table = Table(title="Available Tools", box=box.ROUNDED)
        table.add_column("#", style="cyan", width=4)
        table.add_column("Tool Name", style="white")
        
        for i, tool in enumerate(tools, 1):
            table.add_row(str(i), tool)
        
        self.console.print(table)
    
    def process_command(self, user_input: str) -> bool:
        """
        Process user command.
        
        Args:
            user_input: User input string
            
        Returns:
            True to continue, False to exit
        """
        # Handle special commands
        if user_input.lower() in ["/quit", "q", "exit"]:
            return False
        
        if user_input == "/help":
            self.show_help()
            return True
        
        if user_input == "/status":
            self.show_status()
            return True
        
        if user_input == "/tools":
            self.show_tools()
            return True
        
        if user_input == "/clear":
            self.agent.memory.clear_history()
            self.console.print("[green]✅ Conversation history cleared")
            return True
        
        if user_input.startswith("/index"):
            parts = user_input.split()
            directory = parts[1] if len(parts) > 1 else "."
            
            with self.console.status(f"[bold cyan]Indexing {directory}...", spinner="dots"):
                self.agent.index_codebase(directory)
            
            self.console.print(f"[green]✅ Indexed {directory}")
            return True
        
        # Process as agent query
        self.process_query(user_input)
        return True
    
    def process_query(self, query: str):
        """
        Process user query with the agent.
        
        Args:
            query: User query
        """
        # Show user message
        self.console.print(Panel(
            query,
            title="[bold blue]You",
            border_style="blue",
            box=box.ROUNDED,
        ))
        
        # Get response from agent
        try:
            with self.console.status("[bold cyan]Thinking...", spinner="dots"):
                response = self.agent.chat(query)
            
            # Display response
            self.console.print(Panel(
                Markdown(response),
                title="[bold green]🤖 Agent",
                border_style="green",
                box=box.ROUNDED,
            ))
            
        except KeyboardInterrupt:
            self.console.print("\n[yellow]⚠️  Interrupted")
        except Exception as e:
            self.console.print(f"[bold red]❌ Error: {e}")
            logger.error(f"Error processing query: {e}", exc_info=True)
    
    def run(self):
        """Run the CLI interface."""
        self.show_welcome()
        self.initialize_agent()
        
        # Main loop
        while True:
            try:
                # Get user input
                user_input = Prompt.ask("\n[bold cyan]You", default="").strip()
                
                if not user_input:
                    continue
                
                # Process command
                should_continue = self.process_command(user_input)
                
                if not should_continue:
                    self.console.print("[bold cyan]👋 Goodbye!")
                    break
                    
            except KeyboardInterrupt:
                self.console.print("\n[bold cyan]👋 Goodbye!")
                break
            except EOFError:
                break
            except Exception as e:
                self.console.print(f"[bold red]❌ Error: {e}")
                logger.error(f"Error in main loop: {e}", exc_info=True)


@click.command()
@click.option('--config', default='agent.toml', help='Path to configuration file')
@click.option('--index', is_flag=True, help='Index codebase on startup')
@click.option('--directory', default='.', help='Directory to index')
def main(config: str, index: bool, directory: str):
    """
    Local AI Coding Agent CLI.
    
    A fully local AI coding assistant powered by Ollama.
    """
    cli = AgentCLI(config_path=config)
    
    # Index if requested
    if index:
        console = Console()
        console.print(f"[cyan]Indexing {directory}...")
        cli.initialize_agent()
        cli.agent.index_codebase(directory)
        console.print("[green]✅ Indexing complete")
        return
    
    # Run interactive mode
    cli.run()


if __name__ == "__main__":
    main()
