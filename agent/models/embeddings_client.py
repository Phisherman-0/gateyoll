"""
Embeddings client for semantic search and code understanding.

Supports local embedding models via Ollama for:
- Document chunking
- Vector generation
- Semantic similarity search
- Project-wide indexing
"""

import logging
import os
import pickle
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
import numpy as np
import httpx
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class Document:
    """Document chunk with metadata."""
    content: str
    file_path: str
    start_line: int
    end_line: int
    chunk_id: str


@dataclass
class SearchResult:
    """Search result with similarity score."""
    document: Document
    score: float


class EmbeddingsClient:
    """
    Client for generating and searching embeddings.
    
    Uses Ollama's embedding models for local inference.
    """
    
    def __init__(
        self,
        host: str = "http://localhost:11434",
        model: str = "nomic-embed-text",
        index_dir: str = ".agent_index",
    ):
        """
        Initialize embeddings client.
        
        Args:
            host: Ollama server URL
            model: Embedding model name
            index_dir: Directory to store index
        """
        self.host = host.rstrip("/")
        self.model = model
        self.index_dir = Path(index_dir)
        self.index_dir.mkdir(exist_ok=True)
        
        self.client = httpx.Client(timeout=60)
        self.documents: List[Document] = []
        self.embeddings: Optional[np.ndarray] = None
        
        # Try to load existing index
        self._load_index()
    
    def __del__(self):
        """Cleanup HTTP client."""
        if hasattr(self, 'client'):
            self.client.close()
    
    def embed(self, text: str) -> np.ndarray:
        """
        Generate embedding for text.
        
        Args:
            text: Text to embed
            
        Returns:
            Embedding vector as numpy array
        """
        try:
            response = self.client.post(
                f"{self.host}/api/embeddings",
                json={
                    "model": self.model,
                    "prompt": text,
                }
            )
            response.raise_for_status()
            data = response.json()
            return np.array(data["embedding"], dtype=np.float32)
        except Exception as e:
            logger.error(f"Failed to generate embedding: {e}")
            # Return zero vector as fallback
            return np.zeros(768, dtype=np.float32)
    
    def embed_batch(self, texts: List[str]) -> np.ndarray:
        """
        Generate embeddings for multiple texts.
        
        Args:
            texts: List of texts to embed
            
        Returns:
            Array of embeddings (n_texts, embedding_dim)
        """
        embeddings = []
        for text in texts:
            emb = self.embed(text)
            embeddings.append(emb)
        return np.array(embeddings)
    
    def chunk_document(
        self,
        content: str,
        file_path: str,
        chunk_size: int = 512,
        overlap: int = 50,
    ) -> List[Document]:
        """
        Split document into overlapping chunks.
        
        Args:
            content: Document content
            file_path: Path to source file
            chunk_size: Characters per chunk
            overlap: Overlap between chunks
            
        Returns:
            List of document chunks
        """
        lines = content.split('\n')
        chunks = []
        
        current_chunk = []
        current_size = 0
        start_line = 0
        
        for i, line in enumerate(lines):
            current_chunk.append(line)
            current_size += len(line) + 1  # +1 for newline
            
            if current_size >= chunk_size:
                chunk_content = '\n'.join(current_chunk)
                chunk_id = f"{file_path}:{start_line}-{i}"
                
                chunks.append(Document(
                    content=chunk_content,
                    file_path=file_path,
                    start_line=start_line,
                    end_line=i,
                    chunk_id=chunk_id,
                ))
                
                # Keep overlap for next chunk
                overlap_lines = int(len(current_chunk) * overlap / chunk_size)
                current_chunk = current_chunk[-overlap_lines:] if overlap_lines > 0 else []
                current_size = sum(len(line) + 1 for line in current_chunk)
                start_line = i - overlap_lines + 1
        
        # Add remaining content
        if current_chunk:
            chunk_content = '\n'.join(current_chunk)
            chunk_id = f"{file_path}:{start_line}-{len(lines)-1}"
            chunks.append(Document(
                content=chunk_content,
                file_path=file_path,
                start_line=start_line,
                end_line=len(lines) - 1,
                chunk_id=chunk_id,
            ))
        
        return chunks
    
    def index_file(self, file_path: str, chunk_size: int = 512, overlap: int = 50):
        """
        Index a single file.
        
        Args:
            file_path: Path to file
            chunk_size: Characters per chunk
            overlap: Overlap between chunks
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            chunks = self.chunk_document(content, file_path, chunk_size, overlap)
            
            # Generate embeddings
            texts = [chunk.content for chunk in chunks]
            embeddings = self.embed_batch(texts)
            
            # Add to index
            self.documents.extend(chunks)
            if self.embeddings is None:
                self.embeddings = embeddings
            else:
                self.embeddings = np.vstack([self.embeddings, embeddings])
            
            logger.info(f"Indexed {file_path}: {len(chunks)} chunks")
            
        except Exception as e:
            logger.error(f"Failed to index {file_path}: {e}")
    
    def index_directory(
        self,
        directory: str,
        include_patterns: List[str],
        exclude_patterns: List[str],
        chunk_size: int = 512,
        overlap: int = 50,
    ):
        """
        Index all files in directory matching patterns.
        
        Args:
            directory: Root directory
            include_patterns: Glob patterns to include
            exclude_patterns: Glob patterns to exclude
            chunk_size: Characters per chunk
            overlap: Overlap between chunks
        """
        from pathlib import Path
        import fnmatch
        
        root = Path(directory)
        files_to_index = []
        
        # Find matching files
        for pattern in include_patterns:
            for file_path in root.rglob(pattern.replace('**/', '')):
                if file_path.is_file():
                    # Check exclusions
                    excluded = False
                    for exclude in exclude_patterns:
                        if fnmatch.fnmatch(str(file_path), exclude):
                            excluded = True
                            break
                    
                    if not excluded:
                        files_to_index.append(str(file_path))
        
        logger.info(f"Indexing {len(files_to_index)} files...")
        
        # Index each file
        for file_path in files_to_index:
            self.index_file(file_path, chunk_size, overlap)
        
        # Save index
        self._save_index()
        logger.info(f"Indexing complete: {len(self.documents)} chunks")
    
    def search(
        self,
        query: str,
        top_k: int = 10,
        threshold: float = 0.5,
    ) -> List[SearchResult]:
        """
        Search for similar documents.
        
        Args:
            query: Search query
            top_k: Number of results to return
            threshold: Minimum similarity threshold
            
        Returns:
            List of search results sorted by similarity
        """
        if self.embeddings is None or len(self.documents) == 0:
            logger.warning("No documents indexed")
            return []
        
        # Generate query embedding
        query_emb = self.embed(query)
        
        # Compute cosine similarity
        similarities = self._cosine_similarity(query_emb, self.embeddings)
        
        # Get top-k results above threshold
        top_indices = np.argsort(similarities)[::-1][:top_k]
        
        results = []
        for idx in top_indices:
            score = similarities[idx]
            if score >= threshold:
                results.append(SearchResult(
                    document=self.documents[idx],
                    score=float(score),
                ))
        
        return results
    
    def _cosine_similarity(self, vec1: np.ndarray, vec2: np.ndarray) -> np.ndarray:
        """Compute cosine similarity between vectors."""
        vec1_norm = vec1 / (np.linalg.norm(vec1) + 1e-8)
        vec2_norm = vec2 / (np.linalg.norm(vec2, axis=1, keepdims=True) + 1e-8)
        return np.dot(vec2_norm, vec1_norm)
    
    def _save_index(self):
        """Save index to disk."""
        try:
            index_file = self.index_dir / "index.pkl"
            with open(index_file, 'wb') as f:
                pickle.dump({
                    'documents': self.documents,
                    'embeddings': self.embeddings,
                }, f)
            logger.info(f"Saved index to {index_file}")
        except Exception as e:
            logger.error(f"Failed to save index: {e}")
    
    def _load_index(self):
        """Load index from disk."""
        try:
            index_file = self.index_dir / "index.pkl"
            if index_file.exists():
                with open(index_file, 'rb') as f:
                    data = pickle.load(f)
                    self.documents = data['documents']
                    self.embeddings = data['embeddings']
                logger.info(f"Loaded index: {len(self.documents)} chunks")
        except Exception as e:
            logger.error(f"Failed to load index: {e}")
    
    def clear_index(self):
        """Clear the index."""
        self.documents = []
        self.embeddings = None
        
        # Remove index file
        index_file = self.index_dir / "index.pkl"
        if index_file.exists():
            index_file.unlink()
        
        logger.info("Cleared index")
