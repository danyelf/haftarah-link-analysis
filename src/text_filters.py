"""
Text classification functions for filtering citations.

These functions determine what counts as "actual text" vs "commentary"
for different categories (Talmud, Torah, Midrash, etc.).
"""

# Bavli tractates (36 core tractates)
BAVLI_TRACTATES = [
    # Seder Zeraim
    "Berakhot",

    # Seder Moed
    "Shabbat", "Eruvin", "Pesachim", "Yoma", "Sukkah", "Beitzah",
    "Rosh Hashanah", "Taanit", "Megillah", "Moed Katan", "Chagigah",

    # Seder Nashim
    "Yevamot", "Ketubot", "Nedarim", "Nazir", "Sotah", "Gittin", "Kiddushin",

    # Seder Nezikin
    "Bava Kamma", "Bava Metzia", "Bava Batra", "Sanhedrin", "Makkot",
    "Shevuot", "Avodah Zarah", "Horayot",

    # Seder Kodashim
    "Zevachim", "Menachot", "Chullin", "Bekhorot", "Arakhin", "Temurah",
    "Keritot", "Meilah", "Tamid",

    # Seder Tahorot
    "Niddah"
]


def is_actual_talmud(text_name: str) -> bool:
    """
    Check if a text is actual Talmud (not commentary).

    This function is designed to work with the "Text 1" or "Text 2" columns
    from the Sefaria links CSV files, which contain the base text name
    without page/daf numbers.

    Args:
        text_name: The value from the "Text 1" or "Text 2" column

    Returns:
        bool: True if this is actual Talmud text (Bavli or Yerushalmi),
              False if it's commentary or related text

    Examples:
        >>> is_actual_talmud("Shabbat")
        True
        >>> is_actual_talmud("Jerusalem Talmud Berakhot")
        True
        >>> is_actual_talmud("Rashi on Shabbat")
        False
        >>> is_actual_talmud("Rif Shabbat")
        False
        >>> is_actual_talmud("Avot DeRabbi Natan")
        False
    """
    # Bavli tractates
    if text_name in BAVLI_TRACTATES:
        return True

    # Jerusalem Talmud (Yerushalmi)
    if text_name.startswith("Jerusalem Talmud "):
        return True

    # Everything else is commentary or related texts
    # This includes:
    # - Rashi on [tractate]
    # - Tosafot on [tractate]
    # - Steinsaltz on [tractate]
    # - Rif [tractate]
    # - Avot DeRabbi Natan
    # - Korban HaEdah on Jerusalem Talmud [tractate]
    # - etc.
    return False


# Core Midrash Rabbah texts
MIDRASH_RABBAH = [
    "Bereshit Rabbah",
    "Shemot Rabbah",
    "Vayikra Rabbah",
    "Bamidbar Rabbah",
    "Devarim Rabbah",
    "Shir HaShirim Rabbah",
    "Ruth Rabbah",
    "Eichah Rabbah",
    "Kohelet Rabbah",
    "Esther Rabbah",
]

# Other major Midrashim (early, pre-10th century)
OTHER_MIDRASHIM = [
    # Halakhic Midrashim (Tannaitic)
    "Mekhilta DeRabbi Yishmael",
    "Mekhilta DeRabbi Shimon Ben Yochai",
    "Sifra",
    "Sifrei Bamidbar",
    "Sifrei Devarim",
    "Sifrei Zuta",

    # Aggadic Midrashim (early)
    "Pirkei DeRabbi Eliezer",
    "Pesikta DeRav Kahana",
    "Pesikta Rabbati",
    "Midrash Tanchuma",
    "Midrash Tanchuma Buber",
    "Aggadat Bereshit",
    "Tanna DeBei Eliyahu Rabbah",
    "Seder Olam Rabbah",

    # Note: Excluded late medieval Midrashim (10th-14th century):
    # - Midrash Tehillim (10th-14th century)
    # - Yalkut Shimoni on Torah (11th-14th century)
    # - Midrash Lekach Tov (12th century)
    # - Midrash Sekhel Tov (12th century)
    # - Midrash Aggadah (13th century)
    # - Tanna DeBei Eliyahu Zuta (10th century)
]

# Midrashim with section-level structure (each section is self-contained)
# These require exact section match for co-citation proximity
# Format examples: "Text chapter:section" where both must match
SECTION_LEVEL_MIDRASHIM = [
    # All Midrash Rabbah - each section is a complete exegetical unit
    "Bereshit Rabbah",
    "Shemot Rabbah",
    "Vayikra Rabbah",
    "Bamidbar Rabbah",
    "Devarim Rabbah",
    "Shir HaShirim Rabbah",
    "Ruth Rabbah",
    "Eichah Rabbah",
    "Kohelet Rabbah",
    "Esther Rabbah",

    # Tanchuma - each section is self-contained
    "Midrash Tanchuma",
    "Midrash Tanchuma Buber",

    # Aggadat Bereshit - paragraph-level organization
    "Aggadat Bereshit",

    # Halakhic Midrashim with chapter:section format
    "Mekhilta DeRabbi Shimon Ben Yochai",

    # Tanna DeBei Eliyahu Rabbah - chapter:section format
    "Tanna DeBei Eliyahu Rabbah",
]


def is_actual_midrash(text_name: str) -> bool:
    """
    Check if a text is actual Midrash (not commentary).

    Filters out commentaries on Midrash (Rashi, Maharzu, etc.) and
    focuses on core Midrashic texts.

    Args:
        text_name: The value from the "Text 1" or "Text 2" column

    Returns:
        bool: True if this is actual Midrash text, False if commentary

    Examples:
        >>> is_actual_midrash("Bereshit Rabbah")
        True
        >>> is_actual_midrash("Mekhilta DeRabbi Yishmael, Tractate Pischa")
        True
        >>> is_actual_midrash("Rashi on Bereshit Rabbah")
        False
        >>> is_actual_midrash("Yefeh To'ar on Bereshit Rabbah")
        False
    """
    # Check Midrash Rabbah texts
    if text_name in MIDRASH_RABBAH:
        return True

    # Check other Midrashim (using startswith for texts with tractates)
    for midrash_name in OTHER_MIDRASHIM:
        if text_name.startswith(midrash_name):
            return True

    # Filter out commentaries (contain " on ")
    if " on " in text_name:
        return False

    # Everything else is not core Midrash
    return False


def requires_section_level_matching(text_name: str) -> bool:
    """
    Check if a text requires exact section-level matching for proximity.

    Some Midrashim are organized as self-contained sections where each
    paragraph is a complete unit. For these texts, co-citations must
    appear in the exact same section (e.g., both in 53:2), not just
    the same chapter (e.g., 53:2 and 53:5).

    Talmud texts always return False (they use daf-level proximity).

    Args:
        text_name: The text name (tractate or midrash name)

    Returns:
        bool: True if exact section match required, False if chapter-level ok

    Examples:
        >>> requires_section_level_matching("Bereshit Rabbah")
        True
        >>> requires_section_level_matching("Pirkei DeRabbi Eliezer")
        False
        >>> requires_section_level_matching("Bava Kamma")
        False
    """
    # Check if this text is in the section-level list
    for text in SECTION_LEVEL_MIDRASHIM:
        if text_name.startswith(text):
            return True

    return False
