# Contributing to Iraqi Text Normalizer

Thank you for your interest in contributing! This document provides guidelines for reporting issues, suggesting features, and submitting pull requests.

## Code of Conduct

Be respectful, inclusive, and constructive. We're building a tool for a community — treat it that way.

## Getting Started

### Prerequisites

- Python 3.11+
- Git
- pip

### Local Development Setup

1. Fork the repository on GitHub
2. Clone your fork:
   ```bash
   git clone https://github.com/YOUR_USERNAME/Iraqi-Text-Normalizer.git
   cd Iraqi-Text-Normalizer
   ```

3. Create a virtual environment:
   ```bash
   python3.11 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

4. Install in development mode with all dependencies:
   ```bash
   pip install -e ".[dev]"
   ```

5. Verify installation:
   ```bash
   pytest tests/ -v
   black --check itn tests
   ruff check itn tests
   ```

## Reporting Bugs

Before reporting, check if a similar issue already exists.

### To Report a Bug

1. Go to [GitHub Issues](https://github.com/hussainhade12345-max/Iraqi-Text-Normalizer/issues)
2. Click **New Issue**
3. Choose **Bug Report** template
4. Include:
   - **Description:** What went wrong?
   - **Steps to reproduce:** Minimal code example
   - **Expected behavior:** What should have happened
   - **Actual behavior:** What actually happened
   - **Environment:** Python version, OS, etc.
   - **Error output:** Full traceback if applicable

### Example Bug Report

```
Title: arabizi_to_arabic drops non-ASCII punctuation

Description:
When transliterating text with non-ASCII punctuation, the output loses punctuation.

Code:
>>> arabizi_to_arabic("shlonak؟")  # Arabic question mark
'شلونك'  # Question mark is missing

Expected: 'شلونك؟'
Actual: 'شلونك'

Environment: Python 3.11, Ubuntu 22.04
```

## Suggesting Features

Good feature suggestions are:
- **Clear:** Easy to understand what you want
- **Focused:** Single feature per issue
- **Motivated:** Why is this useful?
- **Scoped:** How would it fit the project?

### To Suggest a Feature

1. Go to [GitHub Issues](https://github.com/hussainhade12345-max/Iraqi-Text-Normalizer/issues)
2. Click **New Issue**
3. Choose **Feature Request** template
4. Include:
   - **Title:** Concise description
   - **Motivation:** Why is this needed?
   - **Proposed solution:** How should it work?
   - **Example:** Code showing desired usage
   - **Alternatives:** Other approaches considered

### Example Feature Request

```
Title: Add support for dialect-specific normalization profiles

Motivation:
Users working with specific Iraqi governorates (Baghdad, Basra, etc.) need
normalization that respects regional pronunciation variants.

Proposed solution:
```python
result = normalize_text(
    "گال شنو",
    dialect_profile="basra"  # Different rules per region
)
```

Example: In Basra, گ is preferred; in Baghdad, ق is canonical. A profile
would choose the appropriate variant.

Alternatives:
- User-provided mapping table (more flexible, harder to use)
- Language model (overkill for v1)
```

## Submitting Pull Requests

### Before You Start

1. Check if an issue exists for your change. If not, create one first.
2. Assign yourself (if you have permission) or comment "I'll work on this"
3. Create a new branch: `git checkout -b feature/my-feature`

### Code Standards

All code must:

**Python Version & Type Hints**
- Python 3.11+
- Full type hints on all public functions
- Example:
  ```python
  def arabizi_to_arabic(text: str, use_lexicon: bool = True) -> str:
      """Convert Arabizi to Arabic.
      
      Args:
          text: Input Arabizi text
          use_lexicon: Use lexicon lookup
      
      Returns:
          Arabic script output
      """
  ```

**Formatting**
- Code formatted with `black`
- Imports sorted and formatted per `isort` rules (enforced by ruff)
- Max line length: 100 characters

**Linting**
- Pass `ruff check itn tests` without warnings
- Use `ruff --fix` to auto-fix common issues

**Docstrings**
- Google-style docstrings for all public functions and classes
- Include examples for main API functions
- Document exceptions raised
- Example:
  ```python
  def normalize_text(text: str) -> NormalizationResult:
      """Normalize Iraqi Arabic text.
      
      Args:
          text: Raw social-media text
      
      Returns:
          NormalizationResult with normalized text and metadata
      
      Raises:
          FileNotFoundError: If lexicon data file is missing
      
      Example:
          >>> result = normalize_text("زيييين")
          >>> result.normalized
          'زين'
      """
  ```

**Avoid**
- Global mutable state
- Magic numbers (use named constants)
- print() statements (use logging)
- Hardcoded file paths (use Path from pathlib)

### Testing

**All new code must have tests.** Target:
- 90%+ coverage overall
- 100% coverage for public APIs

**Test structure:**
```python
class TestFeatureName:
    """Test description."""
    
    def test_normal_case(self):
        """Test typical usage."""
        result = my_function("input")
        assert result == "expected"
    
    def test_edge_case(self):
        """Test boundary conditions."""
        result = my_function("")
        assert result is not None
    
    def test_error_case(self):
        """Test error handling."""
        with pytest.raises(ValueError):
            my_function(None)
