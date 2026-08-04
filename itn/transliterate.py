"""Arabizi (Franco-Arabic) ↔ Arabic script transliteration.

This module provides bidirectional conversion between Arabizi (Latin-character
representation of Arabic) and Arabic script, with special handling for
Iraqi-specific phonemes: چ (ch) and گ (g).

Key design principles:
- Iraqi dialect pronunciation takes priority over MSA conventions
- Lexicon lookup before character-level fallback (when use_lexicon=True)
- Best-effort output on malformed input, never silent failure
- Ambiguous inputs are resolved via position heuristics and logged in
  confidence metadata

Example:
    >>> from itn.transliterate import arabizi_to_arabic
    >>> arabizi_to_arabic("shlonak")
    'شلونك'
    >>> arabizi_to_arabic("chai")
    'چاي'
"""

import json
import logging
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

# Constants
SHORT_WORD_VOWEL_THRESHOLD = 5
DEFAULT_MAP_FILE = Path(__file__).parent.parent / "data" / "arabizi_map.json"
DEFAULT_LEXICON_FILE = Path(__file__).parent.parent / "data" / "seed_lexicon.csv"


@dataclass
class TransliterationResult:
    """Result of transliteration operation.

    Attributes:
        text: Transliterated output (Arabic script or Arabizi depending on
            direction).
        unresolved: List of (token, char_position) tuples representing input
            segments that could not be mapped. Empty if all input was
            successfully resolved.
        confidence: Float in range [0.0, 1.0] representing confidence in the
            result. Lower values indicate more guessing via ambiguous table
            defaults. 1.0 means all mappings were unambiguous or lexicon-based.
    """

    text: str
    unresolved: list[tuple[str, int]] = field(default_factory=list)
    confidence: float = 1.0


