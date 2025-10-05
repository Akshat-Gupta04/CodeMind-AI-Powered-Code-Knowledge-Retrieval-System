#!/usr/bin/env python3
"""
Test script to verify Claude Desktop integration is working.
This simulates what Claude Desktop will do when it connects to CodeMind.
"""

import asyncio
import json
import os
import sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def test_mcp_server():
    """Test CodeMind as Claude Desktop would use it."""

    print("=" * 70)
    print("🧪 Testing CodeMind for Claude Desktop Integration")
    print("=" * 70)
    print()
    
    # Get paths
    script_dir = os.path.dirname(os.path.abspath(__file__))
    python_path = os.path.join(script_dir, "venv", "bin", "python")
    index_path = os.path.join(script_dir, "vector_data", "code.index")
    
    print(f"📍 Project: {script_dir}")
    print(f"🐍 Python: {python_path}")
    print(f"💾 Index: {index_path}")
    print()
    
    # Configure server parameters (same as Claude Desktop config)
    server_params = StdioServerParameters(
        command=python_path,
        args=["-m", "mcp_code_context.server"],
        env={
            "USE_FAISS": "true",
            "FAISS_INDEX_PATH": index_path,
            "PYTHONPATH": script_dir,
            "KMP_DUPLICATE_LIB_OK": "TRUE"  # Fix OpenMP conflict
        }
    )
    
    print("🚀 Starting MCP server...")
    print()
    
    try:
        async with stdio_client(server_params) as (read, write):
            async with ClientSession(read, write) as session:
                # Initialize
                await session.initialize()
                print("✅ Server initialized successfully!")
                print()
                
                # Test 1: List available tools
                print("─" * 70)
                print("Test 1: List Available Tools")
                print("─" * 70)
                tools_response = await session.list_tools()
                tools = tools_response.tools
                print(f"Available tools: {len(tools)}")
                for tool in tools:
                    print(f"  • {tool.name}: {tool.description[:60]}...")
                print()
                
                # Test 2: Add some code
                print("─" * 70)
                print("Test 2: Index Sample Code")
                print("─" * 70)
                
                sample_code = {
                    "test.py": '''
def calculate_sum(numbers):
    """Calculate the sum of a list of numbers."""
    return sum(numbers)

def calculate_average(numbers):
    """Calculate the average of a list of numbers."""
    if not numbers:
        return 0
    return sum(numbers) / len(numbers)

class Calculator:
    """A simple calculator class."""
    
    def add(self, a, b):
        return a + b
    
    def subtract(self, a, b):
        return a - b
'''
                }
                
                files = [{"path": path, "content": content} 
                        for path, content in sample_code.items()]
                
                result = await session.call_tool("add_code", {"files": files})
                data = json.loads(result.content[0].text)
                
                print(f"Status: {data['status']}")
                print(f"Files processed: {data['files_processed']}")
                print(f"Chunks added: {data['chunks_added']}")
                print(f"Total chunks: {data['total_chunks']}")
                print()
                
                # Test 3: Query the code
                print("─" * 70)
                print("Test 3: Semantic Search Query")
                print("─" * 70)
                
                query = "How do I calculate an average?"
                print(f"Query: '{query}'")
                print()
                
                result = await session.call_tool("query_code", {
                    "query": query,
                    "top_k": 2
                })
                
                data = json.loads(result.content[0].text)
                
                print(f"Found {data['count']} results:")
                for i, r in enumerate(data['results'], 1):
                    print(f"\n  Result {i}:")
                    print(f"    File: {r['path']}")
                    print(f"    Type: {r['chunk_type']}")
                    print(f"    Score: {r['score']:.4f}")
                    print(f"    Lines: {r['start_line']}-{r['end_line']}")
                    print(f"    Preview: {r['snippet'][:100]}...")
                print()
                
                # Test 4: List files
                print("─" * 70)
                print("Test 4: List Indexed Files")
                print("─" * 70)
                
                result = await session.call_tool("list_files", {})
                data = json.loads(result.content[0].text)
                
                print(f"Total files: {data['total_files']}")
                print(f"Total chunks: {data['total_chunks']}")
                for file_info in data['files']:
                    print(f"  • {file_info['path']} ({file_info['language']})")
                    print(f"    Chunks: {file_info['chunk_count']}")
                print()
                
                # Test 5: Get statistics
                print("─" * 70)
                print("Test 5: Get Statistics")
                print("─" * 70)
                
                result = await session.call_tool("get_stats", {})
                data = json.loads(result.content[0].text)
                
                print(f"Total chunks: {data['total_chunks']}")
                print(f"Total lines: {data['total_lines']}")
                print(f"Languages: {data['languages']}")
                print(f"Chunk types: {data['chunk_types']}")
                print()
                
                print("=" * 70)
                print("✅ All Tests Passed!")
                print("=" * 70)
                print()
                print("🎉 CodeMind is working correctly!")
                print()
                print("Next steps:")
                print("  1. Restart Claude Desktop (quit completely and reopen)")
                print("  2. In Claude, try these queries:")
                print()
                print("     'Can you list the tools available in CodeMind?'")
                print("     'Search my code for calculator functions'")
                print("     'What files are indexed in CodeMind?'")
                print("     'Show me statistics about the CodeMind index'")
                print()
                
                return True
                
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    result = asyncio.run(test_mcp_server())
    sys.exit(0 if result else 1)

