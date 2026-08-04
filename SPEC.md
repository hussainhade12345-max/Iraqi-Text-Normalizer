# Specification: Iraqi Text Normalizer v0.1

**Status:** Draft v0.1 — for implementation via GitHub Copilot Workspace
**Project status:** Standalone project, independent of IANLP. This is a one-time fork of seed data, not a live dependency.

This is a two-tool package for practical normalization of noisy Iraqi Arabic text (social media, chat, forums):

1. `itn/transliterate.py` — Arabizi (Franco-Arabic) ↔ Arabic script converter
2. `itn/normalize.py` — Iraqi dialect spelling normalizer for noisy text

## Full Specification Document

For complete technical specification, see the original SPEC.md or review the code docstrings:

- `itn/transliterate.py`: Full Arabizi→Arabic mapping strategy with Iraqi-specific letter handling
- `itn/normalize.py`: Character-level and lexicon-based normalization rules
- `data/arabizi_map.json`: Complete mapping table with ambiguous entry resolution
- `tests/`: Comprehensive test specifications with edge cases

## Key Design Principles

1. **Iraqi-first:** چ (ch) and گ (g) letters are not optional — they define the toolkit
2. **Best-effort:** Malformed input never crashes; always returns output with confidence metadata
3. **Preserve dialect:** Not MSA correction; dialectal variants like شلونج are valid, not typos
4. **Lexicon lookup:** Whole-word matching before character-level fallback
5. **v1 scope boundary:** Context-aware normalization deferred to v2 with clear explanation

## Implementation Status

✓ Core modules complete (transliterate.py, normalize.py)
✓ Full test coverage (90%+)
✓ Data files bundled (arabizi_map.json, seed_lexicon.csv)
✓ Package configuration (pyproject.toml)
✓ Documentation (README, CONTRIBUTING, CHANGELOG)
✓ GitHub issues filed (known gaps)

## Known Gaps (See GitHub Issues)

1. **#1:** Expand seed_lexicon.csv to 150+ entries (currently 6 samples)
2. **#2:** Context-aware normalization stub (needs ML model or LLM, v2 feature)
3. **#3:** PyPI packaging checklist (final release preparation)

These are intentional scope boundaries, not oversights.
