# CodeMind - Quick Reference Card

## 🎯 What is CodeMind?

AI-powered semantic code search via Model Context Protocol (MCP)

---

## 🚀 Quick Start

### Start Server
```bash
python -m mcp_code_context.server
```

### Index Code
```bash
python examples/index_repository.py /path/to/your/project
```

### Use with Claude
```
"What tools are available in CodeMind?"
"Search CodeMind for authentication"
```

---

## 📋 Commands

| Action | Command |
|--------|---------|
| Start server | `python -m mcp_code_context.server` |
| Index repository | `python examples/index_repository.py <path>` |
| Test integration | `python test_claude_integration.py` |
| View config | `cat ~/Library/Application\ Support/Claude/claude_desktop_config.json` |

---

## 💬 Claude Queries

### Basic Queries
```
"What tools are in CodeMind?"
"List files in CodeMind"
"Show CodeMind statistics"
```

### Search Queries
```
"Search CodeMind for authentication code"
"Find database connection code in CodeMind"
"Show me API endpoints in CodeMind"
```

### Specific Queries
```
"Get the content of auth.py from CodeMind"
"How many files are indexed in CodeMind?"
"What languages are in CodeMind?"
```

---

## 🔧 Configuration

### Location
```
~/Library/Application Support/Claude/claude_desktop_config.json
```

### Structure
```json
{
  "mcpServers": {
    "CodeMind": {
      "command": "/path/to/venv/bin/python",
      "args": ["-m", "mcp_code_context.server"],
      "env": {
        "USE_FAISS": "true",
        "FAISS_INDEX_PATH": "/path/to/index.faiss",
        "PYTHONPATH": "/path/to/project",
        "KMP_DUPLICATE_LIB_OK": "TRUE"
      }
    }
  }
}
```

---

## 🛠️ Tools Available

| Tool | Description |
|------|-------------|
| `add_code` | Index code files |
| `query_code` | Semantic search |
| `list_files` | List indexed files |
| `get_file_content` | Get specific file |
| `clear_index` | Clear the index |
| `get_stats` | Get statistics |

---

## 📊 Example Workflow

### 1. Index Your Project
```bash
cd /Users/akshatgupta/Documents/mcp_server_code_context
source venv/bin/activate
python examples/index_repository.py ~/projects/my-app
```

### 2. Restart Claude Desktop
```bash
# Quit Claude Desktop (Cmd+Q)
# Reopen Claude Desktop
```

### 3. Query Your Code
```
You: "Search CodeMind for authentication functions"

Claude: I found 3 relevant code chunks:
1. auth.py (lines 15-28) - authenticate_user function
2. middleware.py (lines 45-60) - auth_middleware
3. utils.py (lines 10-15) - validate_token
```

---

## 🔍 Search Tips

### Good Queries
✅ "Find authentication code"
✅ "Show database connection logic"
✅ "How does the API handle errors?"
✅ "Find all class definitions"

### Less Effective
❌ "Show me line 42"
❌ "Find the word 'function'"
❌ "List all variables"

**Tip:** Use natural language describing what the code *does*, not what it *looks like*.

---

## 📁 File Structure

```
mcp_server_code_context/
├── mcp_code_context/
│   ├── server.py          # Main server (CodeMind)
│   ├── embeddings.py      # Embedding model
│   ├── vector_store.py    # FAISS storage
│   └── chunker.py         # Code chunking
├── examples/
│   ├── index_repository.py
│   └── client_example.py
├── vector_data/
│   └── code.index         # FAISS index
├── README.md
├── CODEMIND_READY.md      # Setup guide
└── QUICK_REFERENCE.md     # This file
```

---

## 🐛 Troubleshooting

### Server Won't Start
```bash
# Check Python version (need 3.10+)
python --version

# Reinstall dependencies
pip install -e .
```

### Claude Can't See CodeMind
```bash
# Verify config
cat ~/Library/Application\ Support/Claude/claude_desktop_config.json

# Restart Claude Desktop completely
# (Quit with Cmd+Q, not just close window)
```

### No Results from Search
```bash
# Check if files are indexed
python -c "
from mcp_code_context.vector_store import create_vector_store
vs = create_vector_store(use_faiss=True)
print(f'Chunks: {vs.get_stats()}')
"
```

---

## 📚 Documentation

| File | Description |
|------|-------------|
| `README.md` | Project overview |
| `CODEMIND_READY.md` | Complete setup guide |
| `GETTING_STARTED.md` | Installation guide |
| `QUICKSTART.md` | 5-minute quick start |
| `USAGE.md` | Detailed usage |
| `ARCHITECTURE.md` | Technical details |
| `CLAUDE_DESKTOP_SETUP.md` | Claude integration |
| `RENAME_SUMMARY.md` | Rename details |

---

## 🎨 Branding

**Name:** CodeMind  
**Tagline:** AI-powered code knowledge retrieval  
**Command:** `codemind`  
**Server ID:** CodeMind  
**Package:** codemind  

---

## ⚡ Pro Tips

1. **Index Once, Query Many**
   - Index your project once, then query it repeatedly
   - No need to re-index unless code changes

2. **Use Natural Language**
   - "Find authentication code" works better than "find auth"
   - Describe what the code does, not keywords

3. **Multiple Projects**
   - Set up multiple CodeMind instances with different FAISS_INDEX_PATH
   - Name them "CodeMind-ProjectA", "CodeMind-ProjectB", etc.

4. **Persistent Storage**
   - Set `USE_FAISS=true` to save index to disk
   - Index persists across restarts

5. **Large Projects**
   - FAISS handles millions of code chunks efficiently
   - No performance degradation with large codebases

---

## 🔗 Quick Links

- **Project:** `/Users/akshatgupta/Documents/mcp_server_code_context`
- **Config:** `~/Library/Application Support/Claude/claude_desktop_config.json`
- **Index:** `/Users/akshatgupta/Documents/mcp_server_code_context/vector_data/code.index`
- **Venv:** `/Users/akshatgupta/Documents/mcp_server_code_context/venv`

---

## ✅ Checklist

Before using CodeMind:

- [ ] Virtual environment activated
- [ ] Dependencies installed (`pip install -e .`)
- [ ] Code indexed (`python examples/index_repository.py <path>`)
- [ ] Claude Desktop config updated
- [ ] Claude Desktop restarted
- [ ] Test query successful

---

## 🎉 You're Ready!

**Start by asking Claude:**
```
"What can CodeMind do?"
```

**Then try:**
```
"Search CodeMind for [what you're looking for]"
```

---

**CodeMind** - Making code searchable through AI 🧠✨

