#!/usr/bin/env python3
"""
Quick demo showing semantic search capabilities.
This will download the embedding model on first run (~1.5GB).
"""

import asyncio
import json
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


# Sample code to index
SAMPLE_CODE = {
    "database.py": '''
import psycopg2
from contextlib import contextmanager

class DatabaseConnection:
    """Manages PostgreSQL database connections."""
    
    def __init__(self, host, port, database, user, password):
        self.host = host
        self.port = port
        self.database = database
        self.user = user
        self.password = password
        self.connection = None
    
    def connect(self):
        """Establish connection to the database."""
        self.connection = psycopg2.connect(
            host=self.host,
            port=self.port,
            database=self.database,
            user=self.user,
            password=self.password
        )
        return self.connection
    
    @contextmanager
    def get_cursor(self):
        """Get a database cursor with automatic cleanup."""
        cursor = self.connection.cursor()
        try:
            yield cursor
            self.connection.commit()
        except Exception as e:
            self.connection.rollback()
            raise e
        finally:
            cursor.close()
''',
    
    "auth.py": '''
import bcrypt
import jwt
from datetime import datetime, timedelta

def hash_password(password: str) -> str:
    """Hash a password using bcrypt."""
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')

def verify_password(password: str, hashed: str) -> bool:
    """Verify a password against its hash."""
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))

def generate_token(user_id: int, secret_key: str, expires_in_hours: int = 24) -> str:
    """Generate a JWT token for a user."""
    payload = {
        'user_id': user_id,
        'exp': datetime.utcnow() + timedelta(hours=expires_in_hours),
        'iat': datetime.utcnow()
    }
    token = jwt.encode(payload, secret_key, algorithm='HS256')
    return token

def validate_token(token: str, secret_key: str) -> dict:
    """Validate and decode a JWT token."""
    try:
        payload = jwt.decode(token, secret_key, algorithms=['HS256'])
        return {'valid': True, 'user_id': payload['user_id']}
    except jwt.ExpiredSignatureError:
        return {'valid': False, 'error': 'Token expired'}
    except jwt.InvalidTokenError:
        return {'valid': False, 'error': 'Invalid token'}
''',
    
    "api_routes.py": '''
from fastapi import FastAPI, HTTPException, Depends, Header
from pydantic import BaseModel
from typing import Optional

app = FastAPI()

class UserCreate(BaseModel):
    username: str
    email: str
    password: str

class UserLogin(BaseModel):
    username: str
    password: str

@app.post("/api/users/register")
async def register_user(user: UserCreate):
    """Register a new user account."""
    # Check if user exists
    existing = db.get_user_by_username(user.username)
    if existing:
        raise HTTPException(status_code=400, detail="Username already exists")
    
    # Hash password and create user
    hashed_pw = hash_password(user.password)
    user_id = db.create_user(user.username, user.email, hashed_pw)
    
    return {"user_id": user_id, "message": "User created successfully"}

@app.post("/api/users/login")
async def login_user(credentials: UserLogin):
    """Authenticate user and return JWT token."""
    user = db.get_user_by_username(credentials.username)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    if not verify_password(credentials.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    token = generate_token(user.id, SECRET_KEY)
    return {"token": token, "user_id": user.id}

@app.get("/api/users/me")
async def get_current_user(authorization: Optional[str] = Header(None)):
    """Get current user information from JWT token."""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid token")
    
    token = authorization.split(" ")[1]
    result = validate_token(token, SECRET_KEY)
    
    if not result['valid']:
        raise HTTPException(status_code=401, detail=result['error'])
    
    user = db.get_user_by_id(result['user_id'])
    return {"username": user.username, "email": user.email}
''',
}


async def run_demo():
    """Run the semantic search demo."""
    print("=" * 70)
    print("🚀 MCP Code Context Server - Semantic Search Demo")
    print("=" * 70)
    print("\n⏳ Starting server and loading embedding model...")
    print("   (First run will download ~1.5GB model - this may take a few minutes)")
    print()
    
    server_params = StdioServerParameters(
        command="python",
        args=["-m", "mcp_code_context.server"]
    )
    
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            
            print("✅ Server initialized!\n")
            
            # Index the sample code
            print("📝 Indexing sample code...")
            files = [{"path": path, "content": content} for path, content in SAMPLE_CODE.items()]
            result = await session.call_tool("add_code", {"files": files})
            data = json.loads(result.content[0].text)
            print(f"   ✅ Indexed {data['chunks_added']} code chunks\n")
            
            # Run semantic queries
            queries = [
                "How do I connect to the database?",
                "Show me password hashing code",
                "API endpoint for user login",
                "JWT token generation",
                "How to validate authentication tokens?",
            ]
            
            print("=" * 70)
            print("🔍 Running Semantic Queries")
            print("=" * 70)
            
            for i, query in enumerate(queries, 1):
                print(f"\n{'─' * 70}")
                print(f"Query {i}: \"{query}\"")
                print('─' * 70)
                
                result = await session.call_tool("query_code", {
                    "query": query,
                    "top_k": 2
                })
                
                data = json.loads(result.content[0].text)
                
                if data['results']:
                    for j, r in enumerate(data['results'], 1):
                        print(f"\n  Result {j} - {r['path']} (Score: {r['score']:.4f})")
                        print(f"  Type: {r['chunk_type']} | Lines: {r['start_line']}-{r['end_line']}")
                        print(f"\n  Code Preview:")
                        # Show first 5 lines
                        lines = r['snippet'].split('\n')[:5]
                        for line in lines:
                            print(f"    {line}")
                        if len(r['snippet'].split('\n')) > 5:
                            print("    ...")
                else:
                    print("  No results found")
            
            # Show statistics
            print(f"\n{'=' * 70}")
            print("📊 Index Statistics")
            print('=' * 70)
            
            stats_result = await session.call_tool("get_stats", {})
            stats = json.loads(stats_result.content[0].text)
            
            print(f"\n  Total Chunks: {stats['total_chunks']}")
            print(f"  Total Lines: {stats['total_lines']}")
            print(f"  Languages: {stats['languages']}")
            print(f"  Chunk Types: {stats['chunk_types']}")
            
            print(f"\n{'=' * 70}")
            print("✅ Demo Complete!")
            print('=' * 70)
            print("\n💡 Key Takeaways:")
            print("  • Natural language queries find relevant code semantically")
            print("  • No keyword matching needed - understands meaning")
            print("  • Works across different files and contexts")
            print("  • Fast retrieval with similarity scores")
            print("\n🎯 Try it yourself:")
            print("  python examples/index_repository.py /path/to/your/code")
            print()


if __name__ == "__main__":
    asyncio.run(run_demo())

