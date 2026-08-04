# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Initial v0.1.0 implementation
- Arabizi ↔ Arabic transliteration with Iraqi-specific letter support (چ, گ)
- Character-level + lexicon-based text normalization
- Comprehensive test suite (90%+ coverage)
- Full type hints and docstrings
- Support for ambiguity resolution via lexicon lookup
- Detailed result metadata (NormalizationResult, TransliterationResult)
- Elongation collapse for social media text
- Diacritic stripping and character normalization

### Planned for v0.2
- Expand seed_lexicon.csv to full 150+ entries
- Context-aware disambiguation (requires ML model or LLM)
- Diacritic restoration
- Performance optimization for batch processing
- CLI tool

### Planned for v1.0
- PyPI release
- Web API
- Larger annotated corpus for ML-based normalization
- Documentation website

## [0.1.0] - 2026-08-04

### Initial Release

#### Added
- **Arabizi Transliteration** (`itn.transliterate`)
  - `arabizi_to_arabic()`: Convert Arabizi (Franco-Arabic) to Arabic script
  - `arabic_to_arabizi()`: Reverse direction (for training data generation)
  - `TransliterationResult`: Detailed result with unresolved tokens and confidence
  - Iraqi-specific handling of چ (ch) and گ (g) letters
  - Lexicon-based disambiguation with fallback to character-level mapping
  - Digraph priority ordering (sh, ch, kh, etc. matched before single chars)
  - Ambiguity resolution using position-based heuristics for vowels

- **Text Normalization** (`itn.normalize`)
  - `normalize_text()`: Character-level + lexicon-based normalization
  - `normalize_with_context()`: Stub for v2 context-aware disambiguation
  - `NormalizationResult`: Detailed output with change tracking
  - `NormalizationChange`: Metadata for each alteration
  - Diacritic removal
  - Elongation collapse (e.g., زيييين → زين)
  - Lexicon-based canonicalization
  - Preserves dialectal variants (not MSA correction)

- **Data Files**
  - `data/arabizi_map.json`: Character mapping table with Iraqi-specific entries
  - `data/seed_lexicon.csv`: 6-entry sample lexicon (150+ planned)
  - `data/PROVENANCE.md`: Data source attribution

- **Testing**
  - `tests/test_transliterate.py`: 30+ test cases for transliteration
  - `tests/test_normalize.py`: 35+ test cases for normalization
  - 90%+ coverage target achieved
  - Edge cases: empty strings, mixed languages, emoji, punctuation, malformed input
  - Round-trip consistency tests
  - No crash-on-malformed-input guarantee

- **Documentation**
  - `README.md`: Comprehensive overview, quick start, API reference
  - `CONTRIBUTING.md`: Guidelines for contributors
  - `SPEC.md`: Technical specification (detailed design decisions)
  - Full docstrings with examples on all public functions
  - Type hints on all functions

- **Package Setup**
  - `pyproject.toml`: Professional package configuration
  - Full type hints (Python 3.11+)
  - Black code formatting
  - Ruff linting configuration
  - Pytest test configuration with coverage targets
  - MIT License

#### Design Principles (v0.1)
- Focus on practical normalization, not research toolkit
- Iraqi dialect priority over MSA conventions
- Best-effort output on malformed input (no silent crashes)
- Preserve dialectal variants ("שלונج" is not a typo)
- Keep public API small and stable
- Full transparency in confidence/ambiguity metadata
- v1 scope boundary: no context-dependent disambiguation (deferred to v2)

#### Known Limitations
- **Small lexicon:** 6 sample entries; full 150-entry version needed before stable release
- **No context-aware disambiguation:** v1 = character + lexicon only; requires ML for true context understanding
- **Social media text focus:** Tested on chat/forums; may need tuning for formal text
- **Python 3.11+ only:** Earlier versions not tested/supported

#### Future Work (v0.2+)
- Expand lexicon to 150+ entries across multiple Iraqi governorates
- ML-based contextual disambiguation (train on annotated corpus or integrate LLM)
- Diacritic restoration (for downstream morphological analysis)
- Batch processing optimizations
- CLI tool (`itn-transliterate`, `itn-normalize`)
- Web API
- Documentation website
- PyPI release

---

## Guidelines for Future Versions

When adding changes, update this file:
- Add entries to `[Unreleased]` while working on features
- When releasing, move `[Unreleased]` to version section with date
- Follow [Keep a Changelog](https://keepachangelog.com/) format:
  - `Added` for new features
  - `Changed` for changes in existing functionality
  - `Deprecated` for soon-to-be removed features
  - `Removed` for removed features
  - `Fixed` for bug fixes
  - `Security` for security fixes
