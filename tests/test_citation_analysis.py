"""Tests for citation_analysis module."""
import pandas as pd
import pytest
from src.citation_analysis import find_tanakh_citations_in_range


def test_find_citations_single_book():
    """Test finding citations with a single book prefix."""
    # Create test data
    links_df = pd.DataFrame({
        'talmud_ref': ['Shabbat 10a', 'Berakhot 5b', 'Sanhedrin 22a'],
        'tanakh_ref': ['Genesis 23:5', 'Genesis 24:10', 'Exodus 1:1']
    })

    # Find citations in Genesis 23:1-25:18
    result = find_tanakh_citations_in_range(
        links_df, 'Genesis', 'Genesis 23:1', 'Genesis 25:18', 'torah_ref'
    )

    # Should find the first two (both in Genesis, both in range)
    assert len(result) == 2
    assert 'talmud_location' in result.columns
    assert 'torah_ref' in result.columns
    assert 'Shabbat 10a' in result['talmud_location'].values
    assert 'Berakhot 5b' in result['talmud_location'].values


def test_find_citations_multiple_prefixes():
    """Test finding citations with multiple book prefixes (alternate forms)."""
    # Create test data with alternate book names
    links_df = pd.DataFrame({
        'talmud_ref': ['Shabbat 10a', 'Berakhot 5b', 'Sanhedrin 22a'],
        'tanakh_ref': ['I Kings 1:5', '1 Kings 1:10', 'I Kings 2:1']
    })

    # Find citations with both "I Kings" and "1 Kings"
    result = find_tanakh_citations_in_range(
        links_df, ['I Kings', '1 Kings'], 'I Kings 1:1', 'I Kings 1:31', 'haftarah_ref'
    )

    # Should find the first two and normalize "1 Kings" to "I Kings"
    assert len(result) == 2
    assert 'haftarah_ref' in result.columns
    assert all(result['haftarah_ref'].str.startswith('I Kings'))
    assert '1 Kings' not in result['haftarah_ref'].values


def test_find_citations_out_of_range():
    """Test that out-of-range citations are filtered out."""
    links_df = pd.DataFrame({
        'talmud_ref': ['Shabbat 10a', 'Berakhot 5b'],
        'tanakh_ref': ['Genesis 22:1', 'Genesis 26:1']  # Both outside 23:1-25:18
    })

    result = find_tanakh_citations_in_range(
        links_df, 'Genesis', 'Genesis 23:1', 'Genesis 25:18', 'torah_ref'
    )

    # Should find nothing
    assert len(result) == 0


def test_find_citations_different_book():
    """Test that citations from different books are filtered out."""
    links_df = pd.DataFrame({
        'talmud_ref': ['Shabbat 10a', 'Berakhot 5b'],
        'tanakh_ref': ['Genesis 24:1', 'Exodus 1:1']
    })

    result = find_tanakh_citations_in_range(
        links_df, 'Genesis', 'Genesis 23:1', 'Genesis 25:18', 'torah_ref'
    )

    # Should only find Genesis, not Exodus
    assert len(result) == 1
    assert result['torah_ref'].iloc[0] == 'Genesis 24:1'


def test_find_citations_empty_input():
    """Test with empty DataFrame."""
    links_df = pd.DataFrame({'talmud_ref': [], 'tanakh_ref': []})

    result = find_tanakh_citations_in_range(
        links_df, 'Genesis', 'Genesis 23:1', 'Genesis 25:18', 'torah_ref'
    )

    assert len(result) == 0
    assert 'talmud_location' in result.columns
    assert 'torah_ref' in result.columns
