#!/usr/bin/env python3
"""
Command-line tool for analyzing Torah-Haftarah co-citations.

Usage:
    # Analyze by portion name
    python scripts/analyze_portion.py "Chayei Sarah"

    # Analyze by index (0-based)
    python scripts/analyze_portion.py --index 4

    # Analyze all portions
    python scripts/analyze_portion.py --all
"""
import argparse
import json
import sys
import glob
import pandas as pd
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from src.ref_parser import extract_book_name
from src.text_filters import is_actual_talmud, is_actual_midrash
from src.citation_analysis import find_tanakh_citations_in_range
from src.proximity_search import find_proximity_matches


def load_sefaria_data():
    """Load the Sefaria links data once (efficient for batch analysis)."""
    print("Loading Sefaria citation links database...", file=sys.stderr)
    csv_files = sorted(glob.glob('data/links*.csv'))

    if not csv_files:
        raise FileNotFoundError("No links CSV files found in data/ directory")

    dfs = []
    for csv_file in csv_files:
        df = pd.read_csv(csv_file)
        dfs.append(df)

    links_df = pd.concat(dfs, ignore_index=True)
    print(f"Loaded {len(links_df):,} citation links\n", file=sys.stderr)

    return links_df


def prepare_talmud_links(links_df):
    """Filter and prepare Talmud citation links."""
    # Filter for Talmud ↔ Tanakh links
    talmud_to_tanakh = links_df[
        (links_df['Category 1'] == 'Talmud') &
        (links_df['Category 2'] == 'Tanakh')
    ].copy()

    tanakh_to_talmud = links_df[
        (links_df['Category 1'] == 'Tanakh') &
        (links_df['Category 2'] == 'Talmud')
    ].copy()

    # Normalize direction
    talmud_to_tanakh['talmud_ref'] = talmud_to_tanakh['Citation 1']
    talmud_to_tanakh['tanakh_ref'] = talmud_to_tanakh['Citation 2']
    talmud_to_tanakh['talmud_text'] = talmud_to_tanakh['Text 1']

    tanakh_to_talmud['talmud_ref'] = tanakh_to_talmud['Citation 2']
    tanakh_to_talmud['tanakh_ref'] = tanakh_to_talmud['Citation 1']
    tanakh_to_talmud['talmud_text'] = tanakh_to_talmud['Text 2']

    talmud_tanakh_links = pd.concat([
        talmud_to_tanakh[['talmud_ref', 'tanakh_ref', 'talmud_text']],
        tanakh_to_talmud[['talmud_ref', 'tanakh_ref', 'talmud_text']]
    ], ignore_index=True)

    # Filter for actual Talmud (not commentaries)
    talmud_tanakh_links['is_actual'] = talmud_tanakh_links['talmud_text'].apply(is_actual_talmud)
    talmud_tanakh_links = talmud_tanakh_links[talmud_tanakh_links['is_actual']].copy()
    talmud_tanakh_links = talmud_tanakh_links.drop(columns=['is_actual'])

    return talmud_tanakh_links


def prepare_midrash_links(links_df):
    """Filter and prepare Midrash citation links."""
    # Filter for Midrash ↔ Tanakh links
    midrash_to_tanakh = links_df[
        (links_df['Category 1'] == 'Midrash') &
        (links_df['Category 2'] == 'Tanakh')
    ].copy()

    tanakh_to_midrash = links_df[
        (links_df['Category 1'] == 'Tanakh') &
        (links_df['Category 2'] == 'Midrash')
    ].copy()

    # Normalize direction
    midrash_to_tanakh['midrash_ref'] = midrash_to_tanakh['Citation 1']
    midrash_to_tanakh['tanakh_ref'] = midrash_to_tanakh['Citation 2']
    midrash_to_tanakh['midrash_text'] = midrash_to_tanakh['Text 1']

    tanakh_to_midrash['midrash_ref'] = tanakh_to_midrash['Citation 2']
    tanakh_to_midrash['tanakh_ref'] = tanakh_to_midrash['Citation 1']
    tanakh_to_midrash['midrash_text'] = tanakh_to_midrash['Text 2']

    midrash_tanakh_links = pd.concat([
        midrash_to_tanakh[['midrash_ref', 'tanakh_ref', 'midrash_text']],
        tanakh_to_midrash[['midrash_ref', 'tanakh_ref', 'midrash_text']]
    ], ignore_index=True)

    # Filter for actual Midrash (not commentaries)
    midrash_tanakh_links['is_actual'] = midrash_tanakh_links['midrash_text'].apply(is_actual_midrash)
    midrash_tanakh_links = midrash_tanakh_links[midrash_tanakh_links['is_actual']].copy()
    midrash_tanakh_links = midrash_tanakh_links.drop(columns=['is_actual'])

    return midrash_tanakh_links


