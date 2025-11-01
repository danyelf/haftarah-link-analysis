"""Reference parsing utilities for Biblical citations."""
import re
from typing import Dict, Union

def parse_ref(ref: str) -> Dict[str, Union[str, int]]:
    """
    Parse a Biblical reference into components.

    Args:
        ref: Reference string like "Genesis 23:4" or "Genesis 23:1-18"

    Returns:
        Dict with book, chapter, verse (or range components)
    """
    # Handle single verse: "Genesis 23:4"
    single_pattern = r"^(.+?)\s+(\d+):(\d+)$"
    match = re.match(single_pattern, ref)
    if match:
        book, chapter, verse = match.groups()
        return {
            "book": book,
            "chapter": int(chapter),
            "verse": int(verse)
        }

    # Handle range: "Genesis 23:1-18"
    range_pattern = r"^(.+?)\s+(\d+):(\d+)-(\d+)$"
    match = re.match(range_pattern, ref)
    if match:
        book, chapter, start_verse, end_verse = match.groups()
        return {
            "book": book,
            "start_chapter": int(chapter),
            "start_verse": int(start_verse),
            "end_chapter": int(chapter),
            "end_verse": int(end_verse)
        }

    raise ValueError(f"Unable to parse reference: {ref}")

def is_in_range(ref: str, range_start: str, range_end: str) -> bool:
    """
    Check if a reference falls within a given range.

    Args:
        ref: Reference to check (e.g., "Genesis 23:4")
        range_start: Start of range (e.g., "Genesis 23:1")
        range_end: End of range (e.g., "Genesis 25:18")

    Returns:
        True if ref is within range, False otherwise
    """
    # Parse all three references
    ref_parsed = parse_ref(ref)
    start_parsed = parse_ref(range_start)
    end_parsed = parse_ref(range_end)

    # Must be same book
    if ref_parsed["book"] != start_parsed["book"]:
        return False

    # Create comparable tuples (chapter, verse)
    ref_tuple = (ref_parsed["chapter"], ref_parsed["verse"])
    start_tuple = (start_parsed["chapter"], start_parsed["verse"])
    end_tuple = (end_parsed["chapter"], end_parsed["verse"])

    return start_tuple <= ref_tuple <= end_tuple

def parse_talmud_ref(ref: str) -> Dict[str, Union[str, int]]:
    """
    Parse a Talmud reference into components.

    Args:
        ref: Reference like "Bava Batra 58a"

    Returns:
        Dict with tractate, daf (page number), amud (side: a or b)
    """
    pattern = r"^(.+?)\s+(\d+)([ab])$"
    match = re.match(pattern, ref)
    if not match:
        raise ValueError(f"Unable to parse Talmud reference: {ref}")

    tractate, daf, amud = match.groups()
    return {
        "tractate": tractate,
        "daf": int(daf),
        "amud": amud
    }

def get_nearby_talmud_refs(ref: str, proximity_type: str = "same_daf") -> list:
    """
    Get nearby Talmud references based on proximity type.

    Args:
        ref: Talmud reference like "Bava Batra 58a"
        proximity_type: Type of proximity ("same_daf" for now)

    Returns:
        List of nearby references
    """
    parsed = parse_talmud_ref(ref)

    if proximity_type == "same_daf":
        # Same daf means both sides (a and b)
        tractate = parsed["tractate"]
        daf = parsed["daf"]
        return [
            f"{tractate} {daf}a",
            f"{tractate} {daf}b"
        ]

    raise ValueError(f"Unknown proximity type: {proximity_type}")
