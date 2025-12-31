"""
Ollama client for local LLM inference.

Provides abstraction layer for Ollama API with support for:
- Multiple models
- Streaming responses
- Function calling via JSON schema
- Error handling and retries
"""

import json
import logging
from typing import Any, Dict, List, Optional, Iterator, Union
import httpx
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)


class Message(BaseModel):
    """Chat message."""
    role: str = Field(..., description="Role: system, user, or assistant")
    content: str = Field(..., description="Message content")


class FunctionCall(BaseModel):
    """Function call from the model."""
    name: str
    arguments: Dict[str, Any]


class ChatResponse(BaseModel):
    """Response from chat completion."""
    message: Message
    done: bool = False
    function_call: Optional[FunctionCall] = None


class OllamaClient:
    """
    Client for interacting with Ollama API.
    
    Supports chat completions, streaming, and function calling.
    """
    
    def __init__(
        self,
        host: str = "http://localhost:11434",
        model: str = "qwen2.5-coder:7b",
        timeout: int = 120,
        max_retries: int = 3,
    ):
        """
        Initialize Ollama client.
        
        Args:
            host: Ollama server URL
            model: Default model name
            timeout: Request timeout in seconds
            max_retries: Maximum retry attempts
        """
        self.host = host.rstrip("/")
        self.model = model
        self.timeout = timeout
        self.max_retries = max_retries
        self.client = httpx.Client(timeout=timeout)
        
    def __del__(self):
        """Cleanup HTTP client."""
        if hasattr(self, 'client'):
            self.client.close()
    
    def chat(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        temperature: float = 0.7,
        top_p: float = 0.9,
        top_k: int = 40,
        num_predict: int = 2048,
        functions: Optional[List[Dict[str, Any]]] = None,
        stream: bool = False,
    ) -> Union[ChatResponse, Iterator[str]]:
        """
        Send chat completion request.
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            model: Model name (uses default if None)
            temperature: Sampling temperature
            top_p: Nucleus sampling parameter
            top_k: Top-k sampling parameter
            num_predict: Max tokens to generate
            functions: Optional function definitions for tool calling
            stream: Whether to stream the response
            
        Returns:
            ChatResponse or iterator of response chunks
        """
        model = model or self.model
        
        # Build request payload
        payload = {
            "model": model,
            "messages": messages,
            "stream": stream,
            "options": {
                "temperature": temperature,
                "top_p": top_p,
                "top_k": top_k,
                "num_predict": num_predict,
            }
        }
        
        # Add function calling if provided
        if functions:
            payload["tools"] = functions
        
        # Make request with retries
        for attempt in range(self.max_retries):
            try:
                if stream:
                    return self._stream_chat(payload)
                else:
                    return self._complete_chat(payload)
            except httpx.HTTPStatusError as e:
                # If 400 error and we're using functions, try without them
                if e.response.status_code == 400 and functions:
                    logger.warning(f"Function calling not supported, retrying without tools")
                    payload_without_tools = payload.copy()
                    payload_without_tools.pop("tools", None)
                    try:
                        return self._complete_chat(payload_without_tools)
                    except Exception as fallback_error:
                        logger.error(f"Fallback without tools also failed: {fallback_error}")
                        raise e
                logger.warning(f"Chat request failed (attempt {attempt + 1}/{self.max_retries}): {e}")
                if attempt == self.max_retries - 1:
                    raise
            except Exception as e:
                logger.warning(f"Chat request failed (attempt {attempt + 1}/{self.max_retries}): {e}")
                if attempt == self.max_retries - 1:
                    raise
                    
    def _complete_chat(self, payload: Dict[str, Any]) -> ChatResponse:
        """Execute non-streaming chat request."""
        response = self.client.post(
            f"{self.host}/api/chat",
            json=payload,
        )
        response.raise_for_status()
        data = response.json()
        
        # Parse response
        message = Message(
            role=data["message"]["role"],
            content=data["message"].get("content", "")
        )
        
        # Check for function call
        function_call = None
        if "tool_calls" in data["message"] and data["message"]["tool_calls"]:
            tool_call = data["message"]["tool_calls"][0]
            function_call = FunctionCall(
                name=tool_call["function"]["name"],
                arguments=tool_call["function"]["arguments"]
            )
        
        return ChatResponse(
            message=message,
            done=data.get("done", True),
            function_call=function_call
        )
    
    def _stream_chat(self, payload: Dict[str, Any]) -> Iterator[str]:
        """Execute streaming chat request."""
        with self.client.stream("POST", f"{self.host}/api/chat", json=payload) as response:
            response.raise_for_status()
            for line in response.iter_lines():
                if line:
                    try:
                        data = json.loads(line)
                        if "message" in data and "content" in data["message"]:
                            yield data["message"]["content"]
                    except json.JSONDecodeError:
                        continue
    
    def list_models(self) -> List[str]:
        """
        List available models.
        
        Returns:
            List of model names
        """
        try:
            response = self.client.get(f"{self.host}/api/tags")
            response.raise_for_status()
            data = response.json()
            return [model["name"] for model in data.get("models", [])]
        except Exception as e:
            logger.error(f"Failed to list models: {e}")
            return []
    
    def pull_model(self, model: str) -> bool:
        """
        Pull a model from Ollama library.
        
        Args:
            model: Model name to pull
            
        Returns:
            True if successful
        """
        try:
            logger.info(f"Pulling model: {model}")
            response = self.client.post(
                f"{self.host}/api/pull",
                json={"name": model},
                timeout=600  # Longer timeout for downloads
            )
            response.raise_for_status()
            return True
        except Exception as e:
            logger.error(f"Failed to pull model {model}: {e}")
            return False
    
    def check_health(self) -> bool:
        """
        Check if Ollama server is running.
        
        Returns:
            True if server is healthy
        """
        try:
            response = self.client.get(f"{self.host}/api/tags", timeout=5)
            return response.status_code == 200
        except Exception:
            return False
    
    def generate_with_functions(
        self,
        prompt: str,
        functions: List[Dict[str, Any]],
        model: Optional[str] = None,
    ) -> ChatResponse:
        """
        Generate response with function calling support.
        
        Args:
            prompt: User prompt
            functions: List of function definitions
            model: Model name
            
        Returns:
            ChatResponse with potential function call
        """
        messages = [{"role": "user", "content": prompt}]
        return self.chat(messages=messages, functions=functions, model=model)


def create_function_schema(
    name: str,
    description: str,
    parameters: Dict[str, Any],
) -> Dict[str, Any]:
    """
    Create a function schema for tool calling.
    
    Args:
        name: Function name
        description: Function description
        parameters: JSON schema for parameters
        
    Returns:
        Function schema dict
    """
    return {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": parameters,
        }
    }