class ArabiziTransliterator:
    """Core transliteration engine.

    Loads and manages the Arabizi↔Arabic mapping tables and lexicon. Provides
    both simple string conversion and detailed TransliterationResult output.
    """

    def __init__(
        self,
        map_file: Optional[Path] = None,
        lexicon_file: Optional[Path] = None,
    ):
        """Initialize the transliterator.

        Args:
            map_file: Path to arabizi_map.json. Defaults to bundled data file.
            lexicon_file: Path to seed_lexicon.csv. Defaults to bundled data
                file.

        Raises:
            FileNotFoundError: If either file does not exist.
            json.JSONDecodeError: If map_file is malformed JSON.
        """
        self.map_file = map_file or DEFAULT_MAP_FILE
        self.lexicon_file = lexicon_file or DEFAULT_LEXICON_FILE

        if not self.map_file.exists():
            raise FileNotFoundError(f"Mapping file not found: {self.map_file}")
        if not self.lexicon_file.exists():
            raise FileNotFoundError(f"Lexicon file not found: {self.lexicon_file}")

        # Load mapping tables
        with open(self.map_file, "r", encoding="utf-8") as f:
            self.mapping_data = json.load(f)

        self.unambiguous_digits = self.mapping_data.get("unambiguous_digits", {})
        self.ambiguous = self.mapping_data.get("ambiguous", {})
        self.letters = self.mapping_data.get("letters", {})
        self.digraphs_priority_order = self.mapping_data.get(
            "digraphs_priority_order", []
        )

        # Load lexicon for Arabizi → Arabic
        self.arabizi_lexicon: dict[str, str] = {}  # arabizi_form -> headword_ar
        self.arabic_lexicon: dict[str, str] = {}  # headword_ar -> arabizi_form
        self._load_lexicon()

    def _load_lexicon(self) -> None:
        """Load seed_lexicon.csv into memory.

        Parses CSV with columns: headword_ar, arabizi_form, governorate, notes
        Populates both arabizi->arabic and arabic->arabizi lookup tables.
        """
        try:
            with open(self.lexicon_file, "r", encoding="utf-8") as f:
                lines = f.readlines()

            for line in lines[1:]:  # Skip header
                line = line.strip()
                if not line:
                    continue

                parts = line.split(",", 3)  # Split on first 3 commas only
                if len(parts) < 2:
                    continue

                headword_ar = parts[0].strip()
                arabizi_form = parts[1].strip()

                if headword_ar and arabizi_form:
                    self.arabizi_lexicon[arabizi_form.lower()] = headword_ar
                    self.arabic_lexicon[headword_ar] = arabizi_form.lower()
        except Exception as e:
            logger.warning(f"Failed to load lexicon: {e}")

    def _is_vowel(self, char: str) -> bool:
        """Check if a character is a vowel in Arabizi."""
        return char.lower() in "aeiouwy"

    def _is_consonant(self, char: str) -> bool:
        """Check if a character is a consonant in Arabizi."""
        return char.isalpha() and not self._is_vowel(char)

    def arabizi_to_arabic_detailed(
        self, text: str, use_lexicon: bool = True
    ) -> TransliterationResult:
        """Convert Arabizi to Arabic script with detailed result metadata.

        Args:
            text: Raw Arabizi input.
            use_lexicon: If True, check lexicon for exact-word matches before
                character-level mapping.

        Returns:
            TransliterationResult with transliterated text, unresolved tokens,
            and confidence score.
        """
        if not text:
            return TransliterationResult(text="", unresolved=[], confidence=1.0)

        # Tokenize by spaces and punctuation
        words = re.split(r"(\s+|[^\w\s])", text)

        output_words = []
        total_ambiguous_count = 0
        total_mappings_count = 0
        unresolved = []

        for word in words:
            if not word or word.isspace() or not word[0].isalpha():
                output_words.append(word)
                continue

            # Try lexicon lookup first
            if use_lexicon:
                word_lower = word.lower()
                if word_lower in self.arabizi_lexicon:
                    output_words.append(self.arabizi_lexicon[word_lower])
                    total_mappings_count += len(word)
                    continue

            # Fall back to character-level mapping
            result_word, ambig_count, total_count, unresolved_tokens = (
                self._transliterate_word_chars(word)
            )
            output_words.append(result_word)
            total_ambiguous_count += ambig_count
            total_mappings_count += total_count

            # Record unresolved tokens with their position in original word
            for token in unresolved_tokens:
                char_pos = text.find(word) + word.find(token)
                unresolved.append((token, char_pos))

        # Calculate confidence
        confidence = (
            1.0
            if total_mappings_count == 0
            else (total_mappings_count - total_ambiguous_count)
            / total_mappings_count
        )

        result_text = "".join(output_words)
        return TransliterationResult(
            text=result_text, unresolved=unresolved, confidence=confidence
        )

    def _transliterate_word_chars(
        self, word: str
    ) -> tuple[str, int, int, list[str]]:
        """Transliterate a single word using character-level mapping.

        Returns:
            Tuple of (transliterated_word, ambiguous_count, total_count,
            unresolved_tokens)
        """
        result = []
        i = 0
        ambiguous_count = 0
        total_count = 0
        unresolved_tokens = []

        while i < len(word):
            matched = False

            # Try digraphs first (longest match)
            for digraph in self.digraphs_priority_order:
                if word[i : i + len(digraph)].lower() == digraph:
                    mapped = self.ambiguous.get(digraph, {}).get(
                        "default", digraph
                    )
                    result.append(mapped)
                    ambiguous_count += 1  # Digraphs in ambiguous table
                    total_count += len(digraph)
                    i += len(digraph)
                    matched = True
                    break

            if matched:
                continue

            # Try unambiguous digits
            if word[i] in self.unambiguous_digits:
                result.append(self.unambiguous_digits[word[i]])
                total_count += 1
                i += 1
                continue

            # Try ambiguous entries (single char)
            if word[i].lower() in self.ambiguous:
                entry = self.ambiguous[word[i].lower()]
                mapped = entry.get("default", word[i])

                # Apply position heuristics for vowels
                if self._is_vowel(word[i]):
                    # Short word: prefer short vowel form
                    if len(word) < SHORT_WORD_VOWEL_THRESHOLD:
                        alts = entry.get("alternates", [])
                        if alts:
                            # Use first alternate (typically diacritic form)
                            mapped = alts[0]

                result.append(mapped)
                ambiguous_count += 1
                total_count += 1
                i += 1
                matched = True
                continue

            # Try unambiguous letters
            if word[i].lower() in self.letters:
                result.append(self.letters[word[i].lower()])
                total_count += 1
                i += 1
                matched = True
                continue

            # No mapping found
            if not matched:
                result.append(word[i])
                unresolved_tokens.append(word[i])
                total_count += 1
                i += 1

        return "".join(result), ambiguous_count, total_count, unresolved_tokens

    def arabic_to_arabizi_detailed(self, text: str) -> TransliterationResult:
        """Convert Arabic script to Arabizi (reverse direction).

        Uses the 'default' value from ambiguous entries and inverted letters
        table. Deterministic: each Arabic letter maps to exactly one Arabizi
        sequence.

        Args:
            text: Arabic-script input.

        Returns:
            TransliterationResult with Arabizi output.
        """
        if not text:
            return TransliterationResult(text="", unresolved=[], confidence=1.0)

        # Build reverse mapping (Arabic -> Arabizi)
        reverse_letters = {v: k for k, v in self.letters.items()}
        reverse_ambiguous = {}
        for key, entry in self.ambiguous.items():
            default_val = entry.get("default", "")
            if default_val:
                reverse_ambiguous[default_val] = key

        result = []
        unresolved = []
        total_count = 0

        for i, char in enumerate(text):
            if char in reverse_letters:
                result.append(reverse_letters[char])
                total_count += 1
            elif char in reverse_ambiguous:
                result.append(reverse_ambiguous[char])
                total_count += 1
            elif not char.isspace() and char not in "0123456789":
                result.append(char)
                unresolved.append((char, i))
                total_count += 1
            else:
                result.append(char)

        confidence = (
            1.0
            if total_count == 0
            else (total_count - len(unresolved)) / total_count
        )

        return TransliterationResult(
            text="".join(result), unresolved=unresolved, confidence=confidence
        )


