#!/usr/bin/env python3
"""
Verification script to check if MCP Code Context Server is properly installed.
"""

import sys
import importlib.util


def check_python_version():
    """Check if Python version is 3.10+"""
    print("🐍 Checking Python version...")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 10:
        print(f"   ✅ Python {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print(f"   ❌ Python {version.major}.{version.minor}.{version.micro} (need 3.10+)")
        return False


def check_package(package_name, display_name=None):
    """Check if a package is installed"""
    display_name = display_name or package_name
    spec = importlib.util.find_spec(package_name)
    if spec is not None:
        print(f"   ✅ {display_name}")
        return True
    else:
        print(f"   ❌ {display_name} (not installed)")
        return False


def check_dependencies():
    """Check if all required dependencies are installed"""
    print("\n📦 Checking dependencies...")
    
    packages = [
        ("mcp", "mcp"),
        ("transformers", "transformers"),
        ("torch", "torch"),
        ("numpy", "numpy"),
        ("faiss", "faiss-cpu"),
    ]
    
    all_ok = True
    for package, display in packages:
        if not check_package(package, display):
            all_ok = False
    
    return all_ok


def check_project_structure():
    """Check if project structure is correct"""
    print("\n📁 Checking project structure...")
    
    import os
    from pathlib import Path
    
    required_files = [
        "mcp_code_context/__init__.py",
        "mcp_code_context/server.py",
        "mcp_code_context/embeddings.py",
        "mcp_code_context/vector_store.py",
        "mcp_code_context/chunker.py",
        "examples/client_example.py",
        "examples/index_repository.py",
        "tests/test_embeddings.py",
        "pyproject.toml",
        "README.md",
    ]
    
    all_ok = True
    for file_path in required_files:
        if Path(file_path).exists():
            print(f"   ✅ {file_path}")
        else:
            print(f"   ❌ {file_path} (missing)")
            all_ok = False
    
    return all_ok


def check_imports():
    """Check if main modules can be imported"""
    print("\n🔧 Checking module imports...")
    
    modules = [
        "mcp_code_context",
        "mcp_code_context.server",
        "mcp_code_context.embeddings",
        "mcp_code_context.vector_store",
        "mcp_code_context.chunker",
    ]
    
    all_ok = True
    for module in modules:
        try:
            __import__(module)
            print(f"   ✅ {module}")
        except Exception as e:
            print(f"   ❌ {module} ({str(e)})")
            all_ok = False
    
    return all_ok


def test_basic_functionality():
    """Test basic functionality"""
    print("\n🧪 Testing basic functionality...")
    
    try:
        # Test chunker
        from mcp_code_context.chunker import chunk_code
        code = "def test(): pass"
        chunks = chunk_code(code, "test.py")
        print(f"   ✅ Chunker works ({len(chunks)} chunks)")
        
        # Test vector store
        from mcp_code_context.vector_store import create_vector_store
        store = create_vector_store(use_faiss=False)
        print(f"   ✅ Vector store works")
        
        # Note: We skip embeddings test as it requires downloading the model
        print(f"   ⏭️  Embeddings test skipped (requires model download)")
        
        return True
    except Exception as e:
        print(f"   ❌ Functionality test failed: {e}")
        return False


def main():
    """Run all checks"""
    print("=" * 60)
    print("MCP Code Context Server - Installation Verification")
    print("=" * 60)
    
    checks = [
        ("Python Version", check_python_version),
        ("Dependencies", check_dependencies),
        ("Project Structure", check_project_structure),
        ("Module Imports", check_imports),
        ("Basic Functionality", test_basic_functionality),
    ]
    
    results = []
    for name, check_func in checks:
        try:
            result = check_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n❌ Error during {name} check: {e}")
            results.append((name, False))
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 Summary")
    print("=" * 60)
    
    all_passed = True
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {name}")
        if not result:
            all_passed = False
    
    print("=" * 60)
    
    if all_passed:
        print("\n🎉 All checks passed! Installation is complete.")
        print("\nNext steps:")
        print("  1. Run the example: python examples/client_example.py")
        print("  2. Read the quick start: cat QUICKSTART.md")
        print("  3. Index your code: python examples/index_repository.py /path/to/code")
        return 0
    else:
        print("\n⚠️  Some checks failed. Please fix the issues above.")
        print("\nTroubleshooting:")
        print("  1. Make sure you're in the project root directory")
        print("  2. Activate the virtual environment: source venv/bin/activate")
        print("  3. Install dependencies: pip install -e .")
        print("  4. Check the README.md for detailed instructions")
        return 1


if __name__ == "__main__":
    sys.exit(main())

