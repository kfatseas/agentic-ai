# Contributing to local-agentic-services

Thank you for considering contributing! This document provides guidelines for contributing to the project.

## Code of Conduct

Be respectful, constructive, and professional in all interactions.

## How to Contribute

### Reporting Bugs

1. Check existing issues first
2. Include:
   - Python version
   - OS version
   - Steps to reproduce
   - Expected vs actual behavior
   - Relevant logs

### Suggesting Features

1. Open an issue with `[Feature Request]` prefix
2. Describe the use case
3. Explain why it fits the project's goals

### Pull Requests

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Make your changes
4. Add tests
5. Run tests: `pytest`
6. Format code: `black .` and `ruff check .`
7. Commit with clear messages
8. Push and create a PR

## Development Setup

```powershell
# Clone
git clone <repo-url>
cd local-agentic-services

# Virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1

# Install with dev dependencies
pip install -e ".[dev]"

# Initialize
python scripts/init_db.py
```

## Code Style

- Follow PEP 8
- Use type hints
- Use docstrings (Google style)
- Max line length: 100
- Format with Black
- Lint with Ruff

## Testing

- Write tests for new features
- Maintain >80% coverage
- Run: `pytest tests/`
- Integration tests in `tests/integration/`
- Unit tests in `tests/unit/`

## Documentation

- Update README.md for major changes
- Add docstrings to all public functions
- Update QUICKSTART.md if setup changes
- Document new configuration options

## Project Priorities

1. **Local-first**: No cloud dependencies
2. **Privacy**: Data stays on user's machine
3. **Approval-first**: Actions require human approval
4. **Simplicity**: Avoid over-engineering
5. **Windows-friendly**: Primary target platform

## What We Accept

✅ Bug fixes
✅ Performance improvements
✅ Documentation improvements
✅ New parsers (file formats)
✅ New agent graphs (with clear use cases)
✅ Test coverage improvements
✅ Security enhancements

## What We Don't Accept

❌ Cloud service integrations
❌ External API dependencies
❌ Autonomous actions without approval
❌ Breaking changes without discussion
❌ Features that compromise privacy
❌ Over-complicated abstractions

## Review Process

1. Automated checks must pass
2. Code review by maintainer
3. Testing on Windows
4. Documentation review
5. Merge to main

## Questions?

Open a discussion or issue!
