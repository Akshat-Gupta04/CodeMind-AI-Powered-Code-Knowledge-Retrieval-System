"""
Example MCP client for testing the code context server.
"""

import asyncio
import json
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def run_example():
    """Run example interactions with the MCP server."""
    
    # Configure server parameters
    server_params = StdioServerParameters(
        command="python",
        args=["-m", "mcp_code_context.server"],
        env=None,
    )
    
    print("🚀 Starting MCP Code Context Server...")
    print("=" * 60)
    
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            # Initialize the session
            await session.initialize()
            
            print("\n✅ Server initialized successfully!")
            print("=" * 60)
            
            # Example 1: Add some code files
            print("\n📝 Example 1: Adding code files to index...")
            
            sample_code = {
                "main.py": '''
def authenticate_user(username: str, password: str) -> bool:
    """Authenticate a user with username and password."""
    # Hash the password
    hashed = hash_password(password)
    
    # Check against database
    user = db.get_user(username)
    if user and user.password_hash == hashed:
        return True
    return False

def hash_password(password: str) -> str:
    """Hash a password using bcrypt."""
    import bcrypt
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

class UserManager:
    """Manages user operations."""
    
    def __init__(self, db_connection):
        self.db = db_connection
    
    def create_user(self, username: str, email: str, password: str):
        """Create a new user account."""
        hashed_pw = hash_password(password)
        self.db.insert_user(username, email, hashed_pw)
        return True
    
    def delete_user(self, username: str):
        """Delete a user account."""
        self.db.delete_user(username)
''',
                "api.py": '''
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

class LoginRequest(BaseModel):
    username: str
    password: str

@app.post("/login")
async def login(request: LoginRequest):
    """Handle user login."""
    if authenticate_user(request.username, request.password):
        token = generate_token(request.username)
        return {"token": token, "status": "success"}
    raise HTTPException(status_code=401, detail="Invalid credentials")

@app.get("/users/{username}")
async def get_user(username: str):
    """Get user information."""
    user = db.get_user(username)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user.to_dict()
''',
            }
            
            # Add files to index
            files = [{"path": path, "content": content} for path, content in sample_code.items()]
            result = await session.call_tool("add_code", {"files": files})
            
            print(f"✅ Added {result.content[0].text}")
            print(json.dumps(json.loads(result.content[0].text), indent=2))
            
            # Example 2: Query the code
            print("\n🔍 Example 2: Querying for authentication code...")
            
            query_result = await session.call_tool("query_code", {
                "query": "How does user authentication work?",
                "top_k": 3,
            })
            
            query_data = json.loads(query_result.content[0].text)
            print(f"\n📊 Found {query_data['count']} relevant chunks:")
            
            for i, result in enumerate(query_data['results'], 1):
                print(f"\n--- Result {i} (Score: {result['score']}) ---")
                print(f"File: {result['path']}")
                print(f"Type: {result['chunk_type']} ({result['language']})")
                print(f"Lines: {result['start_line']}-{result['end_line']}")
                print(f"\nSnippet:\n{result['snippet']}")
            
            # Example 3: Query for API endpoints
            print("\n\n🔍 Example 3: Querying for API endpoints...")
            
            api_result = await session.call_tool("query_code", {
                "query": "API endpoint for user login",
                "top_k": 2,
            })
            
            api_data = json.loads(api_result.content[0].text)
            print(f"\n📊 Found {api_data['count']} relevant chunks:")
            
            for i, result in enumerate(api_data['results'], 1):
                print(f"\n--- Result {i} (Score: {result['score']}) ---")
                print(f"File: {result['path']}")
                print(f"Snippet:\n{result['snippet']}")
            
            # Example 4: List all files
            print("\n\n📋 Example 4: Listing all indexed files...")
            
            list_result = await session.call_tool("list_files", {})
            list_data = json.loads(list_result.content[0].text)
            
            print(f"\n📊 Total files: {list_data['total_files']}")
            print(f"📊 Total chunks: {list_data['total_chunks']}")
            
            for file_info in list_data['files']:
                print(f"\n  📄 {file_info['path']} ({file_info['language']})")
                print(f"     Chunks: {file_info['chunk_count']}")
                print(f"     Types: {file_info['chunk_types']}")
            
            # Example 5: Get statistics
            print("\n\n📊 Example 5: Getting index statistics...")
            
            stats_result = await session.call_tool("get_stats", {})
            stats_data = json.loads(stats_result.content[0].text)
            
            print(f"\n📈 Statistics:")
            print(f"  Total chunks: {stats_data['total_chunks']}")
            print(f"  Total lines: {stats_data['total_lines']}")
            print(f"  Languages: {stats_data['languages']}")
            print(f"  Chunk types: {stats_data['chunk_types']}")
            
            print("\n" + "=" * 60)
            print("✅ All examples completed successfully!")
            print("=" * 60)


async def simple_query_example():
    """Simple example of querying the server."""
    server_params = StdioServerParameters(
        command="python",
        args=["-m", "mcp_code_context.server"],
    )
    
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            
            # Query
            result = await session.call_tool("query_code", {
                "query": "database connection",
                "top_k": 5,
            })
            
            data = json.loads(result.content[0].text)
            for r in data['results']:
                print(f"{r['path']}: {r['snippet'][:100]}...")


if __name__ == "__main__":
    # Run the full example
    asyncio.run(run_example())
    
    # Or run simple query
    # asyncio.run(simple_query_example())

