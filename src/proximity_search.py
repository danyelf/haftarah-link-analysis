"""
Functions for finding co-citations based on proximity in Talmud.
"""
import pandas as pd
from src.ref_parser import parse_talmud_ref, parse_yerushalmi_ref


def extract_talmud_location(matches_df, location_column='talmud_location'):
    """
    Extract tractate, daf/chapter, and amud/verse from Talmud location strings.

    Handles both Bavli (daf/amud) and Yerushalmi (chapter/verse) formats.
    For Yerushalmi, chapter is stored in the 'daf' column and verse in 'amud'.

    Args:
        matches_df: DataFrame with a column containing Talmud references
        location_column: Name of the column with Talmud references

    Returns:
        DataFrame with added columns: tractate, daf (or chapter for Yerushalmi),
                                      amud (or verse for Yerushalmi)
    """
    def parse_location(ref):
        """Parse Talmud reference and return tractate, daf, amud.

        Auto-detects Bavli vs Yerushalmi:
        - Bavli: uses daf/amud format (e.g., "Bava Kamma 92b:6")
        - Yerushalmi: uses chapter:verse format (e.g., "Jerusalem Talmud Berakhot 1:5")

        For Yerushalmi, chapter is mapped to daf column, verse to amud column.
        """
        try:
            # Auto-detect: Yerushalmi refs start with "Jerusalem Talmud "
            if ref.startswith("Jerusalem Talmud "):
                parsed = parse_yerushalmi_ref(ref)
                # Map chapter->daf, verse->amud (reuse same columns)
                return pd.Series({
                    'tractate': parsed['tractate'],
                    'daf': parsed['chapter'],
                    'amud': str(parsed['verse'])
                })
            else:
                # Bavli reference
                parsed = parse_talmud_ref(ref)
                return pd.Series({
                    'tractate': parsed['tractate'],
                    'daf': parsed['daf'],
                    'amud': parsed['amud']
                })
        except (ValueError, KeyError):
            return pd.Series({'tractate': None, 'daf': None, 'amud': None})

    result = matches_df.copy()
    result[['tractate', 'daf', 'amud']] = result[location_column].apply(parse_location)

    # Remove rows where parsing failed
    result = result.dropna(subset=['tractate', 'daf'])

    return result


def find_proximity_matches(torah_matches, haftarah_matches, max_daf_distance=0):
    """
    Find co-citations where Torah and Haftarah are cited in proximity.

    Proximity is defined as:
    - Same tractate
    - Within max_daf_distance pages of each other

    Args:
        torah_matches: DataFrame with columns: talmud_location, torah_ref
        haftarah_matches: DataFrame with columns: talmud_location, haftarah_ref
        max_daf_distance: Maximum daf distance to consider as "proximity"
                         0 = same daf only (default)
                         1 = within 1 daf (e.g., 92b and 93a)
                         2 = within 2 daf, etc.

    Returns:
        DataFrame with co-citations, or empty DataFrame if none found

    Examples:
        >>> # Same daf only (92a and 92b match, but not 92b and 93a)
        >>> evidence = find_proximity_matches(torah, haftarah, max_daf_distance=0)

        >>> # Within 1 daf (92a and 92b match, 92b and 93a match)
        >>> evidence = find_proximity_matches(torah, haftarah, max_daf_distance=1)
    """
    if len(torah_matches) == 0 or len(haftarah_matches) == 0:
        return pd.DataFrame()

    # Extract tractate/daf/amud for both
    print("Extracting tractate and daf information...")
    torah_with_location = extract_talmud_location(torah_matches, 'talmud_location')
    haftarah_with_location = extract_talmud_location(haftarah_matches, 'talmud_location')

    print(f"Torah matches after parsing: {len(torah_with_location)}")
    print(f"Haftarah matches after parsing: {len(haftarah_with_location)}")

    if len(torah_with_location) == 0 or len(haftarah_with_location) == 0:
        return pd.DataFrame()

    # Find matches based on proximity
    matches = []

    for _, torah_row in torah_with_location.iterrows():
        # Find all haftarah citations in the same tractate
        same_tractate = haftarah_with_location[
            haftarah_with_location['tractate'] == torah_row['tractate']
        ]

        for _, haftarah_row in same_tractate.iterrows():
            # Check if daf numbers are within max_daf_distance
            daf_distance = abs(torah_row['daf'] - haftarah_row['daf'])

            if daf_distance <= max_daf_distance:
                matches.append({
                    'tractate': torah_row['tractate'],
                    'daf_torah': torah_row['daf'],
                    'amud_torah': torah_row['amud'],
                    'daf_haftarah': haftarah_row['daf'],
                    'amud_haftarah': haftarah_row['amud'],
                    'talmud_location_torah': torah_row['talmud_location'],
                    'torah_ref': torah_row['torah_ref'],
                    'talmud_location_haftarah': haftarah_row['talmud_location'],
                    'haftarah_ref': haftarah_row['haftarah_ref'],
                    'daf_distance': daf_distance
                })

    if len(matches) == 0:
        return pd.DataFrame()

    evidence = pd.DataFrame(matches)

    print(f"\nFound {len(evidence)} co-citations within {max_daf_distance} daf!")
    if len(evidence) > 0:
        print(f"Daf distance distribution:")
        print(evidence['daf_distance'].value_counts().sort_index())

    return evidence