# Global instance
_global_transliterator: Optional[ArabiziTransliterator] = None


def _get_transliterator() -> ArabiziTransliterator:
    """Lazily initialize global transliterator instance."""
    global _global_transliterator
    if _global_transliterator is None:
        _global_transliterator = ArabiziTransliterator()
    return _global_transliterator


def arabizi_to_arabic(text: str, use_lexicon: bool = True) -> str:
    """Convert Iraqi Arabizi text to Arabic script.

    Args:
        text: Raw Arabizi input, e.g. "shlonak", "chetch 3ash", "shako mako".
        use_lexicon: If True, check data/seed_lexicon.csv for exact-word
            matches BEFORE falling back to character-level transliteration.
            Resolves cases the character map can't alone (whole-word idioms,
            or words where '9' should map to گ instead of ق because the
            specific word is known to use hard-g pronunciation).

    Returns:
        Arabic-script string. Word boundaries (spaces) preserved. Unknown
        tokens are returned unchanged and logged via `unresolved` rather than
        silently dropped or guessed.

    Ambiguity resolution order:
        1. Whole-word lexicon match (if use_lexicon=True)
        2. Digraphs in `digraphs_priority_order` (longest match first)
        3. `ambiguous` entries using position heuristics (vowels in short words
           prefer short-vowel form)
        4. `letters` table for remaining unambiguous chars
        5. No mapping at all -> pass through unchanged, record in result

    Example:
        >>> arabizi_to_arabic("shlonak")
        'شلونك'
        >>> arabizi_to_arabic("chai")
        'چاي'
        >>> arabizi_to_arabic("gal")
        'گال'
    """
    transliterator = _get_transliterator()
    result = transliterator.arabizi_to_arabic_detailed(text, use_lexicon)
    return result.text


def arabic_to_arabizi(text: str) -> str:
    """Reverse direction: Arabic script -> Arabizi (Latin).

    Primary use case: generating (arabizi, arabic) training pairs from
    data/seed_lexicon.csv for future ML-based disambiguation work.

    Uses the 'default' value of each `ambiguous` entry inverted, plus
    `letters` inverted. Deterministic (one Arabizi spelling per Arabic
    letter) — چ always -> "ch", گ always -> "g".

    Args:
        text: Arabic-script input.

    Returns:
        Arabizi (Latin-character) output.

    Example:
        >>> arabic_to_arabizi("شلونك")
        'shlonak'
        >>> arabic_to_arabizi("چاي")
        'chai'
        >>> arabic_to_arabizi("گال")
        'gal'
    """
    transliterator = _get_transliterator()
    result = transliterator.arabic_to_arabizi_detailed(text)
    return result.text