def analyze_portion(portion, talmud_links, midrash_links, verbose=False):
    """
    Analyze a single portion for Torah-Haftarah co-citations.

    Args:
        portion: Dict with 'name', 'torah', 'haftarah' keys
        talmud_links: Prepared Talmud citation links
        midrash_links: Prepared Midrash citation links
        verbose: If True, print detailed progress

    Returns:
        Dict with analysis results
    """
    portion_name = portion['name']

    # Extract book name from Torah portion
    torah_book = extract_book_name(portion['torah'][0])

    # Find Talmud citations to Torah portion
    torah_talmud = find_tanakh_citations_in_range(
        talmud_links,
        book_prefixes=torah_book,
        start_ref=portion['torah'][0],
        end_ref=portion['torah'][1],
        result_column_name='torah_ref'
    )

    # Find Talmud citations to Haftarah
    haftarah_talmud = pd.DataFrame(columns=['talmud_location', 'haftarah_ref'])
    for h in portion['haftarah']:
        haftarah_book = extract_book_name(h[0])
        res = find_tanakh_citations_in_range(
            talmud_links,
            book_prefixes=haftarah_book,
            start_ref=h[0],
            end_ref=h[1],
            result_column_name='haftarah_ref'
        )
        haftarah_talmud = pd.concat([haftarah_talmud, res], ignore_index=True)

    # Find Talmud co-citations (within 1 daf)
    talmud_evidence = find_proximity_matches(
        torah_talmud, haftarah_talmud, max_daf_distance=1
    )

    # Find Midrash citations to Torah portion
    torah_midrash = find_tanakh_citations_in_range(
        midrash_links.rename(columns={'midrash_ref': 'talmud_ref'}),
        book_prefixes=torah_book,
        start_ref=portion['torah'][0],
        end_ref=portion['torah'][1],
        result_column_name='torah_ref'
    )

    # Find Midrash citations to Haftarah
    haftarah_midrash = pd.DataFrame(columns=['talmud_location', 'haftarah_ref'])
    for h in portion['haftarah']:
        haftarah_book = extract_book_name(h[0])
        res = find_tanakh_citations_in_range(
            midrash_links.rename(columns={'midrash_ref': 'talmud_ref'}),
            book_prefixes=haftarah_book,
            start_ref=h[0],
            end_ref=h[1],
            result_column_name='haftarah_ref'
        )
        haftarah_midrash = pd.concat([haftarah_midrash, res], ignore_index=True)

    # Find Midrash co-citations (same chapter, with section-level filtering)
    midrash_evidence = find_proximity_matches(
        torah_midrash, haftarah_midrash, max_daf_distance=0
    )

    return {
        'name': portion_name,
        'torah_range': f"{portion['torah'][0]} - {portion['torah'][1]}",
        'haftarah_range': " and ".join([f"{h[0]} - {h[1]}" for h in portion['haftarah']]),
        'talmud': {
            'torah_citations': len(torah_talmud),
            'haftarah_citations': len(haftarah_talmud),
            'cocitations': len(talmud_evidence),
            'evidence': talmud_evidence
        },
        'midrash': {
            'torah_citations': len(torah_midrash),
            'haftarah_citations': len(haftarah_midrash),
            'cocitations': len(midrash_evidence),
            'evidence': midrash_evidence
        },
        'total_cocitations': len(talmud_evidence) + len(midrash_evidence)
    }


