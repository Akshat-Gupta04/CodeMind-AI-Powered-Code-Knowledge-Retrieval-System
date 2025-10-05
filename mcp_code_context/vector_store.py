"""
Vector storage for code embeddings.
Supports both in-memory and FAISS-based persistent storage.
"""

import os
import json
import pickle
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass, asdict
from pathlib import Path
import numpy as np


@dataclass
class CodeChunk:
    """Represents a chunk of code with metadata."""
    
    id: str
    path: str
    content: str
    language: str
    chunk_type: str  # 'function', 'class', 'method', 'block'
    start_line: int
    end_line: int
    metadata: Dict[str, Any]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "CodeChunk":
        """Create from dictionary."""
        return cls(**data)


class VectorStore:
    """Base class for vector storage."""
    
    def add(self, chunks: List[CodeChunk], embeddings: np.ndarray) -> None:
        """Add chunks and their embeddings to the store."""
        raise NotImplementedError
    
    def search(
        self,
        query_embedding: np.ndarray,
        top_k: int = 5,
        filter_fn: Optional[callable] = None,
    ) -> List[Tuple[CodeChunk, float]]:
        """
        Search for similar chunks.
        
        Args:
            query_embedding: Query vector
            top_k: Number of results to return
            filter_fn: Optional function to filter chunks
            
        Returns:
            List of (chunk, similarity_score) tuples
        """
        raise NotImplementedError
    
    def get_all_chunks(self) -> List[CodeChunk]:
        """Get all stored chunks."""
        raise NotImplementedError
    
    def clear(self) -> None:
        """Clear all stored data."""
        raise NotImplementedError
    
    def save(self, path: str) -> None:
        """Save store to disk."""
        raise NotImplementedError
    
    def load(self, path: str) -> None:
        """Load store from disk."""
        raise NotImplementedError


class InMemoryVectorStore(VectorStore):
    """Simple in-memory vector store."""
    
    def __init__(self):
        self.chunks: List[CodeChunk] = []
        self.embeddings: Optional[np.ndarray] = None
    
    def add(self, chunks: List[CodeChunk], embeddings: np.ndarray) -> None:
        """Add chunks and embeddings."""
        if len(chunks) != len(embeddings):
            raise ValueError("Number of chunks must match number of embeddings")
        
        self.chunks.extend(chunks)
        
        if self.embeddings is None:
            self.embeddings = embeddings
        else:
            self.embeddings = np.vstack([self.embeddings, embeddings])
    
    def search(
        self,
        query_embedding: np.ndarray,
        top_k: int = 5,
        filter_fn: Optional[callable] = None,
    ) -> List[Tuple[CodeChunk, float]]:
        """Search for similar chunks using cosine similarity."""
        if self.embeddings is None or len(self.chunks) == 0:
            return []
        
        # Apply filter if provided
        if filter_fn:
            indices = [i for i, chunk in enumerate(self.chunks) if filter_fn(chunk)]
            if not indices:
                return []
            filtered_embeddings = self.embeddings[indices]
            filtered_chunks = [self.chunks[i] for i in indices]
        else:
            filtered_embeddings = self.embeddings
            filtered_chunks = self.chunks
        
        # Compute cosine similarities (embeddings are normalized)
        similarities = np.dot(filtered_embeddings, query_embedding)
        
        # Get top-k indices
        top_k = min(top_k, len(filtered_chunks))
        top_indices = np.argsort(similarities)[-top_k:][::-1]
        
        # Return results
        results = [
            (filtered_chunks[i], float(similarities[i]))
            for i in top_indices
        ]
        
        return results
    
    def get_all_chunks(self) -> List[CodeChunk]:
        """Get all chunks."""
        return self.chunks.copy()
    
    def clear(self) -> None:
        """Clear all data."""
        self.chunks = []
        self.embeddings = None
    
    def save(self, path: str) -> None:
        """Save to disk."""
        data = {
            "chunks": [chunk.to_dict() for chunk in self.chunks],
            "embeddings": self.embeddings,
        }
        with open(path, "wb") as f:
            pickle.dump(data, f)
    
    def load(self, path: str) -> None:
        """Load from disk."""
        with open(path, "rb") as f:
            data = pickle.load(f)
        
        self.chunks = [CodeChunk.from_dict(c) for c in data["chunks"]]
        self.embeddings = data["embeddings"]


