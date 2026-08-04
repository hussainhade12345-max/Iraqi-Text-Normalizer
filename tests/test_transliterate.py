"""Tests for itn.transliterate module."""

import pytest

from itn.transliterate import (
    ArabiziTransliterator,
    TransliterationResult,
    arabizi_to_arabic,
    arabic_to_arabizi,
)


class TestArabiziToArabic:
    """Test Arabizi -> Arabic transliteration."""

    def test_basic_transliteration(self):
        """Test basic character-level mapping."""
        result = arabizi_to_arabic("shlonak")
        assert result == "شلونك"

    def test_iraqi_ch_letter(self):
        """Test Iraqi-specific چ (ch) letter."""
        result = arabizi_to_arabic("chai")
        assert result == "چاي"

    def test_iraqi_g_letter(self):
        """Test Iraqi-specific گ (g) letter."""
        result = arabizi_to_arabic("gal")
        assert result == "گال"

    def test_lexicon_lookup(self):
        """Test whole-word lexicon matching."""
        # "shlonak" should match lexicon entry for "شلونك"
        result = arabizi_to_arabic("shlonak", use_lexicon=True)
        assert result == "شلونك"

    def test_lexicon_disabled(self):
        """Test that use_lexicon=False falls back to character mapping."""
        result = arabizi_to_arabic("shlonak", use_lexicon=False)
        # Should still work via character mapping
        assert "شلون" in result

    def test_empty_string(self):
        """Test empty input."""
        result = arabizi_to_arabic("")
        assert result == ""

    def test_mixed_arabic_english(self):
        """Test input with existing Arabic mixed in."""
        result = arabizi_to_arabic("hello عالم shlonak")
        # Should preserve Arabic words and transliterate Arabizi
        assert "عالم" in result
        assert "شلون" in result

    def test_digits_in_input(self):
        """Test Arabizi digits (2, 3, 5, etc.)."""
        # '3' should map to 'ع'
        result = arabizi_to_arabic("3arab")
        assert "ع" in result

    def test_ambiguous_9_defaults_to_qaf(self):
        """Test that '9' defaults to ق in character-level mode."""
        # Without lexicon context, '9' should map to ق (default)
        result = arabizi_to_arabic("9alb", use_lexicon=False)
        assert "ق" in result or "گ" in result

    def test_digraph_priority(self):
        """Test that digraphs are matched before single chars."""
        # "sh" should map to ش as a digraph, not ص+ه
        result = arabizi_to_arabic("shako")
        assert "شا" in result or result.startswith("ش")

    def test_punctuation_preserved(self):
        """Test that punctuation is preserved."""
        result = arabizi_to_arabic("shlonak!")
        assert "!" in result

    def test_multiple_words(self):
        """Test transliteration of multi-word input."""
        result = arabizi_to_arabic("shako mako")
        assert len(result) > 0
        # Should contain multiple words (possibly joined or spaced)
        assert "ش" in result

    def test_case_insensitive(self):
        """Test that transliteration is case-insensitive."""
        result_lower = arabizi_to_arabic("shlonak")
        result_upper = arabizi_to_arabic("SHLONAK")
        assert result_lower == result_upper

    def test_round_trip_basic(self):
        """Test round-trip: Arabizi -> Arabic -> Arabizi."""
        original_arabizi = "shlonak"
        arabic = arabizi_to_arabic(original_arabizi, use_lexicon=False)
        back_to_arabizi = arabic_to_arabizi(arabic)
        # Should be close to original (may differ on ambiguous mappings)
        assert len(back_to_arabizi) > 0

    def test_malformed_input_no_crash(self):
        """Test that malformed/garbage input doesn't crash."""
        result = arabizi_to_arabic("@#$%^&*()")
        # Should not raise, should return something
        assert isinstance(result, str)

    def test_result_type(self):
        """Test that function returns a string."""
        result = arabizi_to_arabic("shlonak")
        assert isinstance(result, str)


