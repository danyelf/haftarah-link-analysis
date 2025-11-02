"""Tests for text_filters module."""
import pytest
from src.text_filters import is_actual_talmud


def test_bavli_tractates():
    """Test that Bavli tractates are identified as actual Talmud."""
    assert is_actual_talmud("Shabbat") is True
    assert is_actual_talmud("Berakhot") is True
    assert is_actual_talmud("Bava Kamma") is True
    assert is_actual_talmud("Sanhedrin") is True
    assert is_actual_talmud("Niddah") is True


def test_yerushalmi():
    """Test that Jerusalem Talmud is identified as actual Talmud."""
    assert is_actual_talmud("Jerusalem Talmud Shabbat") is True
    assert is_actual_talmud("Jerusalem Talmud Berakhot") is True
    assert is_actual_talmud("Jerusalem Talmud Ketubot") is True


def test_commentaries_with_on():
    """Test that commentaries with 'on' are filtered out."""
    assert is_actual_talmud("Rashi on Shabbat") is False
    assert is_actual_talmud("Tosafot on Bava Kamma") is False
    assert is_actual_talmud("Steinsaltz on Sanhedrin") is False
    assert is_actual_talmud("Korban HaEdah on Jerusalem Talmud Shabbat") is False


def test_commentaries_without_on():
    """Test that commentaries without 'on' are filtered out."""
    assert is_actual_talmud("Rif Shabbat") is False
    assert is_actual_talmud("Rashbam on Bava Batra") is False
    assert is_actual_talmud("Avot DeRabbi Natan") is False


def test_edge_cases():
    """Test edge cases."""
    # Minor tractates should be filtered out
    assert is_actual_talmud("Avot DeRabbi Natan") is False

    # Must be exact match for Bavli (not partial)
    assert is_actual_talmud("Shabbat Commentary") is False

    # Jerusalem Talmud must have the prefix
    assert is_actual_talmud("Talmud Yerushalmi Shabbat") is False
