# CodeMind

AI-powered code knowledge retrieval using embeddings via the Model Context Protocol (MCP).

## 🚀 Features

- **Semantic Code Search**: Uses `jinaai/jina-code-embeddings-1.5b` for high-quality code embeddings
- **Intelligent Chunking**: Automatically splits code into logical chunks (functions, classes)
- **Vector Storage**: Supports both in-memory and FAISS-based persistent storage
- **MCP Integration**: Seamlessly integrates with any MCP-compatible LLM client
- **Multi-language Support**: Works with Python, JavaScript, TypeScript, and more
- **Metadata Filtering**: Query specific files, directories, or languages

## 📦 Installation

```bash
# Clone the repository
git clone <your-repo-url>
cd mcp_server_code_context

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -e .

# For development
pip install -e ".[dev]"
```

## 🎯 Quick Start

### 1. Start CodeMind

```bash
python -m mcp_code_context.server
```

Or use the installed script:

```bash
codemind
```

### 2. Use with MCP Client

The server exposes the following tools:

#### `add_code` - Index code files

```json
{
  "files": [
    {
      "path": "src/main.py",
      "content": "def hello():\n    print('Hello, world!')"
    }
  ]
}
```

#### `query_code` - Search for relevant code

```json
{
  "query": "How does authentication work?",
  "top_k": 5
}
```

#### `list_files` - List indexed files

```json
{}
```

#### `clear_index` - Clear all indexed code

```json
{}
```

## 🏗️ Architecture

```
mcp_code_context/
├── server.py          # Main MCP server with FastMCP
├── embeddings.py      # Embedding generation with Jina
├── vector_store.py    # Vector storage (in-memory + FAISS)
├── chunker.py         # Intelligent code chunking
└── utils.py           # Helper utilities
```

## 🔧 Configuration

Set environment variables:

```bash
# Use FAISS for persistent storage (default: in-memory)
export USE_FAISS=true
export FAISS_INDEX_PATH="./vector_data/code.index"

# Model configuration
export EMBEDDING_MODEL="jinaai/jina-code-embeddings-1.5b"
export MAX_CHUNK_SIZE=1024
```

## 📖 Usage Examples

### Example 1: Index a Repository

```python
import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def index_repo():
    server_params = StdioServerParameters(
        command="python",
        args=["-m", "mcp_code_context.server"]
    )
    
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            
            # Add code files
            result = await session.call_tool("add_code", {
                "files": [
                    {"path": "main.py", "content": open("main.py").read()}
                ]
            })
            print(result)

asyncio.run(index_repo())
```

### Example 2: Query Code

```python
async def query_repo():
    # ... (same setup as above)
    
    result = await session.call_tool("query_code", {
        "query": "authentication logic",
        "top_k": 3
    })
    
    for chunk in result["results"]:
        print(f"File: {chunk['path']}")
        print(f"Snippet: {chunk['snippet']}")
        print(f"Score: {chunk['score']}")
        print("---")
```

## 🧪 Testing

```bash
# Run tests
pytest

# Run with coverage
pytest --cov=mcp_code_context
```

## 🛠️ Advanced Features

### Custom Chunking Strategies

The chunker automatically detects:
- Function definitions
- Class definitions
- Method definitions
- Top-level statements

### Metadata Filtering

Query specific subsets:

```json
{
  "query": "database connection",
  "top_k": 5,
  "filter": {
    "language": "python",
    "path_prefix": "src/db/"
  }
}
```

## 🤝 Contributing

Contributions welcome! Please feel free to submit a Pull Request.

## 📄 License

MIT License - see LICENSE file for details.

## 🙏 Acknowledgments

- [Jina AI](https://jina.ai/) for the excellent code embeddings model
- [Anthropic](https://anthropic.com/) for the MCP specification

