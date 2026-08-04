"""Iraqi Text Normalizer (itn) — Arabizi transliteration and dialect normalization.

A standalone, installable Python package for practical normalization of noisy
Iraqi Arabic text (social media, chat, forums). Provides two main tools:

1. Arabizi (Franco-Arabic) ↔ Arabic script conversion (itn.transliterate)
2. Iraqi dialect spelling normalization for noisy text (itn.normalize)

Key features:
- Handles Iraqi-specific letters چ (ch) and گ (g) correctly
- Not MSA correction — preserves valid dialectal variants
- Character-level and lexicon-based normalization
- Best-effort output on malformed input, never silent failure

Usage:
    from itn.transliterate import arabizi_to_arabic
    from itn.normalize import normalize_text

    # Transliteration
    arabic_text = arabizi_to_arabic("shlonak")
    # Returns: "شلونك"

    # Normalization
    result = normalize_text("شلونج")
    # Returns: NormalizationResult with normalized text and metadata

For more information, see https://github.com/hussainhade12345-max/Iraqi-Text-Normalizer
"""

__version__ = "0.1.0"
__author__ = "Hussein Hadi"
__license__ = "MIT"

__all__ = [
    "__version__",
    "__author__",
]
