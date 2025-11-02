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
