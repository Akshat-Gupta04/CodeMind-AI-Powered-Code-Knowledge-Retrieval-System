"""
Example script to index an entire code repository.
"""

import asyncio
import json
from pathlib import Path
from typing import List, Dict
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


# File extensions to index
CODE_EXTENSIONS = {
    ".py", ".js", ".jsx", ".ts", ".tsx",
    ".java", ".cpp", ".c", ".h", ".hpp",
    ".cs", ".go", ".rs", ".rb", ".php",
    ".swift", ".kt", ".scala",
}

# Directories to skip
SKIP_DIRS = {
    "node_modules", "venv", "env", ".venv",
    "__pycache__", ".git", ".idea", ".vscode",
    "build", "dist", "target", ".next",
}


def find_code_files(root_path: Path, max_files: int = 1000) -> List[Path]:
    """
    Find all code files in a directory.
    
    Args:
        root_path: Root directory to search
        max_files: Maximum number of files to return
        
    Returns:
        List of file paths
    """
    code_files = []
    
    for path in root_path.rglob("*"):
        # Skip directories
        if path.is_dir():
            continue
        
        # Skip if in excluded directory
        if any(skip_dir in path.parts for skip_dir in SKIP_DIRS):
            continue
        
        # Check extension
        if path.suffix.lower() in CODE_EXTENSIONS:
            code_files.append(path)
            
            if len(code_files) >= max_files:
                break
    
    return code_files


async def index_repository(repo_path: str, batch_size: int = 10):
    """
    Index all code files in a repository.
    
    Args:
        repo_path: Path to the repository
        batch_size: Number of files to process in each batch
    """
    root = Path(repo_path).resolve()
    
    if not root.exists():
        print(f"❌ Error: Path does not exist: {root}")
        return
    
    print(f"🔍 Scanning repository: {root}")
    code_files = find_code_files(root)
    print(f"📁 Found {len(code_files)} code files")
    
    if not code_files:
        print("❌ No code files found!")
        return
    
    # Start MCP server
    server_params = StdioServerParameters(
        command="python",
        args=["-m", "mcp_code_context.server"],
    )
    
    print("\n🚀 Starting MCP server...")
    
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            print("✅ Server initialized\n")
            
            # Process files in batches
            total_chunks = 0
            
            for i in range(0, len(code_files), batch_size):
                batch = code_files[i:i + batch_size]
                
                print(f"📦 Processing batch {i // batch_size + 1} ({len(batch)} files)...")
                
                # Read file contents
                files = []
                for file_path in batch:
                    try:
                        # Make path relative to root
                        rel_path = file_path.relative_to(root)
                        content = file_path.read_text(encoding="utf-8", errors="ignore")
                        files.append({
                            "path": str(rel_path),
                            "content": content,
                        })
                    except Exception as e:
                        print(f"  ⚠️  Warning: Could not read {file_path}: {e}")
                
                if not files:
                    continue
                
                # Add to index
                try:
                    result = await session.call_tool("add_code", {"files": files})
                    result_data = json.loads(result.content[0].text)
                    
                    if result_data["status"] == "success":
                        chunks_added = result_data["chunks_added"]
                        total_chunks += chunks_added
                        print(f"  ✅ Added {chunks_added} chunks")
                    else:
                        print(f"  ❌ Error: {result_data.get('message', 'Unknown error')}")
                
                except Exception as e:
                    print(f"  ❌ Error processing batch: {e}")
            
            # Get final statistics
            print("\n📊 Indexing complete! Getting statistics...")
            
            stats_result = await session.call_tool("get_stats", {})
            stats_data = json.loads(stats_result.content[0].text)
            
            print("\n" + "=" * 60)
            print("📈 Final Statistics:")
            print("=" * 60)
            print(f"  Total chunks: {stats_data['total_chunks']}")
            print(f"  Total lines: {stats_data['total_lines']}")
            print(f"  Languages: {json.dumps(stats_data['languages'], indent=4)}")
            print(f"  Chunk types: {json.dumps(stats_data['chunk_types'], indent=4)}")
            print("=" * 60)
            
            # Test a query
            print("\n🔍 Testing query: 'main function'...")
            query_result = await session.call_tool("query_code", {
                "query": "main function or entry point",
                "top_k": 3,
            })
            
            query_data = json.loads(query_result.content[0].text)
            print(f"\n📊 Found {query_data['count']} results:")
            
            for i, result in enumerate(query_data['results'], 1):
                print(f"\n  {i}. {result['path']} (score: {result['score']})")
                print(f"     {result['chunk_type']} at lines {result['start_line']}-{result['end_line']}")


async def interactive_query(repo_path: str):
    """
    Interactive query mode after indexing.
    
    Args:
        repo_path: Path to the repository (for display only)
    """
    server_params = StdioServerParameters(
        command="python",
        args=["-m", "mcp_code_context.server"],
    )
    
    print(f"🔍 Interactive Query Mode")
    print(f"Repository: {repo_path}")
    print("=" * 60)
    
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            
            while True:
                query = input("\n💬 Enter query (or 'quit' to exit): ").strip()
                
                if query.lower() in ['quit', 'exit', 'q']:
                    break
                
                if not query:
                    continue
                
                try:
                    result = await session.call_tool("query_code", {
                        "query": query,
                        "top_k": 5,
                    })
                    
                    data = json.loads(result.content[0].text)
                    
                    print(f"\n📊 Found {data['count']} results:\n")
                    
                    for i, r in enumerate(data['results'], 1):
                        print(f"{i}. {r['path']} (score: {r['score']})")
                        print(f"   {r['chunk_type']} at lines {r['start_line']}-{r['end_line']}")
                        print(f"   {r['snippet'][:150]}...\n")
                
                except Exception as e:
                    print(f"❌ Error: {e}")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python index_repository.py <path_to_repo>")
        print("Example: python index_repository.py /path/to/my/project")
        sys.exit(1)
    
    repo_path = sys.argv[1]
    
    # Index the repository
    asyncio.run(index_repository(repo_path))
    
    # Optional: Start interactive mode
    # asyncio.run(interactive_query(repo_path))

