"""
Embedding generation using jinaai/jina-code-embeddings-1.5b model.
Provides functions to embed code snippets and compute similarity.
"""

import os
from typing import List, Optional
import numpy as np
import torch
from transformers import AutoTokenizer, AutoModel


class CodeEmbedder:
    """Handles code embedding generation using Jina AI's code embeddings model."""
    
    def __init__(
        self,
        model_name: str = "jinaai/jina-code-embeddings-1.5b",
        device: Optional[str] = None,
        max_length: int = 1024,
    ):
        """
        Initialize the code embedder.
        
        Args:
            model_name: HuggingFace model identifier
            device: Device to run model on ('cuda', 'cpu', or None for auto)
            max_length: Maximum token length for input
        """
        self.model_name = model_name
        self.max_length = max_length
        
        # Determine device
        if device is None:
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
        else:
            self.device = device
        
        print(f"Loading embedding model: {model_name} on {self.device}")
        
        # Load model and tokenizer
        self.tokenizer = AutoTokenizer.from_pretrained(model_name, trust_remote_code=True)
        self.model = AutoModel.from_pretrained(model_name, trust_remote_code=True)
        self.model.to(self.device)
        self.model.eval()
        
        print(f"Model loaded successfully")
    
    def embed_code(self, text: str) -> np.ndarray:
        """
        Generate embedding for a single code snippet.
        
        Args:
            text: Code text to embed
            
        Returns:
            Normalized embedding vector as numpy array
        """
        # Tokenize
        inputs = self.tokenizer(
            text,
            return_tensors="pt",
            truncation=True,
            max_length=self.max_length,
            padding=True,
        )
        
        # Move to device
        inputs = {k: v.to(self.device) for k, v in inputs.items()}
        
        # Generate embeddings
        with torch.no_grad():
            outputs = self.model(**inputs)
        
        # Mean pooling over sequence dimension
        embedding = outputs.last_hidden_state.mean(dim=1).squeeze()
        
        # Convert to numpy and normalize
        embedding = embedding.cpu().numpy()
        embedding = embedding / (np.linalg.norm(embedding) + 1e-9)
        
        return embedding
    
    def embed_batch(self, texts: List[str]) -> np.ndarray:
        """
        Generate embeddings for multiple code snippets efficiently.
        
        Args:
            texts: List of code texts to embed
            
        Returns:
            Array of normalized embeddings, shape (len(texts), embedding_dim)
        """
        if not texts:
            return np.array([])
        
        # Tokenize batch
        inputs = self.tokenizer(
            texts,
            return_tensors="pt",
            truncation=True,
            max_length=self.max_length,
            padding=True,
        )
        
        # Move to device
        inputs = {k: v.to(self.device) for k, v in inputs.items()}
        
        # Generate embeddings
        with torch.no_grad():
            outputs = self.model(**inputs)
        
        # Mean pooling over sequence dimension
        embeddings = outputs.last_hidden_state.mean(dim=1)
        
        # Convert to numpy and normalize
        embeddings = embeddings.cpu().numpy()
        norms = np.linalg.norm(embeddings, axis=1, keepdims=True) + 1e-9
        embeddings = embeddings / norms
        
        return embeddings
    
    def get_embedding_dim(self) -> int:
        """Get the dimensionality of embeddings produced by this model."""
        # Generate a dummy embedding to get dimension
        dummy = self.embed_code("test")
        return len(dummy)


def cosine_similarity(vec1: np.ndarray, vec2: np.ndarray) -> float:
    """
    Compute cosine similarity between two vectors.
    
    Args:
        vec1: First vector
        vec2: Second vector
        
    Returns:
        Cosine similarity score (0 to 1)
    """
    # Vectors should already be normalized, so dot product = cosine similarity
    return float(np.dot(vec1, vec2))


def cosine_similarity_batch(query_vec: np.ndarray, vectors: np.ndarray) -> np.ndarray:
    """
    Compute cosine similarity between a query vector and multiple vectors.
    
    Args:
        query_vec: Query vector, shape (embedding_dim,)
        vectors: Matrix of vectors, shape (n_vectors, embedding_dim)
        
    Returns:
        Array of similarity scores, shape (n_vectors,)
    """
    # Assuming all vectors are normalized
    return np.dot(vectors, query_vec)


# Global embedder instance (lazy loaded)
_embedder: Optional[CodeEmbedder] = None


def get_embedder() -> CodeEmbedder:
    """Get or create the global embedder instance."""
    global _embedder
    if _embedder is None:
        model_name = os.getenv("EMBEDDING_MODEL", "jinaai/jina-code-embeddings-1.5b")
        max_length = int(os.getenv("MAX_CHUNK_SIZE", "1024"))
        _embedder = CodeEmbedder(model_name=model_name, max_length=max_length)
    return _embedder


def embed_code(text: str) -> np.ndarray:
    """Convenience function to embed a single code snippet."""
    return get_embedder().embed_code(text)


def embed_batch(texts: List[str]) -> np.ndarray:
    """Convenience function to embed multiple code snippets."""
    return get_embedder().embed_batch(texts)