class FAISSVectorStore(VectorStore):
    """FAISS-based vector store for efficient similarity search."""
    
    def __init__(self, dimension: int):
        try:
            import faiss
            self.faiss = faiss
        except ImportError:
            raise ImportError("faiss-cpu is required for FAISSVectorStore. Install with: pip install faiss-cpu")
        
        self.dimension = dimension
        self.chunks: List[CodeChunk] = []
        
        # Create FAISS index (using inner product since vectors are normalized)
        self.index = faiss.IndexFlatIP(dimension)
    
    def add(self, chunks: List[CodeChunk], embeddings: np.ndarray) -> None:
        """Add chunks and embeddings."""
        if len(chunks) != len(embeddings):
            raise ValueError("Number of chunks must match number of embeddings")
        
        if embeddings.shape[1] != self.dimension:
            raise ValueError(f"Embedding dimension {embeddings.shape[1]} doesn't match index dimension {self.dimension}")
        
        self.chunks.extend(chunks)
        self.index.add(embeddings.astype(np.float32))
    
    def search(
        self,
        query_embedding: np.ndarray,
        top_k: int = 5,
        filter_fn: Optional[callable] = None,
    ) -> List[Tuple[CodeChunk, float]]:
        """Search using FAISS."""
        if len(self.chunks) == 0:
            return []
        
        # If no filter, use FAISS directly
        if filter_fn is None:
            query = query_embedding.reshape(1, -1).astype(np.float32)
            top_k = min(top_k, len(self.chunks))
            scores, indices = self.index.search(query, top_k)
            
            results = [
                (self.chunks[idx], float(score))
                for idx, score in zip(indices[0], scores[0])
            ]
            return results
        
        # With filter, we need to search more and then filter
        # This is less efficient but necessary for filtering
        search_k = min(len(self.chunks), top_k * 10)  # Search more to account for filtering
        query = query_embedding.reshape(1, -1).astype(np.float32)
        scores, indices = self.index.search(query, search_k)
        
        results = []
        for idx, score in zip(indices[0], scores[0]):
            chunk = self.chunks[idx]
            if filter_fn(chunk):
                results.append((chunk, float(score)))
                if len(results) >= top_k:
                    break
        
        return results
    
    def get_all_chunks(self) -> List[CodeChunk]:
        """Get all chunks."""
        return self.chunks.copy()
    
    def clear(self) -> None:
        """Clear all data."""
        self.chunks = []
        self.index.reset()
    
    def save(self, path: str) -> None:
        """Save to disk."""
        path_obj = Path(path)
        path_obj.parent.mkdir(parents=True, exist_ok=True)
        
        # Save FAISS index
        index_path = str(path_obj.with_suffix(".faiss"))
        self.faiss.write_index(self.index, index_path)
        
        # Save chunks metadata
        metadata_path = str(path_obj.with_suffix(".meta"))
        with open(metadata_path, "wb") as f:
            pickle.dump([chunk.to_dict() for chunk in self.chunks], f)
    
    def load(self, path: str) -> None:
        """Load from disk."""
        path_obj = Path(path)
        
        # Load FAISS index
        index_path = str(path_obj.with_suffix(".faiss"))
        self.index = self.faiss.read_index(index_path)
        
        # Load chunks metadata
        metadata_path = str(path_obj.with_suffix(".meta"))
        with open(metadata_path, "rb") as f:
            chunks_data = pickle.load(f)
        
        self.chunks = [CodeChunk.from_dict(c) for c in chunks_data]


def create_vector_store(use_faiss: bool = False, dimension: int = 768) -> VectorStore:
    """
    Factory function to create a vector store.
    
    Args:
        use_faiss: Whether to use FAISS (True) or in-memory (False)
        dimension: Embedding dimension (required for FAISS)
        
    Returns:
        VectorStore instance
    """
    if use_faiss:
        return FAISSVectorStore(dimension=dimension)
    else:
        return InMemoryVectorStore()

