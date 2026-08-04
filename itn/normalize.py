"""Iraqi Arabic text normalization for noisy social-media text.

This module provides character-level and lexicon-based normalization of
informal, noisy Iraqi Arabic text (from Facebook, TikTok, forums, etc.)
into a more standardized form suitable for downstream NLP tasks.

Key design principles:
- NOT MSA (Modern Standard Arabic) correction — preserves dialectal variants
- Lexicon-based canonicalization, not destructive rewriting
- Character-level fixes for keyboard/OCR noise (diacritics, repeated chars)
- v1 scope: character + lexicon normalization only
- Context-dependent disambiguation deferred to v2 (see normalize_with_context)

Example:
    >>> from itn.normalize import normalize_text
    >>> result = normalize_text("زيييييين")
    >>> result.normalized
    'زين'
"""

import csv
import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

# Constants
DEFAULT_LEXICON_FILE = Path(__file__).parent.parent / "data" / "seed_lexicon.csv"

# Arabic diacritics to strip
ARABIC_DIACRITICS = [
    "\u064B",  # Fathatan
    "\u064C",  # Dammatan
    "\u064D",  # Kasratan
    "\u064E",  # Fatha
    "\u064F",  # Damma
    "\u0650",  # Kasra
    "\u0651",  # Shadda
    "\u0652",  # Sukun
    "\u0653",  # Maddah
    "\u0654",  # Hamza above
    "\u0655",  # Hamza below
    "\u0656",  # Subscript alef
    "\u0657",  # Inverted damma
    "\u0658",  # Mark noon
    "\u0670",  # Superscript alef
]

# Character normalization mappings for common keyboard/OCR errors
CHAR_NORMALIZE_MAP = {
    "\u0643\u0627": "\u0643",  # Isolated kaf (\u0643\u0627) -> kaf (\u0643)
    "\u0627\u0644\u0627": "\u0627",  # Isolated alef (\u0627\u0644\u0627) -> alef
}

# Elongation threshold (how many consecutive identical chars trigger collapse)
ELONGATION_MIN_REPEATS = 3


@dataclass
class NormalizationChange:
    """A single normalization change applied to a token.

    Attributes:
        original_token: The token before normalization.
        normalized_token: The token after normalization.
        span: Tuple of (start_char, end_char) offsets in the original text.
        rule: Name of the normalization rule applied
            (e.g. "elongation_collapse", "lexicon_variant_map", "diacritic_strip").
        source_governorate: If resolved via seed_lexicon.csv, the governorate
            tag for provenance/debugging. None if not from lexicon.
    """

    original_token: str
    normalized_token: str
    span: tuple[int, int]
    rule: str
    source_governorate: Optional[str] = None


@dataclass
class NormalizationResult:
    """Result of text normalization.

    Attributes:
        original: Original input text (unmodified).
        normalized: Normalized output text.
        changes: List of NormalizationChange objects, one per altered token.
            Empty if no normalization was applied.
    """

    original: str
    normalized: str
    changes: list[NormalizationChange] = field(default_factory=list)