def analyze_portion_with_baseline(portion, all_portions, talmud_links, midrash_links):
    """
    Analyze a portion against ALL haftarahs to establish baseline.

    Args:
        portion: The portion to analyze (with its Torah range)
        all_portions: List of all portions (to get all haftarahs)
        talmud_links: Prepared Talmud citation links
        midrash_links: Prepared Midrash citation links

    Returns:
        Dict with baseline analysis including ranked haftarahs
    """
    portion_name = portion['name']
    torah_book = extract_book_name(portion['torah'][0])

    # Find Torah citations ONCE (same for all haftarahs)
    torah_talmud = find_tanakh_citations_in_range(
        talmud_links,
        book_prefixes=torah_book,
        start_ref=portion['torah'][0],
        end_ref=portion['torah'][1],
        result_column_name='torah_ref'
    )

    torah_midrash = find_tanakh_citations_in_range(
        midrash_links.rename(columns={'midrash_ref': 'talmud_ref'}),
        book_prefixes=torah_book,
        start_ref=portion['torah'][0],
        end_ref=portion['torah'][1],
        result_column_name='torah_ref'
    )

    # Test against ALL haftarahs
    haftarah_results = []

    for other_portion in all_portions:
        # Find citations to this haftarah
        haftarah_talmud = pd.DataFrame(columns=['talmud_location', 'haftarah_ref'])
        haftarah_midrash = pd.DataFrame(columns=['talmud_location', 'haftarah_ref'])

        for h in other_portion['haftarah']:
            haftarah_book = extract_book_name(h[0])

            # Talmud
            res_talmud = find_tanakh_citations_in_range(
                talmud_links,
                book_prefixes=haftarah_book,
                start_ref=h[0],
                end_ref=h[1],
                result_column_name='haftarah_ref'
            )
            haftarah_talmud = pd.concat([haftarah_talmud, res_talmud], ignore_index=True)

            # Midrash
            res_midrash = find_tanakh_citations_in_range(
                midrash_links.rename(columns={'midrash_ref': 'talmud_ref'}),
                book_prefixes=haftarah_book,
                start_ref=h[0],
                end_ref=h[1],
                result_column_name='haftarah_ref'
            )
            haftarah_midrash = pd.concat([haftarah_midrash, res_midrash], ignore_index=True)

        # Find co-citations
        talmud_evidence = find_proximity_matches(
            torah_talmud, haftarah_talmud, max_daf_distance=1
        )

        midrash_evidence = find_proximity_matches(
            torah_midrash, haftarah_midrash, max_daf_distance=0
        )

        total_cocitations = len(talmud_evidence) + len(midrash_evidence)

        haftarah_results.append({
            'portion_name': other_portion['name'],
            'haftarah_range': " and ".join([f"{h[0]} - {h[1]}" for h in other_portion['haftarah']]),
            'is_actual': other_portion['name'] == portion_name,
            'talmud_cocitations': len(talmud_evidence),
            'midrash_cocitations': len(midrash_evidence),
            'total_cocitations': total_cocitations,
            'haftarah_total_citations': len(haftarah_talmud) + len(haftarah_midrash)
        })

    # Sort by total co-citations (descending)
    haftarah_results.sort(key=lambda x: x['total_cocitations'], reverse=True)

    # Calculate baseline (mean of all except the actual one)
    other_cocitations = [r['total_cocitations'] for r in haftarah_results if not r['is_actual']]
    baseline_mean = sum(other_cocitations) / len(other_cocitations) if other_cocitations else 0
    baseline_std = pd.Series(other_cocitations).std() if other_cocitations else 0

    # Find actual haftarah's rank and score
    actual_result = next((r for r in haftarah_results if r['is_actual']), None)
    actual_rank = next((i+1 for i, r in enumerate(haftarah_results) if r['is_actual']), None)

    actual_score = actual_result['total_cocitations'] if actual_result else 0
    enrichment = actual_score / baseline_mean if baseline_mean > 0 else 0

    return {
        'name': portion_name,
        'torah_range': f"{portion['torah'][0]} - {portion['torah'][1]}",
        'torah_citations': len(torah_talmud) + len(torah_midrash),
        'actual_haftarah': portion['haftarah'],
        'actual_score': actual_score,
        'actual_rank': actual_rank,
        'baseline_mean': baseline_mean,
        'baseline_std': baseline_std,
        'enrichment': enrichment,
        'all_haftarahs': haftarah_results
    }


