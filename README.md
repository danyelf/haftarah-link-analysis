# Haftarah Citation Proximity Analysis

Estimating the age of Torah-Haftarah portion connections by analyzing citation proximity in pre-medieval rabbinic literature.

## Research Question

Can we find evidence that Torah portions and their Haftarah readings were already connected in early rabbinic texts (Talmud, Midrash) by looking for places where commentaries cite both passages in close proximity?

## Quick Start

1. **Install dependencies:**
   ```bash
   python3 -m venv venv
   venv/bin/pip install -r requirements.txt
   ```

2. **Download data:**
   ```bash
   venv/bin/python scripts/download_data.py
   ```
   This downloads ~3.8M citation links from the official [Sefaria-Export](https://github.com/Sefaria/Sefaria-Export) repository.

3. **Run analysis:**
   ```bash
   venv/bin/jupyter notebook notebooks/chayei_sarah_analysis.ipynb
   ```
   Or execute non-interactively:
   ```bash
   venv/bin/jupyter nbconvert --to notebook --execute notebooks/chayei_sarah_analysis.ipynb
   ```

## Current Status

**Prototype:** Analysis for Chayei Sarah portion using Bavli citations

**Data Source:** Sefaria links dataset (~3.8M links across 13 CSV files)

**Method:**
1. Load all Sefaria citation links
2. Filter for Talmud ↔ Tanakh (Bible) connections - includes both Bavli (Babylonian Talmud) and Yerushalmi (Jerusalem Talmud), excluding commentaries
3. Find Talmud passages citing Torah portion (Genesis 23:1-25:18)
4. Check for nearby citations to Haftarah (I Kings 1:1-31) using proximity rules (same/adjacent daf for Bavli, same chapter for Yerushalmi)
5. Report evidence of co-citation proximity

## Project Structure

```
.
├── data/                  # Data files (gitignored)
│   ├── links0.csv         # Downloaded from Sefaria-Export
│   ├── links1.csv
│   └── ...
├── docs/plans/            # Design and planning documents
│   ├── 2025-10-31-haftarah-citation-proximity-design.md
│   └── 2025-10-31-haftarah-prototype.md
├── notebooks/             # Jupyter analysis notebooks
│   └── chayei_sarah_analysis.ipynb
├── scripts/               # Data download and utilities
│   └── download_data.py
├── src/                   # Helper functions and modules
│   └── ref_parser.py      # Biblical reference parsing utilities
├── tests/                 # Tests for helper functions
│   └── test_ref_parser.py
├── requirements.txt       # Python dependencies
└── README.md              # This file
```

## Key Components

### Reference Parser (`src/ref_parser.py`)
- `parse_ref()` - Parse Biblical references (e.g., "Genesis 23:4")
- `is_in_range()` - Check if reference falls within a portion
- `parse_talmud_ref()` - Parse Talmud references (e.g., "Bava Batra 58a")
- `get_nearby_talmud_refs()` - Find nearby Talmud locations (same daf)

### Analysis Notebook
- Loads ~3.8M citation links from Sefaria
- Filters for Bavli ↔ Tanakh connections
- Implements proximity search algorithm
- Generates results with clickable Sefaria links

## Running Tests

```bash
venv/bin/pytest tests/ -v
```

All helper functions have test coverage following TDD methodology.

## Next Steps

- [ ] Expand to all Torah portions
- [ ] Add Yerushalmi (Jerusalem Talmud)
- [ ] Add Midrash Rabbah
- [ ] Refine proximity detection (sugya vs. daf)
- [ ] Add evidence strength scoring
- [ ] Statistical analysis of findings

## Methodology Notes

**Proximity Definition:**
- Bavli: within 1 daf (same or adjacent pages, e.g., 92b and 93a)
- Yerushalmi: same chapter (chapter:verse format)

This is a broad proximity metric. Future refinements could use:
- Same sugya (discussion unit)
- Within N lines
- Semantic proximity using NLP

**Expected Results:** Low hit counts are meaningful data. Finding 0-2 co-citations is valuable evidence about when Torah-Haftarah connections were established.

**Data Completeness:** Sefaria's link dataset represents explicit citations and cross-references, not implicit connections or thematic parallels.

## References

- Design document: `docs/plans/2025-10-31-haftarah-citation-proximity-design.md`
- Implementation plan: `docs/plans/2025-10-31-haftarah-prototype.md`
- Sefaria dataset: https://github.com/Sefaria/Sefaria-Export
- Haftarah listings: https://mechon-mamre.org/jewfaq/readings.htm

## License

This is a research project. Data sourced from Sefaria is used under their terms of service.

## Contributing

This is a personal research project. If you'd like to extend the analysis, feel free to fork and experiment!
