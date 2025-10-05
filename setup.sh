#!/bin/bash
# Setup script for MCP Code Context Server

set -e

echo "🚀 Setting up MCP Code Context Server..."
echo "========================================"

# Check Python version
echo "📋 Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "   Found Python $python_version"

# Create virtual environment
echo ""
echo "📦 Creating virtual environment..."
python3 -m venv venv
echo "   ✅ Virtual environment created"

# Activate virtual environment
echo ""
echo "🔧 Activating virtual environment..."
source venv/bin/activate
echo "   ✅ Virtual environment activated"

# Upgrade pip
echo ""
echo "⬆️  Upgrading pip..."
pip install --upgrade pip > /dev/null 2>&1
echo "   ✅ pip upgraded"

# Install dependencies
echo ""
echo "📥 Installing dependencies..."
echo "   This may take a few minutes..."
pip install -e . > /dev/null 2>&1
echo "   ✅ Dependencies installed"

# Create directories
echo ""
echo "📁 Creating directories..."
mkdir -p vector_data
mkdir -p logs
echo "   ✅ Directories created"

# Download model (optional, will happen on first run anyway)
echo ""
echo "🤖 Pre-downloading embedding model (optional)..."
echo "   This will download ~1.5GB. You can skip this and it will download on first run."
read -p "   Download now? (y/N): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]
then
    python3 -c "from transformers import AutoModel, AutoTokenizer; AutoTokenizer.from_pretrained('jinaai/jina-code-embeddings-1.5b', trust_remote_code=True); AutoModel.from_pretrained('jinaai/jina-code-embeddings-1.5b', trust_remote_code=True)"
    echo "   ✅ Model downloaded"
else
    echo "   ⏭️  Skipped model download"
fi

echo ""
echo "========================================"
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "  1. Activate the virtual environment:"
echo "     source venv/bin/activate"
echo ""
echo "  2. Run the example:"
echo "     python examples/client_example.py"
echo ""
echo "  3. Or index your own repository:"
echo "     python examples/index_repository.py /path/to/your/code"
echo ""
echo "  4. Read the quick start guide:"
echo "     cat QUICKSTART.md"
echo ""
echo "Happy coding! 🎉"

