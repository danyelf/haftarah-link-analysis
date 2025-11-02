"""
Helper functions for analyzing citation links.
"""
import pandas as pd
from src.ref_parser import is_in_range


def find_tanakh_citations_in_range(links_df, book_prefixes, start_ref, end_ref, result_column_name):
    """
    Find Talmud citations to Tanakh verses in a specific range.

    This function filters a DataFrame of Talmud-Tanakh links to find citations
    that fall within a specific Biblical portion (e.g., a Torah reading or Haftarah).

    Args:
        links_df: DataFrame with 'talmud_ref' and 'tanakh_ref' columns
        book_prefixes: String or list of book name prefixes to search
                      (e.g., 'Genesis' or ['I Kings', '1 Kings'])
        start_ref: Start of range (e.g., 'Genesis 23:1')
        end_ref: End of range (e.g., 'Genesis 25:18')
        result_column_name: Name for the result column (e.g., 'torah_ref' or 'haftarah_ref')

    Returns:
        DataFrame with columns: talmud_location, {result_column_name}

    Examples:
        >>> # Find Torah portion citations
        >>> torah_matches = find_tanakh_citations_in_range(
        ...     links_df, 'Genesis', 'Genesis 23:1', 'Genesis 25:18', 'torah_ref'
        ... )

        >>> # Find Haftarah citations (with alternate book name)
        >>> haftarah_matches = find_tanakh_citations_in_range(
        ...     links_df, ['I Kings', '1 Kings'], 'I Kings 1:1', 'I Kings 1:31', 'haftarah_ref'
        ... )
    """
    # Convert single string to list
    if isinstance(book_prefixes, str):
        book_prefixes = [book_prefixes]

    # Filter for any of the book prefixes
    mask = pd.Series([False] * len(links_df), index=links_df.index)
    for prefix in book_prefixes:
        mask = mask | links_df['tanakh_ref'].astype(str).str.startswith(prefix)

    filtered_links = links_df[mask].copy()

    # Normalize all alternative forms to the first prefix
    # (e.g., "1 Kings" -> "I Kings")
    if len(book_prefixes) > 1:
        for alt_prefix in book_prefixes[1:]:
            filtered_links['tanakh_ref'] = filtered_links['tanakh_ref'].str.replace(
                alt_prefix, book_prefixes[0], regex=False
            )

    # Check if references are in range
    def check_in_range_wrapper(ref):
        try:
            return is_in_range(ref, start_ref, end_ref)
        except (ValueError, KeyError):
            return False

    filtered_links['in_range'] = filtered_links['tanakh_ref'].apply(check_in_range_wrapper)

    # Filter for matches
    in_range_links = filtered_links[filtered_links['in_range']]

    # Handle empty result case
    if len(in_range_links) == 0:
        return pd.DataFrame(columns=['talmud_location', result_column_name])

    # Return matches with renamed columns
    matches = in_range_links[['talmud_ref', 'tanakh_ref']].rename(
        columns={'talmud_ref': 'talmud_location', 'tanakh_ref': result_column_name}
    ).reset_index(drop=True)

    return matches
