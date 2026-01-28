"""Verify setup and dependencies."""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))


def check_python_version():
    """Check Python version."""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 10):
        print("❌ Python 3.10+ required. Current:", f"{version.major}.{version.minor}")
        return False
    print(f"✅ Python {version.major}.{version.minor}.{version.micro}")
    return True


def check_imports():
    """Check critical imports."""
    checks = [
        ("fastapi", "FastAPI"),
        ("sqlmodel", "SQLModel"),
        ("pydantic", "Pydantic v2"),
        ("numpy", "NumPy"),
    ]

    optional_checks = [
        ("llama_cpp", "llama-cpp-python (LLM runtime)"),
        ("sentence_transformers", "sentence-transformers (embeddings)"),
        ("pypdf", "pypdf (PDF parsing)"),
        ("docx", "python-docx (DOCX parsing)"),
        ("bs4", "beautifulsoup4 (HTML parsing)"),
        ("openpyxl", "openpyxl (XLSX parsing)"),
        ("pytesseract", "pytesseract (OCR)"),
    ]

    all_ok = True

    print("\n📦 Required Dependencies:")
    for module, name in checks:
        try:
            __import__(module)
            print(f"  ✅ {name}")
        except ImportError:
            print(f"  ❌ {name} - Run: pip install {module}")
            all_ok = False

    print("\n📦 Optional Dependencies:")
    for module, name in optional_checks:
        try:
            __import__(module)
            print(f"  ✅ {name}")
        except ImportError:
            print(f"  ⚠️  {name} - Optional but recommended")

    return all_ok


def check_config():
    """Check configuration."""
    from core.config import settings

    print("\n⚙️  Configuration:")

    # Check LLM model
    if settings.llm_model_path.exists():
        print(f"  ✅ LLM model: {settings.llm_model_path}")
    else:
        print(f"  ❌ LLM model not found: {settings.llm_model_path}")
        print("     Download a GGUF model and update .env")

    # Check directories
    try:
        settings.ensure_directories()
        print(f"  ✅ Data directory: {settings.data_dir}")
    except Exception as e:
        print(f"  ❌ Failed to create directories: {e}")
        return False

    # Check OCR
    if settings.ocr_enabled:
        try:
            import pytesseract
            pytesseract.get_tesseract_version()
            print(f"  ✅ Tesseract OCR: {settings.tesseract_path}")
        except Exception:
            print(f"  ⚠️  Tesseract not found (OCR disabled in practice)")
            print("     See: scripts/install_ocr_windows.md")

    return True


def check_database():
    """Check database."""
    print("\n💾 Database:")

    try:
        from core.storage import init_db

        init_db()
        print("  ✅ Database initialized")
        return True
    except Exception as e:
        print(f"  ❌ Database error: {e}")
        return False


def main():
    """Run all checks."""
    print("🔍 Verifying local-agentic-services setup...\n")

    checks = [
        ("Python Version", check_python_version),
        ("Dependencies", check_imports),
        ("Configuration", check_config),
        ("Database", check_database),
    ]

    results = []
    for name, check_func in checks:
        try:
            result = check_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n❌ {name} check failed: {e}")
            results.append((name, False))

    # Summary
    print("\n" + "=" * 60)
    print("📊 Setup Summary:")
    print("=" * 60)

    all_passed = True
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"  {status} - {name}")
        if not result:
            all_passed = False

    print("=" * 60)

    if all_passed:
        print("\n🎉 Setup verified! You're ready to go!")
        print("\nNext steps:")
        print("  1. Download an LLM model (GGUF format)")
        print("  2. Update .env with model path")
        print("  3. Run: .\\scripts\\run_api.ps1")
        print("  4. Visit: http://localhost:8000")
        return 0
    else:
        print("\n⚠️  Some checks failed. Please fix the issues above.")
        print("   See QUICKSTART.md for detailed setup instructions.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