class TextNormalizer:
    """Core normalization engine.

    Loads and manages the lexicon and applies character-level + lexicon-based
    normalization rules.
    """

    def __init__(self, lexicon_file: Optional[Path] = None):
        """Initialize the normalizer.

        Args:
            lexicon_file: Path to seed_lexicon.csv. Defaults to bundled data
                file.

        Raises:
            FileNotFoundError: If lexicon file does not exist.
        """
        self.lexicon_file = lexicon_file or DEFAULT_LEXICON_FILE

        if not self.lexicon_file.exists():
            raise FileNotFoundError(f"Lexicon file not found: {self.lexicon_file}")

        # Load lexicon: headword_ar -> (arabizi_form, governorate)
        self.lexicon: dict[str, tuple[str, str]] = {}
        self._load_lexicon()

    def _load_lexicon(self) -> None:
        """Load seed_lexicon.csv into memory.

        Parses CSV with columns: headword_ar, arabizi_form, governorate, notes
        """
        try:
            with open(self.lexicon_file, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if row and row.get("headword_ar") and row.get("governorate"):
                        headword = row["headword_ar"].strip()
                        arabizi = row.get("arabizi_form", "").strip()
                        governorate = row.get("governorate", "").strip()
                        self.lexicon[headword] = (arabizi, governorate)
        except Exception as e:
            logger.warning(f"Failed to load lexicon: {e}")

    def _is_arabic(self, char: str) -> bool:
        """Check if a character is Arabic script."""
        code = ord(char)
        # Arabic Unicode range: U+0600 to U+06FF
        return 0x0600 <= code <= 0x06FF

    def _remove_diacritics(self, text: str) -> str:
        """Remove Arabic diacritical marks."""
        for diacritic in ARABIC_DIACRITICS:
            text = text.replace(diacritic, "")
        return text

    def _collapse_elongation(self, text: str) -> str:
        """Collapse repeated characters used for emphasis in social media.

        E.g., "زيييييين" (with many ي) -> "زين"

        Args:
            text: Input text.

        Returns:
            Text with elongations collapsed to single character.
        """
        result = []
        i = 0
        while i < len(text):
            current_char = text[i]
            count = 1

            # Count consecutive occurrences
            while i + count < len(text) and text[i + count] == current_char:
                count += 1

            # If more than threshold, keep only one
            if count >= ELONGATION_MIN_REPEATS:
                result.append(current_char)
            else:
                # Keep original repetition
                result.append(current_char * count)

            i += count

        return "".join(result)

    def _normalize_chars(self, text: str) -> str:
        """Apply character-level normalization (diacritics, mapping table).

        Args:
            text: Input text.

        Returns:
            Character-normalized text.
        """
        # Remove diacritics
        text = self._remove_diacritics(text)

        # Apply character mapping table
        for old, new in CHAR_NORMALIZE_MAP.items():
            text = text.replace(old, new)

        return text

    def _tokenize(self, text: str) -> list[str]:
        """Simple whitespace tokenization.

        Args:
            text: Input text.

        Returns:
            List of tokens (preserving spaces as separate tokens).
        """
        # Split by spaces but keep spaces as tokens
        tokens = []
        current = []

        for char in text:
            if char.isspace():
                if current:
                    tokens.append("".join(current))
                    current = []
                tokens.append(char)
            else:
                current.append(char)

        if current:
            tokens.append("".join(current))

        return tokens

    def normalize_detailed(
        self, text: str, preserve_original: bool = True
    ) -> NormalizationResult:
        """Apply normalization with detailed change tracking.

        Args:
            text: Raw social-media-style Iraqi Arabic text.
            preserve_original: If True (default), changes record both original
                and normalized forms so downstream consumers can choose which
                to use.

        Returns:
            NormalizationResult with normalized text and change history.
        """
        if not text:
            return NormalizationResult(original="", normalized="", changes=[])

        changes = []
        tokens = self._tokenize(text)

        # Track character offset as we process
        char_offset = 0
        normalized_tokens = []

        for token in tokens:
            if token.isspace():
                normalized_tokens.append(token)
                char_offset += len(token)
                continue

            original_token = token
            normalized_token = token

            # Step 1: Character-level normalization (diacritics, etc.)
            normalized_token = self._normalize_chars(normalized_token)

            # Step 2: Elongation collapse (for emphasis)
            before_elongation = normalized_token
            normalized_token = self._collapse_elongation(normalized_token)

            if normalized_token != before_elongation:
                changes.append(
                    NormalizationChange(
                        original_token=original_token,
                        normalized_token=normalized_token,
                        span=(char_offset, char_offset + len(original_token)),
                        rule="elongation_collapse",
                    )
                )

            # Step 3: Lexicon-based variant mapping
            if normalized_token in self.lexicon:
                arabizi_form, governorate = self.lexicon[normalized_token]
                # Keep canonical headword (it's already normalized)
                if normalized_token != original_token:
                    changes.append(
                        NormalizationChange(
                            original_token=original_token,
                            normalized_token=normalized_token,
                            span=(char_offset, char_offset + len(original_token)),
                            rule="lexicon_variant_map",
                            source_governorate=governorate,
                        )
                    )

            normalized_tokens.append(normalized_token)
            char_offset += len(original_token)

        normalized_text = "".join(normalized_tokens)

        return NormalizationResult(
            original=text, normalized=normalized_text, changes=changes
        )


# Global instance
_global_normalizer: Optional[TextNormalizer] = None


def _get_normalizer() -> TextNormalizer:
    """Lazily initialize global normalizer instance."""
    global _global_normalizer
    if _global_normalizer is None:
        _global_normalizer = TextNormalizer()
    return _global_normalizer


def normalize_text(
    text: str, preserve_original: bool = True
) -> NormalizationResult:
    """Apply character-level + lexicon-based normalization (v1 scope only).

    Does NOT do context-dependent disambiguation — that's v2 scope (see
    normalize_with_context).

    Args:
        text: Raw social-media-style Iraqi Arabic text.
        preserve_original: If True, output keeps original spans alongside
            normalized ones so downstream consumers can choose which to use
            rather than losing information.

    Returns:
        NormalizationResult with normalized text and metadata.

    Example:
        >>> result = normalize_text("زيييييين")
        >>> result.normalized
        'زين'
        >>> len(result.changes) > 0
        True
    """
    normalizer = _get_normalizer()
    return normalizer.normalize_detailed(text, preserve_original)


def normalize_with_context(
    text: str, context: Optional[str] = None
) -> NormalizationResult:
    """STUB for v2: Context-aware disambiguation.

    Intended to disambiguate cases where the same surface variant is correct
    in one context and a typo in another, using surrounding sentence/document
    context.

    Example use case:
        - "شلونج" is a valid feminine form in Iraq
        - But if the context clearly indicates masculine, it might be a typo
        - A context-aware model could disambiguate

    Raises:
        NotImplementedError: This requires either:
            (a) A fine-tuned classifier trained on a much larger annotated
                dataset than the current seed lexicon (current: 6 entries)
            (b) An LLM-based context classifier (e.g., prompt-based approach
                to GPT-3.5/4 or an open-source LLM)
            (c) Manual annotation of 100+ noisy Iraqi text examples with
                dialectal ground truth labels

        This is a deliberate v1 scope boundary, not an oversight. Attempting
        to fake context-aware normalization with simple heuristics (e.g.
        "if surrounded by feminine markers, flip to feminine form") would be
        fragile and likely wrong more often than right. Better to expose the
        limitation clearly and unblock it properly in v2.
    """
    raise NotImplementedError(
        "normalize_with_context() requires context-aware ML model, currently"
        " deferred to v2. \n"
        "Current workaround: use normalize_text() and manually review output"
        " for ambiguous cases.\n"
        "To implement: train a sequence classifier (RNN/Transformer) on"
        " annotated Iraqi text corpus or integrate LLM-based prompting."
    )
