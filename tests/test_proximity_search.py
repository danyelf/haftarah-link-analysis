"""Tests for proximity_search module."""
import pandas as pd
import pytest
from src.proximity_search import extract_talmud_location, find_proximity_matches


def test_extract_talmud_location():
    """Test extracting tractate, daf, amud from Talmud references."""
    matches = pd.DataFrame({
        'talmud_location': ['Bava Kamma 92b:6', 'Sanhedrin 22a:13', 'Berakhot 34b:3'],
        'torah_ref': ['Genesis 24:34', 'Genesis 24:1', 'Genesis 24:63']
    })

    result = extract_talmud_location(matches)

    assert len(result) == 3
    assert 'tractate' in result.columns
    assert 'daf' in result.columns
    assert 'amud' in result.columns

    assert result.iloc[0]['tractate'] == 'Bava Kamma'
    assert result.iloc[0]['daf'] == 92
    assert result.iloc[0]['amud'] == 'b'


def test_find_proximity_same_daf():
    """Test finding matches on the same daf (max_daf_distance=0)."""
    torah = pd.DataFrame({
        'talmud_location': ['Bava Kamma 92b:6', 'Bava Kamma 92b:9'],
        'torah_ref': ['Genesis 24:34', 'Genesis 24:67']
    })

    haftarah = pd.DataFrame({
        'talmud_location': ['Bava Kamma 92b:8', 'Sanhedrin 22a:13'],
        'haftarah_ref': ['I Kings 1:26', 'I Kings 1:1']
    })

    evidence = find_proximity_matches(torah, haftarah, max_daf_distance=0)

    # Should find 2 matches (both Torah on 92b match with Haftarah on 92b)
    assert len(evidence) == 2
    assert all(evidence['tractate'] == 'Bava Kamma')
    assert all(evidence['daf_distance'] == 0)


def test_find_proximity_within_1_daf():
    """Test finding matches within 1 daf."""
    torah = pd.DataFrame({
        'talmud_location': ['Bava Kamma 92b:6', 'Bava Kamma 94a:5'],
        'torah_ref': ['Genesis 24:34', 'Genesis 24:67']
    })

    haftarah = pd.DataFrame({
        'talmud_location': ['Bava Kamma 93a:8', 'Bava Kamma 95a:3'],
        'haftarah_ref': ['I Kings 1:26', 'I Kings 1:1']
    })

    evidence = find_proximity_matches(torah, haftarah, max_daf_distance=1)

    # Should find 3 matches:
    # - 92b and 93a (distance=1)
    # - 94a and 93a (distance=1)
    # - 94a and 95a (distance=1)
    assert len(evidence) == 3
    assert all(evidence['daf_distance'] == 1)


def test_find_proximity_different_tractates():
    """Test that different tractates don't match."""
    torah = pd.DataFrame({
        'talmud_location': ['Bava Kamma 92b:6'],
        'torah_ref': ['Genesis 24:34']
    })

    haftarah = pd.DataFrame({
        'talmud_location': ['Sanhedrin 92b:8'],  # Same daf, different tractate
        'haftarah_ref': ['I Kings 1:26']
    })

    evidence = find_proximity_matches(torah, haftarah, max_daf_distance=0)

    # Should find no matches (different tractates)
    assert len(evidence) == 0


def test_find_proximity_too_far():
    """Test that daf too far apart don't match."""
    torah = pd.DataFrame({
        'talmud_location': ['Bava Kamma 92b:6'],
        'torah_ref': ['Genesis 24:34']
    })

    haftarah = pd.DataFrame({
        'talmud_location': ['Bava Kamma 95a:8'],  # 3 daf away
        'haftarah_ref': ['I Kings 1:26']
    })

    # With max_daf_distance=1, should not match
    evidence = find_proximity_matches(torah, haftarah, max_daf_distance=1)
    assert len(evidence) == 0

    # With max_daf_distance=3, should match
    evidence = find_proximity_matches(torah, haftarah, max_daf_distance=3)
    assert len(evidence) == 1


def test_find_proximity_empty_input():
    """Test with empty DataFrames."""
    torah = pd.DataFrame({'talmud_location': [], 'torah_ref': []})
    haftarah = pd.DataFrame({'talmud_location': [], 'haftarah_ref': []})

    evidence = find_proximity_matches(torah, haftarah, max_daf_distance=0)

    assert len(evidence) == 0


def test_find_proximity_yerushalmi_same_chapter():
    """Test finding matches in Yerushalmi with same chapter (max_daf_distance=0)."""
    torah = pd.DataFrame({
        'talmud_location': ['Jerusalem Talmud Berakhot 1:5', 'Jerusalem Talmud Berakhot 1:8'],
        'torah_ref': ['Genesis 24:34', 'Genesis 24:67']
    })

    haftarah = pd.DataFrame({
        'talmud_location': ['Jerusalem Talmud Berakhot 1:7', 'Jerusalem Talmud Berakhot 2:3'],
        'haftarah_ref': ['I Kings 1:26', 'I Kings 1:1']
    })

    evidence = find_proximity_matches(torah, haftarah, max_daf_distance=0)

    # Should find 2 matches (both Torah in chapter 1 match with Haftarah in chapter 1)
    # For Yerushalmi, max_daf_distance=0 means same chapter
    assert len(evidence) == 2
    assert all(evidence['tractate'] == 'Jerusalem Talmud Berakhot')
    assert all(evidence['daf_distance'] == 0)
