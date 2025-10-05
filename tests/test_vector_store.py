"""
Tests for the vector store.
"""

import pytest
import numpy as np
from mcp_code_context.vector_store import (
    InMemoryVectorStore,
    FAISSVectorStore,
    CodeChunk,
    create_vector_store,
)


@pytest.fixture
def sample_chunks():
    """Create sample code chunks for testing."""
    return [
        CodeChunk(
            id="1",
            path="auth.py",
            content="def authenticate(user, pwd): ...",
            language="python",
            chunk_type="function",
            start_line=1,
            end_line=5,
            metadata={"name": "authenticate"},
        ),
        CodeChunk(
            id="2",
            path="api.py",
            content="def login_endpoint(): ...",
            language="python",
            chunk_type="function",
            start_line=10,
            end_line=20,
            metadata={"name": "login_endpoint"},
        ),
        CodeChunk(
            id="3",
            path="utils.js",
            content="function calculate(x, y) { ... }",
            language="javascript",
            chunk_type="function",
            start_line=1,
            end_line=3,
            metadata={"name": "calculate"},
        ),
    ]


@pytest.fixture
def sample_embeddings():
    """Create sample embeddings."""
    # Create normalized random vectors
    embeddings = np.random.randn(3, 128).astype(np.float32)
    norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
    return embeddings / norms


def test_inmemory_store_add(sample_chunks, sample_embeddings):
    """Test adding chunks to in-memory store."""
    store = InMemoryVectorStore()
    store.add(sample_chunks, sample_embeddings)
    
    assert len(store.get_all_chunks()) == 3
    assert store.embeddings.shape == (3, 128)


def test_inmemory_store_search(sample_chunks, sample_embeddings):
    """Test searching in-memory store."""
    store = InMemoryVectorStore()
    store.add(sample_chunks, sample_embeddings)
    
    # Search with first embedding
    query = sample_embeddings[0]
    results = store.search(query, top_k=2)
    
    assert len(results) == 2
    assert all(isinstance(chunk, CodeChunk) for chunk, _ in results)
    assert all(isinstance(score, float) for _, score in results)
    
    # First result should be most similar (itself)
    assert results[0][0].id == "1"


def test_inmemory_store_filter(sample_chunks, sample_embeddings):
    """Test filtering in search."""
    store = InMemoryVectorStore()
    store.add(sample_chunks, sample_embeddings)
    
    # Filter for Python only
    def python_filter(chunk):
        return chunk.language == "python"
    
    query = sample_embeddings[0]
    results = store.search(query, top_k=5, filter_fn=python_filter)
    
    assert len(results) == 2  # Only 2 Python chunks
    assert all(chunk.language == "python" for chunk, _ in results)


def test_inmemory_store_clear(sample_chunks, sample_embeddings):
    """Test clearing the store."""
    store = InMemoryVectorStore()
    store.add(sample_chunks, sample_embeddings)
    
    assert len(store.get_all_chunks()) == 3
    
    store.clear()
    
    assert len(store.get_all_chunks()) == 0
    assert store.embeddings is None


def test_faiss_store_add(sample_chunks, sample_embeddings):
    """Test adding chunks to FAISS store."""
    try:
        store = FAISSVectorStore(dimension=128)
        store.add(sample_chunks, sample_embeddings)
        
        assert len(store.get_all_chunks()) == 3
        assert store.index.ntotal == 3
    except ImportError:
        pytest.skip("FAISS not installed")


def test_faiss_store_search(sample_chunks, sample_embeddings):
    """Test searching FAISS store."""
    try:
        store = FAISSVectorStore(dimension=128)
        store.add(sample_chunks, sample_embeddings)
        
        query = sample_embeddings[0]
        results = store.search(query, top_k=2)
        
        assert len(results) == 2
        assert results[0][0].id == "1"  # Most similar to itself
    except ImportError:
        pytest.skip("FAISS not installed")


def test_create_vector_store():
    """Test factory function."""
    # In-memory
    store = create_vector_store(use_faiss=False)
    assert isinstance(store, InMemoryVectorStore)
    
    # FAISS
    try:
        store = create_vector_store(use_faiss=True, dimension=128)
        assert isinstance(store, FAISSVectorStore)
    except ImportError:
        pytest.skip("FAISS not installed")


def test_chunk_serialization():
    """Test CodeChunk to/from dict."""
    chunk = CodeChunk(
        id="test",
        path="test.py",
        content="code",
        language="python",
        chunk_type="function",
        start_line=1,
        end_line=10,
        metadata={"key": "value"},
    )
    
    # To dict
    data = chunk.to_dict()
    assert data["id"] == "test"
    assert data["path"] == "test.py"
    
    # From dict
    restored = CodeChunk.from_dict(data)
    assert restored.id == chunk.id
    assert restored.path == chunk.path
    assert restored.metadata == chunk.metadata