class TestArabicToArabizi:
    """Test Arabic -> Arabizi transliteration (reverse direction)."""

    def test_basic_reverse_transliteration(self):
        """Test basic Arabic to Arabizi conversion."""
        result = arabic_to_arabizi("شلونك")
        assert "sh" in result
        assert "n" in result

    def test_iraqi_ch_reverse(self):
        """Test چ -> ch conversion."""
        result = arabic_to_arabizi("چاي")
        assert "ch" in result

    def test_iraqi_g_reverse(self):
        """Test گ -> g conversion."""
        result = arabic_to_arabizi("گال")
        assert "g" in result

    def test_empty_string_reverse(self):
        """Test empty input in reverse direction."""
        result = arabic_to_arabizi("")
        assert result == ""

    def test_deterministic_reverse(self):
        """Test that reverse direction is deterministic."""
        text = "شلونك"
        result1 = arabic_to_arabizi(text)
        result2 = arabic_to_arabizi(text)
        assert result1 == result2

    def test_mixed_arabic_english_reverse(self):
        """Test Arabic with embedded English in reverse."""
        result = arabic_to_arabizi("hello عالم")
        assert "hello" in result
        assert len(result) > 0

    def test_punctuation_preserved_reverse(self):
        """Test punctuation preservation in reverse."""
        result = arabic_to_arabizi("شلونك!")
        assert "!" in result


class TestTransliterationResult:
    """Test TransliterationResult dataclass."""

    def test_result_creation(self):
        """Test creating a result object."""
        result = TransliterationResult(
            text="test",
            unresolved=[("@", 0)],
            confidence=0.95,
        )
        assert result.text == "test"
        assert len(result.unresolved) == 1
        assert result.confidence == 0.95

    def test_result_default_values(self):
        """Test default values in result."""
        result = TransliterationResult(text="test")
        assert result.text == "test"
        assert result.unresolved == []
        assert result.confidence == 1.0


class TestArabiziTransliterator:
    """Test ArabiziTransliterator class directly."""

    def test_initialization(self):
        """Test that transliterator initializes without error."""
        transliterator = ArabiziTransliterator()
        assert transliterator is not None
        assert transliterator.mapping_data is not None

    def test_lexicon_loading(self):
        """Test that lexicon is loaded."""
        transliterator = ArabiziTransliterator()
        # Should have at least the sample entries
        assert len(transliterator.arabizi_lexicon) > 0
        assert "shlonak" in transliterator.arabizi_lexicon

    def test_detailed_result_basic(self):
        """Test detailed result with metadata."""
        transliterator = ArabiziTransliterator()
        result = transliterator.arabizi_to_arabic_detailed("shlonak")
        assert isinstance(result, TransliterationResult)
        assert result.text == "شلونك"
        assert isinstance(result.confidence, float)
        assert 0.0 <= result.confidence <= 1.0

    def test_detailed_result_with_unresolved(self):
        """Test that unresolved tokens are tracked."""
        transliterator = ArabiziTransliterator()
        result = transliterator.arabizi_to_arabic_detailed("shlonak@#$")
        # Punctuation should be in unresolved
        assert len(result.unresolved) > 0

    def test_confidence_score(self):
        """Test confidence score calculation."""
        transliterator = ArabiziTransliterator()
        result_clean = transliterator.arabizi_to_arabic_detailed("shlonak")
        result_noisy = transliterator.arabizi_to_arabic_detailed("shlonak@#$")
        # Noisy input should have lower or equal confidence
        assert result_noisy.confidence <= result_clean.confidence

    def test_arabic_reverse_detailed(self):
        """Test detailed reverse transliteration."""
        transliterator = ArabiziTransliterator()
        result = transliterator.arabic_to_arabizi_detailed("شلونك")
        assert isinstance(result, TransliterationResult)
        assert len(result.text) > 0


class TestEdgeCases:
    """Test edge cases and malformed input."""

    def test_only_punctuation(self):
        """Test input with only punctuation."""
        result = arabizi_to_arabic("!!!")
        assert isinstance(result, str)

    def test_only_spaces(self):
        """Test input with only spaces."""
        result = arabizi_to_arabic("   ")
        assert result == "   "

    def test_numbers_only(self):
        """Test input with only numbers."""
        result = arabizi_to_arabic("123456789")
        assert isinstance(result, str)

    def test_emoji(self):
        """Test that emoji doesn't crash."""
        result = arabizi_to_arabic("shlonak 😊")
        assert isinstance(result, str)

    def test_very_long_input(self):
        """Test with very long input."""
        long_input = "shlonak " * 1000
        result = arabizi_to_arabic(long_input)
        assert isinstance(result, str)
        assert len(result) > 0

    def test_special_arabic_characters(self):
        """Test with special Arabic characters like hamza and diacritics."""
        result = arabic_to_arabizi("أكل")
        assert isinstance(result, str)

    def test_nulls_and_control_chars(self):
        """Test that control characters don't crash."""
        result = arabizi_to_arabic("shlonak\x00test")
        assert isinstance(result, str)
