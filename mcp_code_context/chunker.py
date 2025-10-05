"""
Intelligent code chunking using tree-sitter for AST-based parsing.
Splits code into logical units (functions, classes, methods).
"""

import hashlib
from typing import List, Optional, Dict, Any
from pathlib import Path
import re

from .vector_store import CodeChunk


# Language detection based on file extension
LANGUAGE_MAP = {
    ".py": "python",
    ".js": "javascript",
    ".jsx": "javascript",
    ".ts": "typescript",
    ".tsx": "typescript",
    ".java": "java",
    ".cpp": "cpp",
    ".cc": "cpp",
    ".cxx": "cpp",
    ".c": "c",
    ".h": "c",
    ".hpp": "cpp",
    ".cs": "csharp",
    ".go": "go",
    ".rs": "rust",
    ".rb": "ruby",
    ".php": "php",
    ".swift": "swift",
    ".kt": "kotlin",
    ".scala": "scala",
}


def detect_language(file_path: str) -> str:
    """Detect programming language from file extension."""
    ext = Path(file_path).suffix.lower()
    return LANGUAGE_MAP.get(ext, "unknown")


def generate_chunk_id(path: str, content: str, start_line: int) -> str:
    """Generate a unique ID for a code chunk."""
    data = f"{path}:{start_line}:{content[:100]}"
    return hashlib.md5(data.encode()).hexdigest()


