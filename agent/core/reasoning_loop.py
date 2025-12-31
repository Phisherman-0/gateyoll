"""
Reasoning loop implementing the ReAct pattern.

Implements observe-think-act cycle for multi-step task execution.
"""

import logging
from typing import Dict, Any, Optional, List
from enum import Enum

logger = logging.getLogger(__name__)


class ReasoningState(Enum):
    """State of the reasoning loop."""
    OBSERVING = "observing"
    THINKING = "thinking"
    ACTING = "acting"
    REFLECTING = "reflecting"
    COMPLETED = "completed"
    FAILED = "failed"


class ReasoningLoop:
    """
    ReAct (Reasoning + Acting) loop for the agent.
    
    Implements the observe-think-act cycle with self-reflection.
    """
    
    def __init__(
        self,
        llm_client,
        tool_dispatcher,
        memory,
        config: Optional[Dict[str, Any]] = None,
    ):
        """
        Initialize reasoning loop.
        
        Args:
            llm_client: LLM client for reasoning
            tool_dispatcher: Tool dispatcher for actions
            memory: Memory system
            config: Configuration dict
        """
        self.llm_client = llm_client
        self.tool_dispatcher = tool_dispatcher
        self.memory = memory
        self.config = config or {}
        
        # Reasoning settings
        self.max_iterations = self.config.get("reasoning", {}).get("max_iterations", 10)
        self.enable_reflection = self.config.get("reasoning", {}).get("enable_reflection", True)
        self.show_thinking = self.config.get("ui", {}).get("show_thinking", False)
        
        # State
        self.state = ReasoningState.OBSERVING
        self.iteration = 0
        self.task = ""
        self.observations = []
        self.actions_taken = []
    
    def run(self, task: str, context: Optional[List[Dict[str, str]]] = None) -> Dict[str, Any]:
        """
        Run the reasoning loop for a task.
        
        Args:
            task: Task to accomplish
            context: Optional conversation context
            
        Returns:
            Result dict with final answer and execution trace
        """
        logger.info(f"Starting reasoning loop for task: {task}")
        
        self.task = task
        self.iteration = 0
        self.observations = []
        self.actions_taken = []
        self.state = ReasoningState.OBSERVING
        
        # Get context from memory if not provided
        if context is None:
            context = self.memory.get_context()
        
        # Add task to context
        context.append({"role": "user", "content": task})
        
        # Check if this is a simple conversational query
        if self._is_simple_query(task):
            logger.info("Detected simple query, providing direct response")
            try:
                response = self.llm_client.chat(
                    messages=context,
                    temperature=0.7,
                )
                return {
                    "answer": response.message.content,
                    "iterations": 0,
                    "actions_taken": [],
                    "observations": [],
                    "success": True,
                }
            except Exception as e:
                logger.error(f"Error in simple response: {e}")
                # Fall through to reasoning loop
        
        # Main reasoning loop
        while self.iteration < self.max_iterations and self.state not in (ReasoningState.COMPLETED, ReasoningState.FAILED):
            self.iteration += 1
            logger.info(f"Iteration {self.iteration}/{self.max_iterations}, State: {self.state.value}")
            
            # Think: Generate reasoning and decide on action
            thought, action = self._think(context)
            
            if self.show_thinking:
                logger.info(f"Thought: {thought}")
            
            # Act: Execute action if needed
            if action:
                observation = self._act(action)
                self.observations.append(observation)
                
                # Add observation to context
                context.append({
                    "role": "assistant",
                    "content": f"Action: {action['tool']}\nObservation: {observation}"
                })
            else:
                # No action needed, task is complete
                self.state = ReasoningState.COMPLETED
                break
            
            # Reflect: Check if we should continue
            if self.enable_reflection:
                should_continue = self._reflect(context)
                if not should_continue:
                    self.state = ReasoningState.COMPLETED
                    break
        
        # Generate final answer
        final_answer = self._generate_final_answer(context)
        
        return {
            "answer": final_answer,
            "iterations": self.iteration,
            "actions_taken": self.actions_taken,
            "observations": self.observations,
            "success": self.state == ReasoningState.COMPLETED,
        }
    
    def _think(self, context: List[Dict[str, str]]) -> tuple[str, Optional[Dict[str, Any]]]:
        """
        Think step: Generate reasoning and decide on action.
        
        Args:
            context: Conversation context
            
        Returns:
            Tuple of (thought, action)
        """
        # Build thinking prompt
        prompt = self._build_thinking_prompt()
        
        # Add prompt to context
        thinking_context = context + [{"role": "system", "content": prompt}]
        
        # Get available tools
        tool_schemas = self.tool_dispatcher.get_tool_schemas()
        
        try:
            # Get response from LLM with function calling
            response = self.llm_client.chat(
                messages=thinking_context,
                functions=tool_schemas,
                temperature=0.7,
            )
            
            thought = response.message.content
            
            # Check if LLM wants to call a function
            if response.function_call:
                action = {
                    "tool": response.function_call.name,
                    "arguments": response.function_call.arguments,
                }
                return thought, action
            else:
                # No function call, task might be complete
                return thought, None
                
        except Exception as e:
            logger.error(f"Error in thinking step: {e}")
            # Try without function calling as fallback
            try:
                logger.info("Retrying without function calling")
                response = self.llm_client.chat(
                    messages=thinking_context,
                    temperature=0.7,
                )
                return response.message.content, None
            except Exception as fallback_error:
                logger.error(f"Fallback also failed: {fallback_error}")
                return f"Error: {e}", None
    
    def _act(self, action: Dict[str, Any]) -> str:
        """
        Act step: Execute tool action.
        
        Args:
            action: Action dict with tool and arguments
            
        Returns:
            Observation string
        """
        tool_name = action["tool"]
        arguments = action["arguments"]
        
        logger.info(f"Executing action: {tool_name}")
        
        # Execute tool
        result = self.tool_dispatcher.execute_tool(tool_name, arguments)
        
        # Record action
        self.actions_taken.append({
            "tool": tool_name,
            "arguments": arguments,
            "result": result,
        })
        
        # Format observation
        if result["success"]:
            observation = result["stdout"] or str(result.get("data", ""))
        else:
            observation = f"Error: {result['stderr']}"
        
        return observation
    
    def _reflect(self, context: List[Dict[str, str]]) -> bool:
        """
        Reflect step: Check if we should continue.
        
        Args:
            context: Conversation context
            
        Returns:
            True if should continue, False if task is complete
        """
        # Simple reflection: check if we've made progress
        if len(self.observations) > 0:
            last_observation = self.observations[-1]
            
            # If last action failed, we might need to try a different approach
            if "Error" in last_observation:
                logger.warning("Last action failed, continuing to find alternative")
                return True
            
            # Check if task seems complete
            if any(word in last_observation.lower() for word in ["success", "complete", "done", "created", "wrote"]):
                logger.info("Task appears complete based on observation")
                return False
        
        return True
    
    def _generate_final_answer(self, context: List[Dict[str, str]]) -> str:
        """
        Generate final answer based on execution.
        
        Args:
            context: Conversation context
            
        Returns:
            Final answer string
        """
        # Build summary prompt
        summary_prompt = f"""Based on the actions taken and observations, provide a concise summary of what was accomplished for the task: "{self.task}"

Include:
1. What was done
2. Key results
3. Any relevant output or files created

Be concise and factual."""
        
        context.append({"role": "system", "content": summary_prompt})
        
        try:
            response = self.llm_client.chat(messages=context, temperature=0.3)
            return response.message.content
        except Exception as e:
            logger.error(f"Error generating final answer: {e}")
            return f"Task completed with {len(self.actions_taken)} actions taken."
    
    def _build_thinking_prompt(self) -> str:
        """Build prompt for thinking step."""
        return """You are a helpful AI coding assistant. Think step by step about the task and decide what action to take next.

You have access to various tools for file operations, code execution, searching, and Git operations.

If you can answer the question or complete the task directly, do so without calling a tool.
If you need to use a tool, call the appropriate function.
If the task is complete, respond without calling any tool.

Be efficient and avoid unnecessary tool calls."""
    
    def _is_simple_query(self, query: str) -> bool:
        """
        Check if query is a simple conversational message.
        
        Args:
            query: User query
            
        Returns:
            True if simple query, False if requires tools
        """
        query_lower = query.lower().strip()
        
        # Simple greetings
        simple_patterns = [
            "hi", "hello", "hey", "greetings",
            "how are you", "what's up", "sup",
            "good morning", "good afternoon", "good evening",
            "thanks", "thank you", "bye", "goodbye",
        ]
        
        # Check if query is just a greeting
        if query_lower in simple_patterns:
            return True
        
        # Check if query starts with greeting
        for pattern in simple_patterns:
            if query_lower.startswith(pattern) and len(query_lower) < 50:
                return True
        
        # Simple questions about the agent itself
        agent_questions = [
            "who are you", "what are you", "what can you do",
            "how do you work", "what is your name",
            "help", "what are your capabilities",
        ]
        
        if query_lower in agent_questions:
            return True
        
        return False

