"""Model integration components."""

from agent.models.ollama_client import OllamaClient
from agent.models.embeddings_client import EmbeddingsClient

__all__ = [
    "OllamaClient",
    "EmbeddingsClient",
]
