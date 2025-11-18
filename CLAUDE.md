# CLAUDE.md - AI Assistant Guide

## Project Overview

**NHL_PLAYER_NORMILIZER_APP** is a Python application designed to normalize player IDs and names to NHL.com standardized IDs and names. This tool addresses the common problem of inconsistent player identification across different data sources, rosters, and APIs.

### Project Status
- **Stage**: Early development / Initial setup
- **Language**: Python
- **License**: Apache 2.0
- **Repository**: NHL_PLAYER_NORMILIZER_APP

## Project Goals

The primary objective is to create a robust normalization system that:
1. Maps player names from various formats to NHL.com official names
2. Converts player IDs from different systems to NHL.com player IDs
3. Handles edge cases (nicknames, alternate spellings, name changes)
4. Provides API/library interface for integration with other tools

## Technology Stack

### Language & Runtime
- **Python 3.x** (recommended: 3.9+)

### Expected Dependencies (based on .gitignore)
The project is configured to support multiple Python package managers:
- **pip** - Traditional Python package manager
- **poetry** - Modern dependency management (recommended for new Python projects)
- **pdm** - Modern Python package manager
- **pipenv** - Alternative package manager
- **UV** - Ultra-fast Python package manager

### Development Tools
- **pytest** - Testing framework
- **coverage** - Code coverage reporting
- **mypy** - Static type checking
- **pytype** - Alternative type checker
- **ruff** - Fast Python linter and formatter
- **pre-commit** - Git hooks for code quality

## Directory Structure

```
NHL_PLAYER_NORMILIZER_APP/
├── .git/                 # Git repository
├── .gitignore           # Python-specific gitignore
├── LICENSE              # Apache 2.0 License
├── README.md            # Project description
├── CLAUDE.md            # This file - AI assistant guide
│
# Expected future structure:
├── src/                 # Source code
│   └── nhl_normalizer/  # Main package
│       ├── __init__.py
│       ├── normalizer.py
│       ├── api/         # API clients (NHL.com, etc.)
│       ├── models/      # Data models
│       └── utils/       # Utility functions
├── tests/               # Test files
│   ├── __init__.py
│   └── test_*.py
├── docs/                # Documentation
├── data/                # Data files (mappings, caches)
├── scripts/             # Utility scripts
├── pyproject.toml       # Project configuration (Poetry/PDM)
├── requirements.txt     # Pip dependencies
└── setup.py            # Package setup
```

## Development Workflow

### Initial Setup

When setting up the project for the first time:

1. **Create virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install dependencies** (once created):
   ```bash
   pip install -r requirements.txt
   # OR
   poetry install
   ```

3. **Install development dependencies**:
   ```bash
   pip install -r requirements-dev.txt
   # OR
   poetry install --with dev
   ```

### Code Quality Standards

When writing code for this project:

1. **Type Hints**: Use Python type hints for all functions
   ```python
   def normalize_player_name(name: str) -> str:
       pass
   ```

2. **Docstrings**: Use Google or NumPy style docstrings
   ```python
   def normalize_player_id(player_id: str, source: str) -> str:
       """Convert player ID from source system to NHL.com ID.

       Args:
           player_id: The player ID to normalize
           source: The source system (e.g., 'espn', 'yahoo')

       Returns:
           NHL.com player ID

       Raises:
           ValueError: If player_id or source is invalid
       """
   ```

3. **Code Style**: Follow PEP 8 and use ruff for linting
   ```bash
   ruff check .
   ruff format .
   ```

4. **Testing**: Write tests for all new functionality
   ```bash
   pytest tests/
   pytest --cov=src tests/  # With coverage
   ```

5. **Type Checking**: Run mypy before committing
   ```bash
   mypy src/
   ```

### Git Workflow

1. **Branch Naming**:
   - Feature branches: `feature/description`
   - Bug fixes: `fix/description`
   - Claude AI branches: `claude/claude-md-*` (auto-generated)

2. **Commit Messages**:
   - Use conventional commits format
   - Examples:
     - `feat: add player name normalization`
     - `fix: handle accented characters in names`
     - `docs: update API documentation`
     - `test: add tests for ID conversion`

3. **Before Committing**:
   - Run tests: `pytest`
   - Run linter: `ruff check .`
   - Run type checker: `mypy src/`
   - Format code: `ruff format .`

## Key Conventions

### Naming Conventions

1. **Variables/Functions**: `snake_case`
   ```python
   player_name = "Connor McDavid"
   def get_nhl_id(name: str) -> str:
   ```

2. **Classes**: `PascalCase`
   ```python
   class PlayerNormalizer:
   class NHLAPIClient:
   ```

3. **Constants**: `UPPER_SNAKE_CASE`
   ```python
   NHL_API_BASE_URL = "https://api.nhl.com/api/v1"
   MAX_RETRY_ATTEMPTS = 3
   ```

4. **Private members**: Prefix with underscore
   ```python
   def _internal_helper():
   self._cache = {}
   ```

### File Organization

1. **One class per file** (for major classes)
2. **Related utilities** can share a file
3. **Test files** mirror source structure: `src/module.py` → `tests/test_module.py`

### Error Handling

1. Use specific exceptions
2. Always provide context in error messages
3. Document exceptions in docstrings

```python
class PlayerNotFoundError(Exception):
    """Raised when player cannot be found in NHL database."""
    pass

def find_player(name: str) -> dict:
    """Find player by name.

    Raises:
        PlayerNotFoundError: If player is not found
        ValueError: If name is invalid
    """
    if not name:
        raise ValueError("Player name cannot be empty")
    # ...
    if player is None:
        raise PlayerNotFoundError(f"Player '{name}' not found")
```