def extract_location_suffix(full_location, tractate_name):
    """Extract the daf/chapter reference from full location.
    E.g., 'Bava Batra 16b:10' -> '16b:10'
    """
    prefix = tractate_name + " "
    if full_location.startswith(prefix):
        return full_location[len(prefix):]
    return full_location


def format_citations_with_locations(subset, ref_column, location_column):
    """Build a dict mapping citations to their locations."""
    import re

    citation_locations = {}
    for _, row in subset.iterrows():
        citation = row[ref_column]
        location = row[location_column]
        tractate = row['tractate']

        # Extract just the daf/chapter part
        loc_suffix = extract_location_suffix(location, tractate)

        if citation not in citation_locations:
            citation_locations[citation] = []
        if loc_suffix not in citation_locations[citation]:
            citation_locations[citation].append(loc_suffix)

    # Sort citations by their first location
    def sort_key(item):
        citation, locations = item
        # Extract numeric part from first location for sorting
        first_loc = locations[0]
        match = re.match(r'(\d+)', first_loc)
        if match:
            return int(match.group(1))
        return 0

    sorted_items = sorted(citation_locations.items(), key=sort_key)

    # Format as "citation (loc1, loc2, ...)"
    return [f"{citation} ({', '.join(locs)})" for citation, locs in sorted_items]


def print_results(results):
    """Print analysis results in a readable format with detailed evidence."""
    print("=" * 70)
    print(f"ANALYSIS: {results['name']}")
    print("=" * 70)
    print(f"\nTorah: {results['torah_range']}")
    print(f"Haftarah: {results['haftarah_range']}")

    total = results['total_cocitations']

    print("\n" + "=" * 70)
    print("COMBINED RESULTS")
    print("=" * 70)
    if total > 0:
        print(f"  ✓ Found {total} total co-citations!")
        print(f"    Talmud: {results['talmud']['cocitations']}")
        print(f"    Midrash: {results['midrash']['cocitations']}")
    else:
        print("  ❌ No evidence found")

    if total > 0:
        print("\n" + "=" * 70)
        print("DETAILED EVIDENCE")
        print("=" * 70)

        # Display Talmud evidence
        if len(results['talmud']['evidence']) > 0:
            print("\nTALMUD EVIDENCE:")
            print("=" * 70)
            for tractate in results['talmud']['evidence']['tractate'].unique():
                subset = results['talmud']['evidence'][results['talmud']['evidence']['tractate'] == tractate]
                dafs = sorted(subset['daf_torah'].unique().tolist() + subset['daf_haftarah'].unique().tolist())
                daf_range = f"{int(min(dafs))}-{int(max(dafs))}" if len(dafs) > 1 else str(int(dafs[0]))

                print(f"\n{tractate} {daf_range}:")

                # Create Sefaria verification link
                first_location = subset.iloc[0]['talmud_location_torah']
                url = f"https://www.sefaria.org/{first_location.replace(' ', '_')}"
                print(f"  Verify: {url}")

                # Format citations with their specific locations
                torah_formatted = format_citations_with_locations(subset, 'torah_ref', 'talmud_location_torah')
                haftarah_formatted = format_citations_with_locations(subset, 'haftarah_ref', 'talmud_location_haftarah')

                print(f"  Torah: {', '.join(torah_formatted)}")
                print(f"  Haftarah: {', '.join(haftarah_formatted)}")

        # Display Midrash evidence
        if len(results['midrash']['evidence']) > 0:
            print("\n\nMIDRASH EVIDENCE:")
            print("=" * 70)
            for text in results['midrash']['evidence']['tractate'].unique():
                subset = results['midrash']['evidence'][results['midrash']['evidence']['tractate'] == text]
                chapters = sorted(subset['daf_torah'].unique().tolist() + subset['daf_haftarah'].unique().tolist())
                chapter_range = f"{int(min(chapters))}-{int(max(chapters))}" if len(chapters) > 1 else str(int(chapters[0]))

                print(f"\n{text} {chapter_range}:")

                # Create Sefaria verification link
                first_location = subset.iloc[0]['talmud_location_torah']
                url = f"https://www.sefaria.org/{first_location.replace(' ', '_').replace(',', '%2C')}"
                print(f"  Verify: {url}")

                # Format citations with their specific locations
                torah_formatted = format_citations_with_locations(subset, 'torah_ref', 'talmud_location_torah')
                haftarah_formatted = format_citations_with_locations(subset, 'haftarah_ref', 'talmud_location_haftarah')

                print(f"  Torah: {', '.join(torah_formatted)}")
                print(f"  Haftarah: {', '.join(haftarah_formatted)}")

    print()


