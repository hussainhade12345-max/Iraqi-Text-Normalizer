"""Tests for itn.normalize module."""

import pytest

from itn.normalize import (
    NormalizationChange,
    NormalizationResult,
    TextNormalizer,
    normalize_text,
    normalize_with_context,
)


class TestNormalizeText:
    """Test normalize_text function."""

    def test_elongation_collapse(self):
        """Test collapsing repeated characters (elongation)."""
        result = normalize_text("زيييييين")
        # Should collapse to single ي
        assert result.normalized == "زين"
        assert len(result.changes) > 0
        assert any(c.rule == "elongation_collapse" for c in result.changes)

    def test_no_normalization_needed(self):
        """Test that canonical input is unchanged."""
        result = normalize_text("زين")
        assert result.normalized == "زين"
        assert result.original == "زين"
        # Changes should be minimal or empty for already-canonical text
        # (unless lexicon processing adds metadata)

    def test_empty_string(self):
        """Test empty input."""
        result = normalize_text("")
        assert result.original == ""
        assert result.normalized == ""
        assert len(result.changes) == 0

    def test_preserves_spaces(self):
        """Test that spaces are preserved."""
        result = normalize_text("زين زين")
        assert " " in result.normalized

    def test_preserves_punctuation(self):
        """Test that punctuation is preserved."""
        result = normalize_text("زين!")
        assert "!" in result.normalized

    def test_multiple_elongations(self):
        """Test multiple elongations in one text."""
        result = normalize_text("زيييييين بببب")
        # Should have collapsed both
        assert result.normalized.count("ي") <= 1  # At most one ي
        assert result.normalized.count("ب") == 1  # Single ب

    def test_short_repetition_not_collapsed(self):
        """Test that short repetitions (< threshold) are kept."""
        result = normalize_text("زيين")  # Only 2 ي's
        # Short repetition should not be collapsed
        assert result.normalized.count("ي") == 2

    def test_mixed_arabic_english(self):
        """Test with mixed Arabic and English."""
        result = normalize_text("زين hello")
        assert result.normalized == "زين hello"

    def test_normalization_with_punctuation(self):
        """Test normalization of text with punctuation."""
        result = normalize_text("زيييييين!!!")
        # Should collapse ي's but keep punctuation
        assert result.normalized.endswith("!!!")
        assert "زين" in result.normalized

    def test_result_type(self):
        """Test that function returns NormalizationResult."""
        result = normalize_text("زين")
        assert isinstance(result, NormalizationResult)
        assert isinstance(result.original, str)
        assert isinstance(result.normalized, str)
        assert isinstance(result.changes, list)

    def test_changes_metadata(self):
        """Test that changes include proper metadata."""
        result = normalize_text("زيييييين")
        if result.changes:
            change = result.changes[0]
            assert isinstance(change, NormalizationChange)
            assert change.original_token
            assert change.normalized_token
            assert change.rule
            assert isinstance(change.span, tuple)
            assert len(change.span) == 2

    def test_diacritic_stripping(self):
        """Test that diacritics are removed."""
        # زَ = ز with fatha
        text_with_diacritic = "زَين"
        result = normalize_text(text_with_diacritic)
        # Diacritic should be removed
        assert result.normalized == "زين"

    def test_preserve_original_parameter(self):
        """Test preserve_original parameter."""
        result_preserve = normalize_text("زيييييين", preserve_original=True)
        result_no_preserve = normalize_text(
            "زيييييين", preserve_original=False
        )
        # Both should return valid NormalizationResult
        assert isinstance(result_preserve, NormalizationResult)
        assert isinstance(result_no_preserve, NormalizationResult)


class TestNormalizationResult:
    """Test NormalizationResult dataclass."""

    def test_creation(self):
        """Test creating a result object."""
        result = NormalizationResult(
            original="test",
            normalized="tist",
            changes=[],
        )
        assert result.original == "test"
        assert result.normalized == "tist"
        assert len(result.changes) == 0

    def test_default_changes(self):
        """Test that changes defaults to empty list."""
        result = NormalizationResult(
            original="test",
            normalized="test",
        )
        assert result.changes == []


