# Haftarah Citation Proximity Analysis

Investigating the antiquity of Torah-Haftarah portion connections by analyzing co-citation patterns in classical rabbinic literature (Talmud and Midrash).

## Research Question

**Can we find evidence that Torah-Haftarah connections were known in early rabbinic texts?**

Method: Search for places where rabbinic sources cite both a Torah portion and its corresponding Haftarah in close proximity, suggesting awareness of the connection.

## Quick Start

### Installation

```bash
# Create virtual environment and install dependencies
python3 -m venv venv
venv/bin/pip install -r requirements.txt

# Download Sefaria citation database (~3.8M links)
venv/bin/python scripts/download_data.py
```

### Basic Usage

```bash
# Analyze a single portion
python scripts/analyze_portion.py "Bereishit"
python scripts/analyze_portion.py "Chayei Sarah"

# Analyze by index (0-based)
python scripts/analyze_portion.py --index 0

# Analyze all portions (summary table)
python scripts/analyze_portion.py --all
```

### Baseline Analysis

Compare each portion against ALL 54 haftarahs to determine if the connection is significant:

```bash
# Single portion baseline
python scripts/analyze_portion.py "Bereishit" --baseline

# All portions baseline table
python scripts/analyze_portion.py --all --baseline
```

## Features

### Current Implementation

- ✅ **All 54 Torah portions** - Complete yearly cycle
- ✅ **Talmud support** - Bavli (1-daf proximity) and Yerushalmi (same chapter)
- ✅ **Midrash support** - Early midrashim (pre-10th century)
- ✅ **Section-level matching** - Midrash Rabbah, Tanchuma use exact section matching
- ✅ **Baseline analysis** - Compare actual vs all haftarahs
- ✅ **Sefaria integration** - Clickable verification links
- ✅ **Citation locations** - Shows specific daf/chapter for each citation

### Text Corpus

**Talmud:**

- Babylonian Talmud (Bavli) - 36 tractates
- Jerusalem Talmud (Yerushalmi)

**Midrash (early sources only, pre-10th century):**

- Midrash Rabbah (10 texts)
- Tannaitic Midrashim (Mekhilta, Sifra, Sifrei)
- Pirkei DeRabbi Eliezer
- Pesikta DeRav Kahana, Pesikta Rabbati
- Aggadat Bereshit
- Tanna DeBei Eliyahu Rabbah
- Seder Olam Rabbah

**Excluded:** Late medieval compilations (Yalkut Shimoni, Midrash Lekach Tov, etc.)

## Methodology

### Proximity Rules

**Talmud:**

- Bavli: Within 1 daf (same or adjacent pages)
- Yerushalmi: Same chapter

**Midrash:**

- Self-contained texts (Rabbah, Tanchuma): Exact same section (e.g., both in 53:2)
- Continuous texts (Pirkei DeRabbi Eliezer): Same chapter (e.g., 52:3 and 52:6 match)

### Baseline Analysis

For each Torah portion, test against all 54 haftarahs to determine:

- **Rank**: Where does the actual haftarah rank? (#1 is strongest)
- **Baseline**: Mean co-citations for other 53 haftarahs
- **Enrichment**: Actual / Baseline ratio
- **Top Competitors**: Which other haftarahs appear near this Torah?

Example (Bereishit):

- Actual haftarah (Isaiah 42-43): **#1/54** with 130 co-citations
- Baseline: 41.5 ± 32.9
- Enrichment: **3.1x above baseline**

## Results Summary

**Across all 54 portions:**

- **1,952 total co-citations** found
- Talmud: 756 (38.7%)
- Midrash: 1,196 (61.3%)

**Strongest evidence:**

- Beshalach: 253 co-citations
- Nasso: 203
- Emor: 134
- Bereishit: 130

**No evidence found:**

- Miketz, Vayigash, Vayaqhel, Metzora, Mattot

## Project Structure

```
.
├── data/
│   ├── haftorah_table.json     # Torah portion definitions
│   ├── links*.csv              # Sefaria citation links (gitignored)
│
├── src/
│   ├── ref_parser.py           # Reference parsing (Tanakh, Talmud, Midrash)
│   ├── text_filters.py         # Text classification and filtering
│   ├── citation_analysis.py    # Find citations within ranges
│   └── proximity_search.py     # Co-citation proximity matching
│
├── scripts/
│   ├── analyze_portion.py      # Main CLI analysis tool
│   └── download_data.py        # Download Sefaria dataset
│
├── notebooks/
│   └── chayei_sarah_analysis.ipynb  # Example analysis notebook
│
├── tests/
│   └── test_ref_parser.py      # Unit tests
│
└── docs/plans/                 # Design documents
```

## Example Output

```
ANALYSIS: Bereishit
======================================================================

Torah: Genesis 1:1 - Genesis 6:8
Haftarah: Isaiah 42:5 - Isaiah 43:10

COMBINED RESULTS
======================================================================
  ✓ Found 130 total co-citations!
    Talmud: 26
    Midrash: 104

DETAILED EVIDENCE
======================================================================

TALMUD EVIDENCE:
======================================================================

Chagigah 12-12:
  Verify: https://www.sefaria.org/Chagigah_12a:7
  Torah: Genesis 1:1 (12a:7, 12a:8), Genesis 1:2 (12a:8, 12a:9)
  Haftarah: Isaiah 42:5 (12a:7)

...
```

## Running Tests

```bash
venv/bin/pytest tests/ -v
```

## Data Source

- **Sefaria Links Dataset**: ~3.8M citation links
- Source: https://github.com/Sefaria/Sefaria-Export
- Coverage: Explicit citations and cross-references in rabbinic literature
- Haftarah list: adapted from http://mechon-mamre.org/jewfaq/readings.htm

## Interpretation Notes

**Low counts are meaningful:** Finding 0-2 co-citations is valuable negative evidence suggesting the connection may be later.

**Citation density matters:** Some texts (Isaiah) are cited far more than others (Obadiah). Baseline analysis controls for this.

**Explicit vs implicit:** Sefaria captures explicit citations, not thematic parallels or allusions.

**Proximity limitations:** "Same daf" is broad. Future work could analyze by sugya (discussion unit) or use NLP for semantic proximity.

## References

- Design: `docs/plans/2025-10-31-haftarah-citation-proximity-design.md`
- Prototype plan: `docs/plans/2025-10-31-haftarah-prototype.md`
- Sefaria dataset: https://github.com/Sefaria/Sefaria-Export

## License

Research project. Sefaria data used under their terms of service.