```

**Run tests before submitting:**
```bash
pytest tests/ -v --cov=itn --cov-report=term-report
```

### Commit Messages

Follow [Conventional Commits](https://www.conventionalcommits.org/):

```
type(scope): description

Optional body for context or rationale.
```

**Types:**
- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation update
- `test:` Test addition/modification
- `refactor:` Code refactoring (no behavior change)
- `perf:` Performance improvement
- `chore:` Maintenance (deps, config, etc.)

**Examples:**
```
feat(transliterate): add ambiguity confidence scoring
fix(normalize): prevent diacritic-removal crash on null bytes
docs(readme): clarify that شلونج is not a typo
test(normalize): add elongation edge cases
```

### Submitting Your PR

1. Push to your fork:
   ```bash
   git push origin feature/my-feature
   ```

2. Open a Pull Request on GitHub
   - Link the related issue: "Closes #123"
   - Describe what changed and why
   - Mention any breaking changes

3. PR Template (auto-filled):
   ```markdown
   ## Closes
   Closes #123
   
   ## Changes
   - Added feature X
   - Fixed bug Y
   
   ## Testing
   - [ ] Tests added/updated
   - [ ] All tests pass
   - [ ] Code formatted (black)
   - [ ] Linting passes (ruff)
   ```

4. Respond to review comments (be patient, maintainers are volunteers)

## Adding Lexicon Entries

The lexicon is critical for accuracy. To add entries:

1. **Edit `data/seed_lexicon.csv`**
   - Format: `headword_ar,arabizi_form,governorate,notes`
   - Example:
     ```
     شنو,shnoo,عام,"what?" — very common
     ```

2. **Include context:**
   - Provide at least 3 example sentences using the word
   - Note the governorate/region
   - Mention any spelling variants

3. **Test:**
   ```python
   from itn.transliterate import arabizi_to_arabic
   assert arabizi_to_arabic("shnoo") == "شنو"
   ```

4. **Submit as PR** with "lexicon: add X entries" in commit message

## Reporting Security Issues

**Do not** open a public issue for security vulnerabilities. Instead, email hussain.hade12345@gmail.com with:
- Description of the vulnerability
- Steps to reproduce
- Impact assessment

We'll address it privately before public disclosure.

## Development Workflow Summary

```bash
# 1. Create branch
git checkout -b feature/descriptive-name

# 2. Make changes, write tests
vim itn/module.py
vim tests/test_module.py

# 3. Format and lint
black itn tests
ruff check --fix itn tests

# 4. Run tests
pytest tests/ -v --cov=itn

# 5. Commit
git add -A
git commit -m "feat(module): clear description"

# 6. Push and PR
git push origin feature/descriptive-name
# Open PR on GitHub
```

## Questions?

- Ask in [GitHub Discussions](https://github.com/hussainhade12345-max/Iraqi-Text-Normalizer/discussions)
- Check [SPEC.md](SPEC.md) for technical details
- Review existing code in `itn/` for patterns

## Thank You!

Contributions of all sizes are welcome. Whether it's code, documentation, bug reports, or ideas — you're helping build a better tool for Iraqi Arabic NLP.