def print_baseline_results(results):
    """Print baseline analysis results (Output #2: Top Competitors)."""
    print("=" * 70)
    print(f"BASELINE ANALYSIS: {results['name']}")
    print("=" * 70)
    print(f"\nTorah: {results['torah_range']}")
    print(f"Torah citations in corpus: {results['torah_citations']}")

    # Show actual haftarah info
    actual_haftarah_display = " and ".join([f"{h[0]} - {h[1]}" for h in results['actual_haftarah']])
    print(f"\nExpected Haftarah: {actual_haftarah_display}")
    print(f"Actual rank: #{results['actual_rank']}/54")
    print(f"Actual score: {results['actual_score']} co-citations")
    print(f"Baseline (mean of others): {results['baseline_mean']:.1f} (±{results['baseline_std']:.1f} std dev)")
    if results['enrichment'] > 0:
        print(f"Enrichment: {results['enrichment']:.1f}x above baseline")
    else:
        print(f"Enrichment: N/A (baseline is 0)")

    print("\n" + "=" * 70)
    print("TOP HAFTARAHS CITED NEAR THIS TORAH PORTION:")
    print("=" * 70)

    # Show top 10 (or all if actual isn't in top 10)
    top_n = 10
    if results['actual_rank'] and results['actual_rank'] > top_n:
        top_n = results['actual_rank']

    for i, haftarah in enumerate(results['all_haftarahs'][:top_n], 1):
        marker = "⭐ " if haftarah['is_actual'] else "   "
        status = "[ACTUAL]" if haftarah['is_actual'] else ""

        print(f"\n{marker}{i}. {haftarah['portion_name']}: {haftarah['total_cocitations']} co-citations {status}")
        print(f"     Range: {haftarah['haftarah_range']}")
        print(f"     Haftarah citations in corpus: {haftarah['haftarah_total_citations']}")
        print(f"     (Talmud: {haftarah['talmud_cocitations']}, Midrash: {haftarah['midrash_cocitations']})")

    print()


def print_baseline_table(all_results):
    """Print baseline comparison table (Output #3: Comparison Table)."""
    print("\n" + "=" * 120)
    print("BASELINE COMPARISON: All Portions")
    print("=" * 120)
    print(f"{'Portion':<18} {'Torah':<8} {'Haft':<8} {'Actual':<8} {'Baseline':<10} {'Enrich':<8} {'Rank':<10} {'Top Competitor':<30}")
    print("-" * 120)

    for result in all_results:
        # Find top competitor (that's not the actual)
        top_competitor = next((h for h in result['all_haftarahs'] if not h['is_actual']), None)
        if top_competitor:
            competitor_display = f"{top_competitor['portion_name']} ({top_competitor['total_cocitations']})"
        else:
            competitor_display = "N/A"

        enrichment_display = f"{result['enrichment']:.1f}x" if result['enrichment'] > 0 else "N/A"
        rank_display = f"#{result['actual_rank']}/54" if result['actual_rank'] else "N/A"

        print(f"{result['name']:<18} "
              f"{result['torah_citations']:<8} "
              f"{result['all_haftarahs'][0]['haftarah_total_citations'] if result['all_haftarahs'] else 0:<8} "
              f"{result['actual_score']:<8} "
              f"{result['baseline_mean']:<10.1f} "
              f"{enrichment_display:<8} "
              f"{rank_display:<10} "
              f"{competitor_display:<30}")

    print()