### API Design Principles

When building the normalization API:

1. **Idempotency**: Same input always produces same output
2. **Caching**: Cache NHL.com lookups to minimize API calls
3. **Fuzzy Matching**: Support approximate name matching
4. **Batch Operations**: Support normalizing multiple players at once
5. **Error Recovery**: Gracefully handle API failures

Example API:
```python
normalizer = PlayerNormalizer()

# Single player
nhl_id = normalizer.normalize_id("12345", source="espn")
nhl_name = normalizer.normalize_name("Connor McDavid")

# Batch operation
players = [
    {"name": "McDavid, Connor", "id": "12345", "source": "espn"},
    {"name": "Matthews, Auston", "id": "67890", "source": "yahoo"}
]
normalized = normalizer.normalize_batch(players)
```

## Data Sources

### NHL.com API
- Base URL: `https://api.nhl.com/api/v1`
- Key endpoints:
  - Players: `/players/{id}`
  - Search: TBD (research needed)
  - Rosters: `/teams/{id}/roster`

### Expected Data Mappings

Create mapping files for:
1. **Name variations**: `data/name_mappings.json`
   - Common misspellings
   - Nickname → Official name
   - Name changes (e.g., Evander Kane)

2. **ID mappings**: `data/id_mappings/{source}.json`
   - ESPN ID → NHL ID
   - Yahoo ID → NHL ID
   - Other sources as needed

## Testing Strategy

### Test Categories

1. **Unit Tests**: Test individual functions
   ```python
   def test_normalize_simple_name():
       assert normalize_name("Connor McDavid") == "Connor McDavid"

   def test_normalize_name_with_comma():
       assert normalize_name("McDavid, Connor") == "Connor McDavid"
   ```

2. **Integration Tests**: Test API interactions
   ```python
   def test_fetch_player_from_nhl_api():
       # Test actual API call (maybe mock in CI)
   ```

3. **Edge Cases**: Test problematic scenarios
   ```python
   def test_normalize_accented_characters():
       assert normalize_name("Tomáš Tatar") == "Tomas Tatar"

   def test_normalize_name_with_suffix():
       assert normalize_name("Patrick Kane Jr.") == "Patrick Kane"
   ```

### Test Coverage Goals
- Minimum: 80% coverage
- Target: 90%+ coverage
- Critical paths: 100% coverage

## AI Assistant Guidelines

### When Adding Features

1. **Research first**: Check if NHL.com API has what you need
2. **Create tests first**: Write failing tests, then implement
3. **Update docs**: Keep README and docstrings current
4. **Consider edge cases**: Names are tricky (Unicode, suffixes, nicknames)
5. **Cache wisely**: NHL data doesn't change often, cache aggressively

### When Fixing Bugs

1. **Reproduce**: Create a test that demonstrates the bug
2. **Fix**: Implement the fix
3. **Verify**: Ensure test passes
4. **Check regression**: Run full test suite

### When Refactoring

1. **Tests first**: Ensure good test coverage before refactoring
2. **Small steps**: Make incremental changes
3. **Run tests frequently**: After each change
4. **Keep commits focused**: One logical change per commit

### Code Review Checklist

Before marking work complete:
- [ ] All tests pass (`pytest`)
- [ ] No linting errors (`ruff check .`)
- [ ] Code is formatted (`ruff format .`)
- [ ] Type checking passes (`mypy src/`)
- [ ] Documentation is updated
- [ ] CHANGELOG is updated (if applicable)
- [ ] No sensitive data in commits
- [ ] Git commit messages are clear

## Common Pitfalls

1. **Name Normalization Challenges**:
   - Accented characters (é, ä, ö, etc.)
   - Suffixes (Jr., Sr., III)
   - Hyphenated names
   - Name changes (marriages, legal changes)
   - Nicknames vs official names

2. **ID Mapping Issues**:
   - IDs may not exist in all systems
   - New players may not have mappings yet
   - Retired players may have different IDs

3. **API Considerations**:
   - Rate limiting from NHL.com
   - API changes/deprecations
   - Network failures and timeouts

## Resources

### NHL API Documentation
- NHL API: https://gitlab.com/dword4/nhlapi (unofficial documentation)
- NHL Stats API: Research official documentation

### Python Resources
- PEP 8 Style Guide: https://pep8.org/
- Type Hints: https://docs.python.org/3/library/typing.html
- pytest Documentation: https://docs.pytest.org/

### Hockey Data Resources
- NHL.com: https://www.nhl.com/
- CapFriendly: https://www.capfriendly.com/
- Hockey Reference: https://www.hockey-reference.com/

## Future Enhancements

Consider implementing:
1. **CLI tool**: `nhl-normalize --name "Connor McDavid"`
2. **REST API**: Flask/FastAPI service
3. **Database backend**: PostgreSQL for caching
4. **Web scraping**: For sources without APIs
5. **Machine learning**: For fuzzy name matching
6. **Multiple sports**: Expand to other leagues (NBA, NFL, etc.)

## Questions or Issues?

When you (AI assistant) encounter:
- **Ambiguity**: Ask the user for clarification
- **Missing dependencies**: Check if package manager files exist
- **API issues**: Document the problem and suggest alternatives
- **Test failures**: Investigate root cause, don't just skip tests

## Last Updated

2025-11-18 - Initial creation (repository setup phase)

---

*This document should be updated as the project evolves. AI assistants should keep this file current with major architectural changes, new conventions, or updated workflows.*
