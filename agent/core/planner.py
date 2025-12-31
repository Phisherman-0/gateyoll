"""
Planner for breaking down complex tasks.

Implements task decomposition and dependency management.
"""

import logging
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


class StepStatus(Enum):
    """Status of a plan step."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"


@dataclass
class PlanStep:
    """A single step in an execution plan."""
    id: int
    description: str
    tool: Optional[str] = None
    arguments: Optional[Dict[str, Any]] = None
    dependencies: List[int] = None
    status: StepStatus = StepStatus.PENDING
    result: Optional[Dict[str, Any]] = None
    
    def __post_init__(self):
        if self.dependencies is None:
            self.dependencies = []


class Planner:
    """
    Task planner for breaking down complex tasks.
    
    Creates execution plans with dependencies and tracks progress.
    """
    
    def __init__(self, llm_client, config: Optional[Dict[str, Any]] = None):
        """
        Initialize planner.
        
        Args:
            llm_client: LLM client for generating plans
            config: Configuration dict
        """
        self.llm_client = llm_client
        self.config = config or {}
        
        self.max_steps = self.config.get("reasoning", {}).get("planning", {}).get("max_plan_steps", 15)
        self.current_plan: List[PlanStep] = []
    
    def create_plan(self, task: str, context: Optional[str] = None) -> List[PlanStep]:
        """
        Create an execution plan for a task.
        
        Args:
            task: Task description
            context: Optional context information
            
        Returns:
            List of plan steps
        """
        logger.info(f"Creating plan for task: {task}")
        
        # Build planning prompt
        prompt = self._build_planning_prompt(task, context)
        
        try:
            # Get plan from LLM
            messages = [{"role": "user", "content": prompt}]
            response = self.llm_client.chat(messages, temperature=0.3)
            
            # Parse plan from response
            plan = self._parse_plan(response.message.content)
            
            self.current_plan = plan
            logger.info(f"Created plan with {len(plan)} steps")
            
            return plan
            
        except Exception as e:
            logger.error(f"Failed to create plan: {e}")
            # Return simple fallback plan
            return [PlanStep(
                id=1,
                description=task,
                status=StepStatus.PENDING,
            )]
    
    def _build_planning_prompt(self, task: str, context: Optional[str] = None) -> str:
        """Build prompt for plan generation."""
        prompt = f"""You are a task planner. Break down the following task into concrete, actionable steps.

Task: {task}
"""
        
        if context:
            prompt += f"\nContext: {context}\n"
        
        prompt += f"""
Create a step-by-step plan with up to {self.max_steps} steps. For each step:
1. Provide a clear description
2. Identify any dependencies on previous steps
3. Suggest which tool to use (if applicable)

Format your response as a numbered list of steps.
Be specific and actionable.
"""
        
        return prompt
    
    def _parse_plan(self, plan_text: str) -> List[PlanStep]:
        """
        Parse plan from LLM response.
        
        Args:
            plan_text: Plan text from LLM
            
        Returns:
            List of plan steps
        """
        steps = []
        lines = plan_text.strip().split('\n')
        
        step_id = 1
        for line in lines:
            line = line.strip()
            
            # Look for numbered steps
            if line and (line[0].isdigit() or line.startswith('-') or line.startswith('*')):
                # Clean up the line
                description = line.lstrip('0123456789.-*) ').strip()
                
                if description:
                    steps.append(PlanStep(
                        id=step_id,
                        description=description,
                        status=StepStatus.PENDING,
                    ))
                    step_id += 1
        
        # If no steps parsed, create a single step
        if not steps:
            steps = [PlanStep(
                id=1,
                description=plan_text[:200],  # Use first 200 chars
                status=StepStatus.PENDING,
            )]
        
        return steps[:self.max_steps]
    
    def get_next_step(self) -> Optional[PlanStep]:
        """
        Get the next step to execute.
        
        Returns:
            Next pending step with satisfied dependencies, or None
        """
        for step in self.current_plan:
            if step.status != StepStatus.PENDING:
                continue
            
            # Check if dependencies are satisfied
            dependencies_met = all(
                self.current_plan[dep_id - 1].status == StepStatus.COMPLETED
                for dep_id in step.dependencies
                if dep_id <= len(self.current_plan)
            )
            
            if dependencies_met:
                return step
        
        return None
    
    def update_step_status(self, step_id: int, status: StepStatus, result: Optional[Dict[str, Any]] = None):
        """
        Update step status.
        
        Args:
            step_id: Step ID
            status: New status
            result: Optional execution result
        """
        for step in self.current_plan:
            if step.id == step_id:
                step.status = status
                step.result = result
                logger.info(f"Step {step_id} status updated to {status.value}")
                break
    
    def is_plan_complete(self) -> bool:
        """
        Check if plan is complete.
        
        Returns:
            True if all steps are completed or failed
        """
        return all(
            step.status in (StepStatus.COMPLETED, StepStatus.FAILED, StepStatus.SKIPPED)
            for step in self.current_plan
        )
    
    def get_plan_summary(self) -> str:
        """
        Get a summary of the current plan.
        
        Returns:
            Plan summary string
        """
        if not self.current_plan:
            return "No active plan"
        
        summary_lines = ["Current Plan:"]
        for step in self.current_plan:
            status_symbol = {
                StepStatus.PENDING: "⏳",
                StepStatus.IN_PROGRESS: "🔄",
                StepStatus.COMPLETED: "✅",
                StepStatus.FAILED: "❌",
                StepStatus.SKIPPED: "⏭️",
            }.get(step.status, "❓")
            
            summary_lines.append(f"{status_symbol} Step {step.id}: {step.description}")
        
        return "\n".join(summary_lines)
