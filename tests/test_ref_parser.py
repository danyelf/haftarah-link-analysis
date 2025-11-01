import pytest
from src.ref_parser import parse_ref, is_in_range

def test_parse_single_verse():
    """Test parsing a single verse reference."""
    result = parse_ref("Genesis 23:4")
    assert result == {"book": "Genesis", "chapter": 23, "verse": 4}

def test_parse_range():
    """Test parsing a verse range."""
    result = parse_ref("Genesis 23:1-18")
    assert result == {
        "book": "Genesis",
        "start_chapter": 23,
        "start_verse": 1,
        "end_chapter": 23,
        "end_verse": 18
    }

def test_is_in_range_true():
    """Test that a verse is correctly identified as in range."""
    assert is_in_range("Genesis 23:4", "Genesis 23:1", "Genesis 25:18") == True

def test_is_in_range_false():
    """Test that a verse outside range is correctly identified."""
    assert is_in_range("Genesis 26:1", "Genesis 23:1", "Genesis 25:18") == False

def test_is_in_range_different_book():
    """Test that different book returns False."""
    assert is_in_range("Exodus 1:1", "Genesis 23:1", "Genesis 25:18") == False
