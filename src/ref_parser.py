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
