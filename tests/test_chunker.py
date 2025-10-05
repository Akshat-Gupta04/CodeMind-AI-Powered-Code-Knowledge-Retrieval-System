"""
Tests for the code chunker.
"""

import pytest
from mcp_code_context.chunker import SimpleChunker, detect_language, chunk_code


def test_detect_language():
    """Test language detection from file extensions."""
    assert detect_language("main.py") == "python"
    assert detect_language("app.js") == "javascript"
    assert detect_language("component.tsx") == "typescript"
    assert detect_language("unknown.xyz") == "unknown"


def test_chunk_python_functions():
    """Test chunking Python functions."""
    code = '''
def function1():
    print("Hello")
    return True

def function2(x, y):
    result = x + y
    return result
'''
    
    chunker = SimpleChunker()
    chunks = chunker.chunk_python(code, "test.py")
    
    assert len(chunks) == 2
    assert chunks[0].chunk_type == "function"
    assert chunks[1].chunk_type == "function"
    assert "function1" in chunks[0].metadata.get("name", "")
    assert "function2" in chunks[1].metadata.get("name", "")


def test_chunk_python_classes():
    """Test chunking Python classes."""
    code = '''
class MyClass:
    def __init__(self):
        self.value = 0
    
    def method1(self):
        return self.value
'''
    
    chunker = SimpleChunker()
    chunks = chunker.chunk_python(code, "test.py")
    
    assert len(chunks) >= 1
    assert chunks[0].chunk_type == "class"
    assert "MyClass" in chunks[0].metadata.get("name", "")


def test_chunk_javascript_functions():
    """Test chunking JavaScript functions."""
    code = '''
function greet(name) {
    console.log("Hello, " + name);
}

const add = (a, b) => {
    return a + b;
};
'''
    
    chunker = SimpleChunker()
    chunks = chunker.chunk_javascript(code, "test.js")
    
    assert len(chunks) >= 2
    assert any("greet" in c.metadata.get("name", "") for c in chunks)
    assert any("add" in c.metadata.get("name", "") for c in chunks)


def test_chunk_empty_file():
    """Test chunking an empty file."""
    chunker = SimpleChunker()
    chunks = chunker.chunk_python("", "test.py")
    
    # Should return empty list for empty content
    assert len(chunks) == 0


def test_chunk_code_convenience():
    """Test the convenience function."""
    code = "def test(): pass"
    chunks = chunk_code(code, "test.py")
    
    assert len(chunks) >= 1
    assert chunks[0].language == "python"


def test_chunk_metadata():
    """Test that chunks have proper metadata."""
    code = '''
def my_function():
    return 42
'''
    
    chunks = chunk_code(code, "test.py")
    
    assert len(chunks) >= 1
    chunk = chunks[0]
    
    assert chunk.path == "test.py"
    assert chunk.language == "python"
    assert chunk.start_line > 0
    assert chunk.end_line >= chunk.start_line
    assert chunk.id is not None
    assert len(chunk.content) > 0

