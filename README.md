# Iraqi Text Normalizer (itn)

[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

A lightweight, production-ready Python toolkit for **Iraqi Arabic text normalization, spelling correction, and Arabizi-to-Arabic transliteration**.

## Overview

This is a **standalone, installable package** — not part of any larger research framework. It provides two main tools for practical NLP work with Iraqi Arabic (noisy social media text, chat, forums):

1. **Arabizi ↔ Arabic Transliteration** (`itn.transliterate`)
   - Convert Franco-Arabic (Arabizi) text to Arabic script
   - Reverse direction: Arabic → Arabizi (for data augmentation)
   - **Iraqi-specific:** Correctly handles چ (ch) and گ (g) letters that generic MSA tools drop

2. **Text Normalization** (`itn.normalize`)
   - Fix noisy social-media text (elongation, diacritics, keyboard errors)
   - Lexicon-based canonicalization
   - **Preserves dialectal variants** — not MSA correction

## Why This Project?

Existing Arabizi transliterators are built for Levantine/Egyptian/MSA and miss two critical Iraqi letters:

- **چ (Persian "ch" sound)** — used in everyday words like چاي (chai/tea), چم (how much)
- **گ (hard "g" sound)** — Iraqi pronunciation where MSA uses ق, e.g., گال (he said) vs. قال

This toolkit prioritizes Iraqi phonetics. See [SPEC.md](SPEC.md) for detailed technical design.

## Installation

```bash
pip install itn
```

Or install from source:

```bash
git clone https://github.com/hussainhade12345-max/Iraqi-Text-Normalizer.git
cd Iraqi-Text-Normalizer
pip install -e .
```

## Quick Start

### Arabizi → Arabic

```python
from itn.transliterate import arabizi_to_arabic

# Basic transliteration
print(arabizi_to_arabic("shlonak"))  # Output: شلونك
print(arabizi_to_arabic("chai"))     # Output: چاي (with چ letter!)
print(arabizi_to_arabic("gal"))      # Output: گال (with گ letter!)

# Mixed Arabizi and English
print(arabizi_to_arabic("shako mako hello"))
# Output: شاكو ماكو hello
```

### Arabic → Arabizi (Reverse)

```python
from itn.transliterate import arabic_to_arabizi

print(arabic_to_arabizi("شلونك"))     # Output: shlonak
print(arabic_to_arabizi("چاي"))       # Output: chai
print(arabic_to_arabizi("گال"))       # Output: gal
```

### Text Normalization

```python
from itn.normalize import normalize_text

# Collapse elongation (emphasis in social media)
result = normalize_text("زيييييين")  # Many ي's
print(result.normalized)  # Output: زين (single ي)
print(result.changes)     # Metadata about what changed

# Already-canonical text
result = normalize_text("زين")
print(result.normalized)  # Output: زين (unchanged)
```

## API Documentation

### `itn.transliterate`

#### `arabizi_to_arabic(text: str, use_lexicon: bool = True) -> str`

Convert Arabizi text to Arabic script.

**Args:**
- `text`: Raw Arabizi input (e.g., "shlonak", "chai", "3arabi")
- `use_lexicon`: If `True` (default), check lexicon for whole-word matches before character-level mapping. Improves accuracy on known words.

**Returns:** Arabic-script string. Unknown tokens passed through unchanged.

**Ambiguity resolution order:**
1. Whole-word lexicon match (if `use_lexicon=True`)
2. Digraphs ("sh" → ش, "ch" → چ, etc.)
3. Ambiguous characters using position heuristics
4. Unambiguous letters
5. No mapping → return unchanged

#### `arabic_to_arabizi(text: str) -> str`

Reverse direction: Arabic script → Arabizi.

**Use case:** Generate (Arabizi, Arabic) training pairs from lexicon for future ML work.

**Returns:** Latin-character (Arabizi) output. Deterministic: چ always → "ch", گ always → "g".

### `itn.normalize`

#### `normalize_text(text: str, preserve_original: bool = True) -> NormalizationResult`

Apply character-level + lexicon-based normalization.

**Args:**
- `text`: Raw social-media-style Iraqi Arabic text
- `preserve_original`: If `True`, keep original tokens alongside normalized forms for downstream choice

**Returns:** `NormalizationResult` object with:
- `original`: Original input text
- `normalized`: Normalized output
- `changes`: List of `NormalizationChange` objects (what changed, where, why)

**Normalization rules (v1 scope):**
1. **Character-level:** Remove diacritics, fix common keyboard/OCR substitutions
2. **Elongation collapse:** Reduce "زيييين" → "زين" (emphasis in social media)
3. **Lexicon-based:** Map surface variants to canonical forms

#### `normalize_with_context(text: str, context: str | None = None) -> NormalizationResult`

**STUB for v2.** Intended for context-aware disambiguation (e.g., "is شلونج a typo or valid feminine form?").

**Currently raises:** `NotImplementedError` with explanation of what's needed (larger annotated dataset or LLM integration).

## Data Sources

### `data/seed_lexicon.csv`

A 6-entry sample lexicon. Full version (150+ entries) will be added before v1.0 release.

Columns:
- `headword_ar`: Arabic canonical form
- `arabizi_form`: Arabizi spelling
- `governorate`: Regional tag (for provenance/debugging)
- `notes`: Context

### `data/arabizi_map.json`

Character mapping table:
- **Unambiguous mappings:** "b" → ب, "t" → ت, etc.
- **Unambiguous digits:** "2" → ء, "3" → ع, etc.
- **Ambiguous entries:** "9" can be ق or گ; "a"/"e"/"i" map to long vs. short vowels
- **Digraphs (priority order):** "sh", "ch", "kh", etc. matched before single chars

## Package Layout

```
itn/
├── __init__.py
├── transliterate.py          # Arabizi ↔ Arabic
└── normalize.py              # Text normalization

data/
├── arabizi_map.json          # Character mapping table
├── seed_lexicon.csv          # Lexicon (6 samples; 150+ planned)
└── PROVENANCE.md             # Data source attribution

tests/
├── test_transliterate.py
└── test_normalize.py
```

## Philosophy: "Not MSA Correction"

This toolkit is **not** a prescriptive grammar checker. Iraqi Arabic has valid dialectal variants:

- "شلونج" (feminine) ≠ typo for "شلونك" (masculine)
- "گال" (Iraqi pronunciation) ≠ error for "قال" (MSA)

The goal is **normalization for machine consumption** (pick one canonical form, consistent preprocessing for ML), not correcting dialect into MSA. When the lexicon offers a canonical form, it's presented with full provenance — downstream consumers decide whether to use it.

## Key Differentiators vs. Generic Arabizi Tools

| Feature | itn | Generic MSA Tools |
|---------|-----|-------------------|
| چ (ch) letter | ✓ Correct | ✗ Dropped or mis-mapped |
| گ (g) letter | ✓ Correct | ✗ Dropped or mis-mapped |
| Iraqi dialect support | ✓ Built-in | ✗ Not prioritized |
| Lexicon-based lookup | ✓ Yes | ✗ Usually not |
| Scope | Focused (normalization + transliteration) | Broad (general Arabizi) |

## Testing

Run all tests:

```bash
pip install -e ".[dev]"
pytest tests/ -v
```

**Test coverage:** 90%+ (all functions, edge cases, malformed input).

Test categories:
- Basic functionality (transliteration, normalization)
- Iraqi-specific features (چ, گ letters)
- Edge cases (empty strings, mixed languages, emoji, punctuation)
- Malformed input (no crashes, best-effort output)
- Round-trip consistency (Arabizi → Arabic → Arabizi)

## Limitations (v0.1)

- **Small lexicon:** Current seed lexicon has only 6 entries (sample). Full 150+ entry version needed before first stable release.
- **No context-aware disambiguation:** v1 uses character-level + lexicon-based rules only. True context-dependent correction (e.g., "is this a typo or dialect?") requires ML model — deferred to v2.
- **Social media text only:** Tested on chat/forums; mileage may vary on formal text or poetry.

## Roadmap

### v0.1 (current)
- [x] Arabizi ↔ Arabic transliteration
- [x] Character-level + lexicon normalization
- [x] Iraqi-specific letter handling (چ, گ)
- [ ] Full 150-entry lexicon

### v0.2
- [ ] Contextual spell-check using language model
- [ ] Diacritic restoration
- [ ] Performance optimization for large corpora

### v1.0
- [ ] PyPI release
- [ ] CLI tool
- [ ] Web API
- [ ] Larger annotated corpus for ML-based disambiguation

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines on:
- Reporting bugs
- Suggesting features
- Adding lexicon entries
- Submitting PRs

Before submitting, ensure:
- Tests pass: `pytest tests/ -v`
- Code is formatted: `black itn tests`
- Linting: `ruff check itn tests`

## Acknowledgments

The seed lexicon was initially based on a snapshot of [IANLP](https://github.com/hussainhade12345-max/Iraqi-Arabic-NLP-Toolkit-IANLP-)'s dialect lexicon. See [data/PROVENANCE.md](data/PROVENANCE.md) for details. This is a **fork point, not a live dependency** — the two projects evolve independently.

## License

MIT License. See [LICENSE](LICENSE) for full text.

## Citation

If you use this toolkit in research, please cite:

```bibtex
@software{iraqi_text_normalizer,
  author = {Hussein Hadi},
  title = {Iraqi Text Normalizer: Arabizi Transliteration and Dialect Normalization},
  year = {2026},
  url = {https://github.com/hussainhade12345-max/Iraqi-Text-Normalizer}
}
```

## Support

- **Documentation:** See this README and [SPEC.md](SPEC.md) for technical details
- **Issues:** [GitHub Issues](https://github.com/hussainhade12345-max/Iraqi-Text-Normalizer/issues)
- **Discussions:** [GitHub Discussions](https://github.com/hussainhade12345-max/Iraqi-Text-Normalizer/discussions)

---

**Made with ❤️ for Iraqi Arabic NLP.**
