"""Reference parsing utilities for Biblical citations."""
import re
from typing import Dict, Union


def canonize_book_name(name: str) -> str:
    """
    Convert numbered book names to Roman numeral form.

    Sefaria uses Roman numerals (I Kings, II Samuel, etc.), not Arabic numerals.
    This function ensures consistency by converting "1 Kings" → "I Kings", etc.

    Args:
        name: Book name that may use Arabic numerals (e.g., "1 Kings", "2 Samuel")

    Returns:
        Canonized book name using Roman numerals (e.g., "I Kings", "II Samuel")

    Examples:
        >>> canonize_book_name("1 Kings")
        'I Kings'
        >>> canonize_book_name("2 Samuel")
        'II Samuel'
        >>> canonize_book_name("Genesis")
        'Genesis'
    """
    # Map of Arabic to Roman numerals for books
    replacements = {
        "1 ": "I ",
        "2 ": "II ",
        "3 ": "III ",
    }

    result = name
    for arabic, roman in replacements.items():
        if result.startswith(arabic):
            result = roman + result[2:]
            break

    return result


def extract_book_name(ref: str) -> str:
    """
    Extract the book name from a Biblical reference.

    Args:
        ref: Full reference like "Genesis 23:1" or "I Kings 1:1"

    Returns:
        Book name in canonical form (with Roman numerals)

    Examples:
        >>> extract_book_name("Genesis 23:1")
        'Genesis'
        >>> extract_book_name("1 Kings 1:1")
        'I Kings'
        >>> extract_book_name("II Samuel 22:1")
        'II Samuel'
    """
    # Match pattern: [book name] [number]:[number]
    # Book name can have multiple words (e.g., "I Kings", "Song of Songs")
    pattern = r"^(.+?)\s+\d+:\d+"
    match = re.match(pattern, ref)

    if not match:
        raise ValueError(f"Unable to extract book name from reference: {ref}")

    book_name = match.group(1)
    return canonize_book_name(book_name)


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

    Handles Sefaria formats including:
    - Basic: "Bava Batra 58a"
    - With line numbers: "Bava Batra 141a:6"
    - With commentary prefix: "Ben Yehoyada on Sanhedrin 22a:5"

    Args:
        ref: Reference string

    Returns:
        Dict with tractate, daf (page number), amud (side: a or b)

    Raises:
        ValueError: If reference cannot be parsed
    """
    # Strip commentary prefixes (e.g., "Ben Yehoyada on ")
    # Pattern: any text followed by " on "
    commentary_pattern = r"^.+?\s+on\s+"
    ref = re.sub(commentary_pattern, "", ref)

    # Strip line numbers (e.g., ":6" or ":14")
    # Pattern: colon followed by numbers at the end or before more punctuation
    ref = re.sub(r":\d+(-\d+)?", "", ref)

    # Parse tractate, daf, and amud
    # Pattern: tractate name, space, daf number, amud (a or b)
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

def parse_yerushalmi_ref(ref: str) -> Dict[str, Union[str, int]]:
    """
    Parse a Jerusalem Talmud (Yerushalmi) reference into components.

    Format: "Jerusalem Talmud [Tractate] [chapter]:[verse]"
    Example: "Jerusalem Talmud Berakhot 1:5"

    Args:
        ref: Jerusalem Talmud reference string

    Returns:
        dict with keys: tractate (full name with "Jerusalem Talmud"),
                       chapter (int), verse (int)

    Raises:
        ValueError: If reference doesn't match expected format

    Examples:
        >>> parse_yerushalmi_ref("Jerusalem Talmud Berakhot 1:5")
        {'tractate': 'Jerusalem Talmud Berakhot', 'chapter': 1, 'verse': 5}
    """
    # Must start with "Jerusalem Talmud "
    if not ref.startswith("Jerusalem Talmud "):
        raise ValueError(f"Not a Jerusalem Talmud reference: {ref}")

    # Pattern: "Jerusalem Talmud [Tractate Name] [chapter]:[verse]"
    # Example: "Jerusalem Talmud Berakhot 1:5"
    pattern = r"^(Jerusalem Talmud .+?)\s+(\d+):(\d+)$"
    match = re.match(pattern, ref)

    if not match:
        raise ValueError(f"Unable to parse Yerushalmi reference: {ref}")

    tractate_full, chapter_str, verse_str = match.groups()

    return {
        "tractate": tractate_full,
        "chapter": int(chapter_str),
        "verse": int(verse_str)
    }


def parse_midrash_ref(ref: str) -> Dict[str, Union[str, int]]:
    """
    Parse a Midrash reference into components.

    Format: "[Midrash Name] [chapter]:[section]"
    Example: "Bereshit Rabbah 58:7"
            "Mekhilta DeRabbi Yishmael, Tractate Pischa 1:3"

    Args:
        ref: Midrash reference string

    Returns:
        dict with keys: text (full midrash name), chapter (int), section (int)

    Raises:
        ValueError: If reference doesn't match expected format

    Examples:
        >>> parse_midrash_ref("Bereshit Rabbah 58:7")
        {'text': 'Bereshit Rabbah', 'chapter': 58, 'section': 7}
        >>> parse_midrash_ref("Mekhilta DeRabbi Yishmael, Tractate Pischa 1:3")
        {'text': 'Mekhilta DeRabbi Yishmael, Tractate Pischa', 'chapter': 1, 'section': 3}
    """
    # Pattern: "[Midrash Name] [chapter]:[section]"
    # Midrash name can have multiple words, commas, etc.
    pattern = r"^(.+?)\s+(\d+):(\d+)$"
    match = re.match(pattern, ref)

    if not match:
        raise ValueError(f"Unable to parse Midrash reference: {ref}")

    text_name, chapter_str, section_str = match.groups()

    return {
        "text": text_name,
        "chapter": int(chapter_str),
        "section": int(section_str)
    }
