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

def test_parse_talmud_ref():
    """Test parsing Talmud references."""
    from src.ref_parser import parse_talmud_ref

    result = parse_talmud_ref("Bava Batra 58a")
    assert result == {"tractate": "Bava Batra", "daf": 58, "amud": "a"}

def test_get_nearby_talmud_refs_same_daf():
    """Test getting nearby refs for same daf (page)."""
    from src.ref_parser import get_nearby_talmud_refs

    result = get_nearby_talmud_refs("Bava Batra 58a")
    assert "Bava Batra 58a" in result
    assert "Bava Batra 58b" in result
    assert len(result) == 2

def test_parse_talmud_ref_with_line_numbers():
    """Test parsing Talmud references with line numbers (Sefaria format)."""
    from src.ref_parser import parse_talmud_ref

    # Should strip line numbers and parse tractate/daf
    result = parse_talmud_ref("Bava Batra 141a:6")
    assert result == {"tractate": "Bava Batra", "daf": 141, "amud": "a"}

    result = parse_talmud_ref("Avodah Zarah 29a:5")
    assert result == {"tractate": "Avodah Zarah", "daf": 29, "amud": "a"}

def test_parse_talmud_ref_with_commentary_prefix():
    """Test parsing Talmud references with commentary prefixes."""
    from src.ref_parser import parse_talmud_ref

    # Should strip "Ben Yehoyada on" prefix
    result = parse_talmud_ref("Ben Yehoyada on Sanhedrin 22a:5")
    assert result == {"tractate": "Sanhedrin", "daf": 22, "amud": "a"}

    # Should strip other commentary prefixes
    result = parse_talmud_ref("Rashi on Bava Metzia 87a:14")
    assert result == {"tractate": "Bava Metzia", "daf": 87, "amud": "a"}

def test_parse_talmud_ref_invalid_formats():
    """Test that non-Bavli formats raise ValueError."""
    from src.ref_parser import parse_talmud_ref

    # Avot DeRabbi Natan doesn't have daf/amud format
    with pytest.raises(ValueError):
        parse_talmud_ref("Avot DeRabbi Natan 13:3")

    # Jerusalem Talmud has different format
    with pytest.raises(ValueError):
        parse_talmud_ref("Jerusalem Talmud Berakhot 1:1")

def test_parse_yerushalmi_ref():
    """Test parsing Jerusalem Talmud references."""
    from src.ref_parser import parse_yerushalmi_ref

    # Basic format: "Jerusalem Talmud Berakhot 1:5"
    result = parse_yerushalmi_ref("Jerusalem Talmud Berakhot 1:5")
    assert result == {
        "tractate": "Jerusalem Talmud Berakhot",
        "chapter": 1,
        "verse": 5
    }

def test_parse_yerushalmi_ref_different_tractate():
    """Test parsing Jerusalem Talmud with different tractate."""
    from src.ref_parser import parse_yerushalmi_ref

    result = parse_yerushalmi_ref("Jerusalem Talmud Shabbat 7:2")
    assert result == {
        "tractate": "Jerusalem Talmud Shabbat",
        "chapter": 7,
        "verse": 2
    }

def test_parse_yerushalmi_ref_invalid():
    """Test that invalid Yerushalmi references raise ValueError."""
    from src.ref_parser import parse_yerushalmi_ref

    with pytest.raises(ValueError):
        parse_yerushalmi_ref("Berakhot 1:5")  # Missing "Jerusalem Talmud"

    with pytest.raises(ValueError):
        parse_yerushalmi_ref("Jerusalem Talmud Berakhot")  # Missing chapter:verse