class TestNormalizationChange:
    """Test NormalizationChange dataclass."""

    def test_creation(self):
        """Test creating a change object."""
        change = NormalizationChange(
            original_token="زيييييين",
            normalized_token="زين",
            span=(0, 8),
            rule="elongation_collapse",
        )
        assert change.original_token == "زيييييين"
        assert change.normalized_token == "زين"
        assert change.span == (0, 8)
        assert change.rule == "elongation_collapse"
        assert change.source_governorate is None

    def test_creation_with_governorate(self):
        """Test creating a change with governorate metadata."""
        change = NormalizationChange(
            original_token="test",
            normalized_token="test",
            span=(0, 4),
            rule="lexicon_variant_map",
            source_governorate="Baghdad",
        )
        assert change.source_governorate == "Baghdad"


class TestTextNormalizer:
    """Test TextNormalizer class directly."""

    def test_initialization(self):
        """Test that normalizer initializes without error."""
        normalizer = TextNormalizer()
        assert normalizer is not None

    def test_lexicon_loading(self):
        """Test that lexicon is loaded."""
        normalizer = TextNormalizer()
        # Should have loaded lexicon entries
        assert isinstance(normalizer.lexicon, dict)

    def test_detailed_normalization(self):
        """Test normalize_detailed method."""
        normalizer = TextNormalizer()
        result = normalizer.normalize_detailed("زيييييين")
        assert isinstance(result, NormalizationResult)
        assert result.normalized == "زين"

    def test_char_normalization(self):
        """Test character-level normalization."""
        normalizer = TextNormalizer()
        # Test diacritic removal
        result_with_diacritic = "زَين"
        normalized = normalizer._normalize_chars(result_with_diacritic)
        assert normalized == "زين"

    def test_collapse_elongation_internal(self):
        """Test elongation collapse on normalizer directly."""
        normalizer = TextNormalizer()
        result = normalizer._collapse_elongation("زيييييين")
        assert result == "زين"

    def test_is_arabic(self):
        """Test Arabic character detection."""
        normalizer = TextNormalizer()
        assert normalizer._is_arabic("ز")
        assert normalizer._is_arabic("ي")
        assert not normalizer._is_arabic("a")
        assert not normalizer._is_arabic("1")


class TestNormalizeWithContext:
    """Test normalize_with_context stub."""

    def test_raises_not_implemented(self):
        """Test that normalize_with_context raises NotImplementedError."""
        with pytest.raises(NotImplementedError):
            normalize_with_context("شلونج")

    def test_raises_with_context_parameter(self):
        """Test that it raises even with context provided."""
        with pytest.raises(NotImplementedError):
            normalize_with_context("شلونج", context="feminine surroundings")

    def test_error_message_informative(self):
        """Test that error message explains the limitation."""
        try:
            normalize_with_context("شلونج")
        except NotImplementedError as e:
            error_msg = str(e)
            assert "v2" in error_msg or "future" in error_msg


class TestEdgeCases:
    """Test edge cases for normalization."""

    def test_only_diacritics(self):
        """Test text with only diacritics and no base characters."""
        result = normalize_text("َُِ")
        # Should not crash
        assert isinstance(result, NormalizationResult)

    def test_very_long_elongation(self):
        """Test very long repetition of characters."""
        long_text = "ز" + "ي" * 100 + "ن"
        result = normalize_text(long_text)
        # Should collapse to single character
        assert result.normalized.count("ي") == 1

    def test_mixed_different_elongations(self):
        """Test alternating elongations."""
        result = normalize_text("زييبببن")
        assert isinstance(result, NormalizationResult)

    def test_null_bytes(self):
        """Test that null bytes don't crash."""
        result = normalize_text("زين\x00زين")
        assert isinstance(result, NormalizationResult)

    def test_emoji_mixed(self):
        """Test with emoji mixed in."""
        result = normalize_text("زيييييين 😊")
        assert isinstance(result, NormalizationResult)
        assert "😊" in result.normalized

    def test_only_spaces(self):
        """Test input with only spaces."""
        result = normalize_text("   ")
        assert result.normalized == "   "

    def test_numbers_only(self):
        """Test input with only numbers."""
        result = normalize_text("123456")
        assert isinstance(result, NormalizationResult)
