#!/bin/bash
# Setup script for Claude Desktop integration

set -e

echo "🔧 Setting up CodeMind for Claude Desktop"
echo "=========================================================="

# Get the absolute path to this directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PYTHON_PATH="$SCRIPT_DIR/venv/bin/python"
INDEX_PATH="$SCRIPT_DIR/vector_data/code.index"
CLAUDE_CONFIG="$HOME/Library/Application Support/Claude/claude_desktop_config.json"

echo ""
echo "📍 Project directory: $SCRIPT_DIR"
echo "🐍 Python path: $PYTHON_PATH"
echo "💾 Index path: $INDEX_PATH"
echo "⚙️  Claude config: $CLAUDE_CONFIG"
echo ""

# Check if virtual environment exists
if [ ! -f "$PYTHON_PATH" ]; then
    echo "❌ Virtual environment not found!"
    echo "   Please run: ./setup.sh first"
    exit 1
fi

# Create vector_data directory if it doesn't exist
mkdir -p "$SCRIPT_DIR/vector_data"

# Index the project itself as a demo
echo "📝 Indexing this project as a demo..."
source "$SCRIPT_DIR/venv/bin/activate"
python examples/index_repository.py "$SCRIPT_DIR/mcp_code_context" 2>&1 | head -20

echo ""
echo "✅ Indexing complete!"
echo ""

# Create Claude Desktop config
echo "📝 Creating Claude Desktop configuration..."

# Check if config file exists
if [ -f "$CLAUDE_CONFIG" ]; then
    echo "⚠️  Config file already exists. Creating backup..."
    cp "$CLAUDE_CONFIG" "$CLAUDE_CONFIG.backup.$(date +%Y%m%d_%H%M%S)"
    echo "   Backup saved to: $CLAUDE_CONFIG.backup.*"
fi

# Create the config
cat > "$CLAUDE_CONFIG" << EOF
{
  "mcpServers": {
    "code-context": {
      "command": "$PYTHON_PATH",
      "args": ["-m", "mcp_code_context.server"],
      "env": {
        "USE_FAISS": "true",
        "FAISS_INDEX_PATH": "$INDEX_PATH",
        "PYTHONPATH": "$SCRIPT_DIR"
      }
    }
  }
}
EOF

echo "✅ Configuration created!"
echo ""

# Display the config
echo "📄 Configuration contents:"
echo "─────────────────────────────────────────────────────────"
cat "$CLAUDE_CONFIG"
echo "─────────────────────────────────────────────────────────"
echo ""

# Test the server
echo "🧪 Testing MCP server..."
echo ""

# Create a test script
cat > /tmp/test_mcp_server.py << 'TESTEOF'
import asyncio
import json
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
import sys

async def test_server():
    server_params = StdioServerParameters(
        command=sys.argv[1],
        args=["-m", "mcp_code_context.server"],
        env={"USE_FAISS": "true", "FAISS_INDEX_PATH": sys.argv[2], "PYTHONPATH": sys.argv[3]}
    )
    
    try:
        async with stdio_client(server_params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                
                # Test list_files
                result = await session.call_tool("list_files", {})
                data = json.loads(result.content[0].text)
                
                print(f"✅ Server is working!")
                print(f"   Total files indexed: {data['total_files']}")
                print(f"   Total chunks: {data['total_chunks']}")
                return True
    except Exception as e:
        print(f"❌ Server test failed: {e}")
        return False

if __name__ == "__main__":
    result = asyncio.run(test_server())
    sys.exit(0 if result else 1)
TESTEOF

python /tmp/test_mcp_server.py "$PYTHON_PATH" "$INDEX_PATH" "$SCRIPT_DIR"
TEST_RESULT=$?

echo ""

if [ $TEST_RESULT -eq 0 ]; then
    echo "=========================================================="
    echo "✅ Setup Complete!"
    echo "=========================================================="
    echo ""
    echo "Next steps:"
    echo "  1. Restart Claude Desktop (quit completely and reopen)"
    echo "  2. In Claude, try asking:"
    echo "     'Can you list the files in CodeMind?'"
    echo "     'Search my code for embedding functions'"
    echo "     'What tools are available in CodeMind?'"
    echo ""
    echo "📚 The server has indexed the mcp_code_context package"
    echo "   You can index your own code with:"
    echo "   python examples/index_repository.py /path/to/your/code"
    echo ""
else
    echo "=========================================================="
    echo "⚠️  Setup completed but server test failed"
    echo "=========================================================="
    echo ""
    echo "The configuration has been created, but there may be an issue."
    echo "Please check the error messages above."
    echo ""
fi

# Cleanup
rm -f /tmp/test_mcp_server.py