def print_summary_table(all_results):
    """Print a summary table of all portions."""
    print("\n" + "=" * 100)
    print("SUMMARY: All Portions")
    print("=" * 100)
    print(f"{'Portion':<20} {'Talmud':<10} {'Midrash':<10} {'Total':<10} {'Torah Cites':<12} {'Haftarah Cites'}")
    print("-" * 100)

    for result in all_results:
        print(f"{result['name']:<20} "
              f"{result['talmud']['cocitations']:<10} "
              f"{result['midrash']['cocitations']:<10} "
              f"{result['total_cocitations']:<10} "
              f"{result['talmud']['torah_citations'] + result['midrash']['torah_citations']:<12} "
              f"{result['talmud']['haftarah_citations'] + result['midrash']['haftarah_citations']}")

    # Totals
    total_talmud = sum(r['talmud']['cocitations'] for r in all_results)
    total_midrash = sum(r['midrash']['cocitations'] for r in all_results)
    total_all = sum(r['total_cocitations'] for r in all_results)

    print("-" * 100)
    print(f"{'TOTAL':<20} {total_talmud:<10} {total_midrash:<10} {total_all:<10}")
    print()


def main():
    parser = argparse.ArgumentParser(
        description='Analyze Torah-Haftarah co-citations in Talmud and Midrash',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s "Chayei Sarah"              Analyze by portion name (shows detailed evidence)
  %(prog)s --index 4                   Analyze by index (0-based)
  %(prog)s --all                       Analyze all portions (summary table only)
  %(prog)s "Bereishit" --baseline      Show baseline comparison (all haftarahs vs this Torah)
  %(prog)s --all --baseline            Baseline comparison table for all portions
        """
    )

    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('portion_name', nargs='?', help='Name of the portion (e.g., "Chayei Sarah")')
    group.add_argument('--index', type=int, help='Index of the portion (0-based)')
    group.add_argument('--all', action='store_true', help='Analyze all portions (shows summary table only)')

    parser.add_argument('--baseline', action='store_true', help='Compare against all haftarahs to establish baseline')

    args = parser.parse_args()

    # Load portions data
    with open('data/haftorah_table.json', 'r') as f:
        portions = json.load(f)

    # Load Sefaria data (once for efficiency)
    links_df = load_sefaria_data()
    talmud_links = prepare_talmud_links(links_df)
    midrash_links = prepare_midrash_links(links_df)

    if args.all:
        # Analyze all portions
        all_results = []
        for i, portion in enumerate(portions):
            print(f"Analyzing {i+1}/{len(portions)}: {portion['name']}...", file=sys.stderr)
            if args.baseline:
                results = analyze_portion_with_baseline(portion, portions, talmud_links, midrash_links)
            else:
                results = analyze_portion(portion, talmud_links, midrash_links)
            all_results.append(results)

        if args.baseline:
            print_baseline_table(all_results)
        else:
            print_summary_table(all_results)

    else:
        # Analyze single portion
        if args.index is not None:
            if args.index < 0 or args.index >= len(portions):
                print(f"Error: Index {args.index} out of range (0-{len(portions)-1})", file=sys.stderr)
                sys.exit(1)
            portion = portions[args.index]
        else:
            # Find by name
            portion = None
            for p in portions:
                if p['name'].lower() == args.portion_name.lower():
                    portion = p
                    break

            if portion is None:
                print(f"Error: Portion '{args.portion_name}' not found", file=sys.stderr)
                print("\nAvailable portions:", file=sys.stderr)
                for i, p in enumerate(portions):
                    print(f"  {i}: {p['name']}", file=sys.stderr)
                sys.exit(1)

        if args.baseline:
            results = analyze_portion_with_baseline(portion, portions, talmud_links, midrash_links)
            print_baseline_results(results)
        else:
            results = analyze_portion(portion, talmud_links, midrash_links)
            print_results(results)


if __name__ == '__main__':
    main()
