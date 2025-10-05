"""
Tests for the embeddings module.
"""

import pytest
import numpy as np
from mcp_code_context.embeddings import CodeEmbedder, cosine_similarity, cosine_similarity_batch


@pytest.fixture
def embedder():
    """Create a test embedder instance."""
    # Use a smaller model for testing if available, or mock
    return CodeEmbedder(model_name="jinaai/jina-code-embeddings-1.5b")


def test_embed_code_single(embedder):
    """Test embedding a single code snippet."""
    code = "def hello(): print('Hello, world!')"
    embedding = embedder.embed_code(code)
    
    # Check shape and normalization
    assert isinstance(embedding, np.ndarray)
    assert len(embedding.shape) == 1
    assert embedding.shape[0] > 0
    
    # Check normalized (L2 norm should be ~1)
    norm = np.linalg.norm(embedding)
    assert abs(norm - 1.0) < 0.01


def test_embed_batch(embedder):
    """Test embedding multiple code snippets."""
    codes = [
        "def add(a, b): return a + b",
        "def subtract(a, b): return a - b",
        "class Calculator: pass",
    ]
    
    embeddings = embedder.embed_batch(codes)
    
    # Check shape
    assert embeddings.shape[0] == len(codes)
    assert embeddings.shape[1] > 0
    
    # Check all normalized
    norms = np.linalg.norm(embeddings, axis=1)
    assert np.allclose(norms, 1.0, atol=0.01)


def test_cosine_similarity():
    """Test cosine similarity calculation."""
    vec1 = np.array([1.0, 0.0, 0.0])
    vec2 = np.array([1.0, 0.0, 0.0])
    vec3 = np.array([0.0, 1.0, 0.0])
    
    # Identical vectors
    sim = cosine_similarity(vec1, vec2)
    assert abs(sim - 1.0) < 0.01
    
    # Orthogonal vectors
    sim = cosine_similarity(vec1, vec3)
    assert abs(sim) < 0.01


def test_cosine_similarity_batch():
    """Test batch cosine similarity."""
    query = np.array([1.0, 0.0, 0.0])
    vectors = np.array([
        [1.0, 0.0, 0.0],
        [0.0, 1.0, 0.0],
        [0.7071, 0.7071, 0.0],
    ])
    
    similarities = cosine_similarity_batch(query, vectors)
    
    assert len(similarities) == 3
    assert abs(similarities[0] - 1.0) < 0.01  # Identical
    assert abs(similarities[1]) < 0.01  # Orthogonal
    assert 0 < similarities[2] < 1  # Partial overlap


def test_semantic_similarity(embedder):
    """Test that semantically similar code has higher similarity."""
    code1 = "def authenticate_user(username, password): return check_credentials(username, password)"
    code2 = "def login(user, pwd): return verify_user(user, pwd)"
    code3 = "def calculate_sum(numbers): return sum(numbers)"
    
    emb1 = embedder.embed_code(code1)
    emb2 = embedder.embed_code(code2)
    emb3 = embedder.embed_code(code3)
    
    # Similar functions should have higher similarity
    sim_auth = cosine_similarity(emb1, emb2)
    sim_diff = cosine_similarity(emb1, emb3)
    
    assert sim_auth > sim_diff


def test_empty_input(embedder):
    """Test handling of empty input."""
    embeddings = embedder.embed_batch([])
    assert embeddings.shape[0] == 0

