"""
CodeMind
AI-powered code knowledge retrieval using embeddings.
"""

import os
import asyncio
from typing import List, Dict, Any, Optional
from pathlib import Path

from mcp.server.fastmcp import FastMCP
from mcp.types import TextContent, Tool

from .embeddings import get_embedder, embed_batch
from .vector_store import create_vector_store, VectorStore, CodeChunk
from .chunker import chunk_code, detect_language


# Initialize FastMCP server
mcp = FastMCP("CodeMind")

# Global state
vector_store: Optional[VectorStore] = None
embedder = None


def initialize_server():
    """Initialize the server components."""
    global vector_store, embedder

    # Get configuration from environment
    use_faiss = os.getenv("USE_FAISS", "false").lower() == "true"

    print(f"Initializing CodeMind...")
    print(f"Storage backend: {'FAISS' if use_faiss else 'In-Memory'}")
    
    # Initialize embedder
    embedder = get_embedder()
    embedding_dim = embedder.get_embedding_dim()
    print(f"Embedding dimension: {embedding_dim}")
    
    # Initialize vector store
    vector_store = create_vector_store(use_faiss=use_faiss, dimension=embedding_dim)
    
    # Load existing index if specified
    index_path = os.getenv("FAISS_INDEX_PATH")
    if index_path and Path(index_path).exists():
        print(f"Loading existing index from {index_path}")
        try:
            vector_store.load(index_path)
            print(f"Loaded {len(vector_store.get_all_chunks())} chunks")
        except Exception as e:
            print(f"Warning: Could not load index: {e}")
    
    print("Server initialized successfully!")


@mcp.tool()
async def add_code(files: List[Dict[str, str]]) -> Dict[str, Any]:
    """
    Add code files to the embedding index.
    
    Args:
        files: List of file objects with 'path' and 'content' keys
               Example: [{"path": "main.py", "content": "def hello(): ..."}]
    
    Returns:
        Status information including number of chunks added
    """
    if not files:
        return {"status": "error", "message": "No files provided"}
    
    all_chunks = []
    
    # Process each file
    for file_obj in files:
        path = file_obj.get("path", "unknown")
        content = file_obj.get("content", "")
        
        if not content.strip():
            continue
        
        # Chunk the code
        chunks = chunk_code(content, path)
        all_chunks.extend(chunks)
    
    if not all_chunks:
        return {"status": "error", "message": "No valid code chunks extracted"}
    
    # Generate embeddings in batch
    texts = [chunk.content for chunk in all_chunks]
    embeddings = embed_batch(texts)
    
    # Add to vector store
    vector_store.add(all_chunks, embeddings)
    
    # Save if path is configured
    index_path = os.getenv("FAISS_INDEX_PATH")
    if index_path:
        try:
            vector_store.save(index_path)
        except Exception as e:
            print(f"Warning: Could not save index: {e}")
    
    return {
        "status": "success",
        "files_processed": len(files),
        "chunks_added": len(all_chunks),
        "total_chunks": len(vector_store.get_all_chunks()),
    }


@mcp.tool()
async def query_code(
    query: str,
    top_k: int = 5,
    language: Optional[str] = None,
    path_prefix: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Query the code index with natural language.
    
    Args:
        query: Natural language query (e.g., "How does authentication work?")
        top_k: Number of results to return (default: 5)
        language: Optional language filter (e.g., "python", "javascript")
        path_prefix: Optional path prefix filter (e.g., "src/auth/")
    
    Returns:
        Dictionary with search results
    """
    if not query.strip():
        return {"status": "error", "message": "Empty query"}
    
    # Generate query embedding
    query_embedding = embedder.embed_code(query)
    
    # Create filter function if needed
    filter_fn = None
    if language or path_prefix:
        def filter_fn(chunk: CodeChunk) -> bool:
            if language and chunk.language != language:
                return False
            if path_prefix and not chunk.path.startswith(path_prefix):
                return False
            return True
    
    # Search
    results = vector_store.search(query_embedding, top_k=top_k, filter_fn=filter_fn)
    
    # Format results
    formatted_results = []
    for chunk, score in results:
        formatted_results.append({
            "path": chunk.path,
            "language": chunk.language,
            "chunk_type": chunk.chunk_type,
            "start_line": chunk.start_line,
            "end_line": chunk.end_line,
            "score": round(score, 4),
            "snippet": chunk.content[:500] + ("..." if len(chunk.content) > 500 else ""),
            "full_content": chunk.content,
            "metadata": chunk.metadata,
        })
    
    return {
        "status": "success",
        "query": query,
        "results": formatted_results,
        "count": len(formatted_results),
    }


@mcp.tool()
async def list_files() -> Dict[str, Any]:
    """
    List all indexed files and their statistics.
    
    Returns:
        Dictionary with file information
    """
    chunks = vector_store.get_all_chunks()
    
    # Group by file
    files_info = {}
    for chunk in chunks:
        if chunk.path not in files_info:
            files_info[chunk.path] = {
                "path": chunk.path,
                "language": chunk.language,
                "chunk_count": 0,
                "chunk_types": {},
            }
        
        files_info[chunk.path]["chunk_count"] += 1
        chunk_type = chunk.chunk_type
        files_info[chunk.path]["chunk_types"][chunk_type] = \
            files_info[chunk.path]["chunk_types"].get(chunk_type, 0) + 1
    
    return {
        "status": "success",
        "total_files": len(files_info),
        "total_chunks": len(chunks),
        "files": list(files_info.values()),
    }


@mcp.tool()
async def get_file_content(path: str) -> Dict[str, Any]:
    """
    Get all chunks for a specific file.
    
    Args:
        path: File path to retrieve
    
    Returns:
        Dictionary with file chunks
    """
    chunks = vector_store.get_all_chunks()
    file_chunks = [c for c in chunks if c.path == path]
    
    if not file_chunks:
        return {"status": "error", "message": f"File not found: {path}"}
    
    return {
        "status": "success",
        "path": path,
        "chunks": [
            {
                "chunk_type": c.chunk_type,
                "start_line": c.start_line,
                "end_line": c.end_line,
                "content": c.content,
                "metadata": c.metadata,
            }
            for c in sorted(file_chunks, key=lambda x: x.start_line)
        ],
    }


@mcp.tool()
async def clear_index() -> Dict[str, Any]:
    """
    Clear all indexed code from the vector store.
    
    Returns:
        Status message
    """
    vector_store.clear()
    
    return {
        "status": "success",
        "message": "Index cleared successfully",
    }


@mcp.tool()
async def get_stats() -> Dict[str, Any]:
    """
    Get statistics about the indexed code.
    
    Returns:
        Dictionary with statistics
    """
    chunks = vector_store.get_all_chunks()
    
    # Calculate statistics
    languages = {}
    chunk_types = {}
    total_lines = 0
    
    for chunk in chunks:
        languages[chunk.language] = languages.get(chunk.language, 0) + 1
        chunk_types[chunk.chunk_type] = chunk_types.get(chunk.chunk_type, 0) + 1
        total_lines += (chunk.end_line - chunk.start_line + 1)
    
    return {
        "status": "success",
        "total_chunks": len(chunks),
        "total_lines": total_lines,
        "languages": languages,
        "chunk_types": chunk_types,
    }


def main():
    """Main entry point for the server."""
    # Initialize server components
    initialize_server()
    
    # Run the MCP server
    print("Starting MCP server...")
    mcp.run()


if __name__ == "__main__":
    main()