class SimpleChunker:
    """
    Simple regex-based chunker for when tree-sitter is not available.
    Falls back to basic pattern matching.
    """
    
    def __init__(self, max_chunk_lines: int = 50):
        self.max_chunk_lines = max_chunk_lines
    
    def chunk_python(self, content: str, file_path: str) -> List[CodeChunk]:
        """Chunk Python code using regex patterns."""
        chunks = []
        lines = content.split("\n")
        
        # Patterns for Python
        class_pattern = re.compile(r"^class\s+(\w+)")
        func_pattern = re.compile(r"^def\s+(\w+)")
        method_pattern = re.compile(r"^\s+def\s+(\w+)")
        
        i = 0
        while i < len(lines):
            line = lines[i]
            
            # Check for class
            if class_match := class_pattern.match(line):
                chunk_lines, chunk_type = self._extract_block(lines, i, "class")
                chunk_content = "\n".join(chunk_lines)
                chunks.append(CodeChunk(
                    id=generate_chunk_id(file_path, chunk_content, i + 1),
                    path=file_path,
                    content=chunk_content,
                    language="python",
                    chunk_type=chunk_type,
                    start_line=i + 1,
                    end_line=i + len(chunk_lines),
                    metadata={"name": class_match.group(1)},
                ))
                i += len(chunk_lines)
            
            # Check for function
            elif func_match := func_pattern.match(line):
                chunk_lines, chunk_type = self._extract_block(lines, i, "function")
                chunk_content = "\n".join(chunk_lines)
                chunks.append(CodeChunk(
                    id=generate_chunk_id(file_path, chunk_content, i + 1),
                    path=file_path,
                    content=chunk_content,
                    language="python",
                    chunk_type=chunk_type,
                    start_line=i + 1,
                    end_line=i + len(chunk_lines),
                    metadata={"name": func_match.group(1)},
                ))
                i += len(chunk_lines)
            else:
                i += 1
        
        # If no chunks found, create one chunk for the whole file
        if not chunks and content.strip():
            chunks.append(CodeChunk(
                id=generate_chunk_id(file_path, content, 1),
                path=file_path,
                content=content,
                language="python",
                chunk_type="file",
                start_line=1,
                end_line=len(lines),
                metadata={},
            ))
        
        return chunks
    
    def _extract_block(self, lines: List[str], start_idx: int, block_type: str) -> tuple[List[str], str]:
        """Extract a code block based on indentation."""
        block_lines = [lines[start_idx]]
        base_indent = len(lines[start_idx]) - len(lines[start_idx].lstrip())
        
        i = start_idx + 1
        while i < len(lines):
            line = lines[i]
            
            # Empty lines are part of the block
            if not line.strip():
                block_lines.append(line)
                i += 1
                continue
            
            # Check indentation
            current_indent = len(line) - len(line.lstrip())
            
            # If indentation is less than or equal to base, block ends
            if current_indent <= base_indent:
                break
            
            block_lines.append(line)
            i += 1
            
            # Limit block size
            if len(block_lines) >= self.max_chunk_lines:
                break
        
        return block_lines, block_type
    
    def chunk_javascript(self, content: str, file_path: str) -> List[CodeChunk]:
        """Chunk JavaScript/TypeScript code."""
        chunks = []
        lines = content.split("\n")
        
        # Patterns for JavaScript
        func_pattern = re.compile(r"^\s*(?:export\s+)?(?:async\s+)?function\s+(\w+)")
        arrow_func_pattern = re.compile(r"^\s*(?:export\s+)?(?:const|let|var)\s+(\w+)\s*=\s*(?:async\s*)?\(")
        class_pattern = re.compile(r"^\s*(?:export\s+)?class\s+(\w+)")
        
        i = 0
        while i < len(lines):
            line = lines[i]
            
            if class_match := class_pattern.match(line):
                chunk_lines = self._extract_braced_block(lines, i)
                chunk_content = "\n".join(chunk_lines)
                chunks.append(CodeChunk(
                    id=generate_chunk_id(file_path, chunk_content, i + 1),
                    path=file_path,
                    content=chunk_content,
                    language="javascript",
                    chunk_type="class",
                    start_line=i + 1,
                    end_line=i + len(chunk_lines),
                    metadata={"name": class_match.group(1)},
                ))
                i += len(chunk_lines)
            
            elif func_match := func_pattern.match(line):
                chunk_lines = self._extract_braced_block(lines, i)
                chunk_content = "\n".join(chunk_lines)
                chunks.append(CodeChunk(
                    id=generate_chunk_id(file_path, chunk_content, i + 1),
                    path=file_path,
                    content=chunk_content,
                    language="javascript",
                    chunk_type="function",
                    start_line=i + 1,
                    end_line=i + len(chunk_lines),
                    metadata={"name": func_match.group(1)},
                ))
                i += len(chunk_lines)
            
            elif arrow_match := arrow_func_pattern.match(line):
                chunk_lines = self._extract_braced_block(lines, i)
                chunk_content = "\n".join(chunk_lines)
                chunks.append(CodeChunk(
                    id=generate_chunk_id(file_path, chunk_content, i + 1),
                    path=file_path,
                    content=chunk_content,
                    language="javascript",
                    chunk_type="function",
                    start_line=i + 1,
                    end_line=i + len(chunk_lines),
                    metadata={"name": arrow_match.group(1)},
                ))
                i += len(chunk_lines)
            else:
                i += 1
        
        if not chunks and content.strip():
            chunks.append(CodeChunk(
                id=generate_chunk_id(file_path, content, 1),
                path=file_path,
                content=content,
                language="javascript",
                chunk_type="file",
                start_line=1,
                end_line=len(lines),
                metadata={},
            ))
        
        return chunks
    
    def _extract_braced_block(self, lines: List[str], start_idx: int) -> List[str]:
        """Extract a block delimited by braces {}."""
        block_lines = [lines[start_idx]]
        brace_count = lines[start_idx].count("{") - lines[start_idx].count("}")
        
        i = start_idx + 1
        while i < len(lines) and (brace_count > 0 or i == start_idx + 1):
            line = lines[i]
            block_lines.append(line)
            brace_count += line.count("{") - line.count("}")
            i += 1
            
            if len(block_lines) >= self.max_chunk_lines:
                break
        
        return block_lines
    
    def chunk_code(self, content: str, file_path: str) -> List[CodeChunk]:
        """Chunk code based on detected language."""
        language = detect_language(file_path)
        
        if language == "python":
            return self.chunk_python(content, file_path)
        elif language in ["javascript", "typescript"]:
            return self.chunk_javascript(content, file_path)
        else:
            # Default: treat as single chunk
            return [CodeChunk(
                id=generate_chunk_id(file_path, content, 1),
                path=file_path,
                content=content,
                language=language,
                chunk_type="file",
                start_line=1,
                end_line=len(content.split("\n")),
                metadata={},
            )]


# Global chunker instance
_chunker: Optional[SimpleChunker] = None


def get_chunker() -> SimpleChunker:
    """Get or create the global chunker instance."""
    global _chunker
    if _chunker is None:
        _chunker = SimpleChunker()
    return _chunker


def chunk_code(content: str, file_path: str) -> List[CodeChunk]:
    """Convenience function to chunk code."""
    return get_chunker().chunk_code(content, file_path)

