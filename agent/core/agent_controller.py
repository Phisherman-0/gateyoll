"""
Main agent controller orchestrating all components.

Coordinates reasoning, planning, tools, and memory.
"""

import logging
import toml
from pathlib import Path
from typing import Dict, Any, Optional, List
from agent.models.ollama_client import OllamaClient
from agent.models.embeddings_client import EmbeddingsClient
from agent.core.tool_dispatcher import ToolDispatcher
from agent.core.memory import Memory
from agent.core.planner import Planner
from agent.core.reasoning_loop import ReasoningLoop

logger = logging.getLogger(__name__)


class AgentController:
    """
    Main controller for the AI coding agent.
    
    Orchestrates all components: LLM, tools, memory, planning, and reasoning.
    """
    
    def __init__(self, config_path: str = "agent.toml"):
        """
        Initialize agent controller.
        
        Args:
            config_path: Path to configuration file
        """
        # Load configuration
        self.config = self._load_config(config_path)
        
        # Initialize logging
        self._setup_logging()
        
        logger.info("Initializing Local AI Coding Agent...")
        
        # Initialize LLM client
        self.llm_client = self._init_llm_client()
        
        # Initialize embeddings client
        self.embeddings_client = self._init_embeddings_client()
        
        # Initialize memory
        self.memory = Memory(config=self.config)
        
        # Initialize tool dispatcher
        self.tool_dispatcher = ToolDispatcher(
            config=self.config,
            embeddings_client=self.embeddings_client,
        )
        
        # Initialize planner
        self.planner = Planner(
            llm_client=self.llm_client,
            config=self.config,
        )
        
        # Initialize reasoning loop
        self.reasoning_loop = ReasoningLoop(
            llm_client=self.llm_client,
            tool_dispatcher=self.tool_dispatcher,
            memory=self.memory,
            config=self.config,
        )
        
        logger.info("Agent initialized successfully")
    
    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """Load configuration from TOML file."""
        try:
            config_file = Path(config_path)
            if config_file.exists():
                with open(config_file, 'r') as f:
                    config = toml.load(f)
                logger.info(f"Loaded configuration from {config_path}")
                return config
            else:
                logger.warning(f"Config file not found: {config_path}, using defaults")
                return {}
        except Exception as e:
            logger.error(f"Error loading config: {e}")
            return {}
    
    def _setup_logging(self):
        """Setup logging configuration."""
        log_config = self.config.get("logging", {})
        log_level = log_config.get("level", "INFO")
        log_file = log_config.get("file", ".agent.log")
        
        # Configure root logger
        logging.basicConfig(
            level=getattr(logging, log_level),
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler() if log_config.get("console_output", True) else logging.NullHandler(),
            ]
        )
    
    def _init_llm_client(self) -> OllamaClient:
        """Initialize LLM client."""
        model_config = self.config.get("models", {})
        ollama_config = self.config.get("ollama", {})
        
        client = OllamaClient(
            host=ollama_config.get("host", "http://localhost:11434"),
            model=model_config.get("primary_model", "gemma2:2b"),
            timeout=ollama_config.get("timeout", 120),
            max_retries=ollama_config.get("max_retries", 3),
        )
        
        # Check if Ollama is running
        if not client.check_health():
            logger.warning("Ollama server is not running. Please start Ollama to use the agent.")
        else:
            logger.info(f"Connected to Ollama at {ollama_config.get('host')}")
        
        return client
    
    def _init_embeddings_client(self) -> Optional[EmbeddingsClient]:
        """Initialize embeddings client."""
        try:
            model_config = self.config.get("models", {})
            search_config = self.config.get("search", {})
            ollama_config = self.config.get("ollama", {})
            
            client = EmbeddingsClient(
                host=ollama_config.get("host", "http://localhost:11434"),
                model=model_config.get("embedding_model", "nomic-embed-text"),
                index_dir=search_config.get("index_directory", ".agent_index"),
            )
            
            logger.info("Embeddings client initialized")
            return client
        except ImportError as e:
            logger.warning(
                f"Embeddings dependencies not installed: {e}. "
                "Semantic search will be disabled. "
                "Install with: pip install -r requirements-optional.txt"
            )
            return None
        except Exception as e:
            logger.warning(f"Failed to initialize embeddings client: {e}")
            return None
    
    def chat(self, message: str, use_planning: bool = True) -> str:
        """
        Process a chat message.
        
        Args:
            message: User message
            use_planning: Whether to use planning for complex tasks
            
        Returns:
            Agent response
        """
        logger.info(f"Processing message: {message[:100]}...")
        
        # Add user message to memory
        self.memory.add_message("user", message)
        
        try:
            # Decide if we need planning
            if use_planning and self._should_plan(message):
                # Create a plan
                plan = self.planner.create_plan(message)
                
                # Execute plan step by step
                response = self._execute_plan(plan)
            else:
                # Use reasoning loop directly
                result = self.reasoning_loop.run(message)
                response = result["answer"]
            
            # Add assistant response to memory
            self.memory.add_message("assistant", response)
            
            return response
            
        except Exception as e:
            logger.error(f"Error processing message: {e}")
            error_response = f"I encountered an error: {str(e)}"
            self.memory.add_message("assistant", error_response)
            return error_response
    
    def _should_plan(self, message: str) -> bool:
        """Determine if message requires planning."""
        # Simple heuristic: plan for complex tasks
        planning_keywords = [
            "create", "build", "implement", "refactor", "migrate",
            "setup", "configure", "deploy", "multiple", "several"
        ]
        
        message_lower = message.lower()
        return any(keyword in message_lower for keyword in planning_keywords)
    
    def _execute_plan(self, plan: List) -> str:
        """Execute a plan step by step."""
        results = []
        
        for step in plan:
            logger.info(f"Executing step {step.id}: {step.description}")
            
            # Use reasoning loop for each step
            result = self.reasoning_loop.run(step.description)
            
            # Update step status
            from agent.core.planner import StepStatus
            if result["success"]:
                self.planner.update_step_status(step.id, StepStatus.COMPLETED, result)
                results.append(f"✅ {step.description}")
            else:
                self.planner.update_step_status(step.id, StepStatus.FAILED, result)
                results.append(f"❌ {step.description}")
        
        # Generate summary
        summary = f"Plan execution complete:\n" + "\n".join(results)
        return summary
    
    def index_codebase(self, directory: str = "."):
        """
        Index codebase for semantic search.
        
        Args:
            directory: Root directory to index
        """
        if not self.embeddings_client:
            logger.warning("Embeddings client not available")
            return
        
        search_config = self.config.get("search", {})
        include_patterns = search_config.get("include_patterns", ["**/*.py"])
        exclude_patterns = search_config.get("exclude_patterns", ["**/node_modules/**"])
        
        logger.info(f"Indexing codebase in {directory}...")
        
        self.embeddings_client.index_directory(
            directory=directory,
            include_patterns=include_patterns,
            exclude_patterns=exclude_patterns,
        )
        
        logger.info("Indexing complete")
    
    def get_status(self) -> Dict[str, Any]:
        """
        Get agent status.
        
        Returns:
            Status dict
        """
        return {
            "ollama_connected": self.llm_client.check_health(),
            "available_models": self.llm_client.list_models(),
            "enabled_tools": self.tool_dispatcher.list_enabled_tools(),
            "memory_size": len(self.memory.messages),
            "indexed_documents": len(self.embeddings_client.documents) if self.embeddings_client else 0,
        }
