# Haftarah Citation Proximity Analysis - Prototype Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Build working prototype that analyzes citation proximity for Chayei Sarah Torah portion in Bavli, using Sefaria links data.

**Architecture:** Jupyter notebook for interactive exploration, Pandas for in-memory data manipulation, helper functions in separate module for testability.

**Tech Stack:** Python 3.x, Pandas, Jupyter Notebook, pytest (for helper function tests)

---

## Task 1: Project Setup

**Files:**
- Create: `requirements.txt`
- Create: `.gitignore`
- Create: `notebooks/` (directory)
- Create: `src/` (directory)
- Create: `tests/` (directory)
- Create: `data/` (directory)

**Step 1: Create requirements.txt**

Create `requirements.txt`:
```txt
pandas>=2.0.0
jupyter>=1.0.0
pytest>=7.0.0
requests>=2.28.0
```

**Step 2: Create .gitignore**

Create `.gitignore`:
```
# Python
__pycache__/
*.py[cod]
*$py.class
.pytest_cache/
.ipynb_checkpoints/

# Data files
data/*.csv
data/*.json
!data/.gitkeep

# Virtual environment
venv/
env/
```

**Step 3: Create directory structure**

Run:
```bash
mkdir -p notebooks src tests data
touch data/.gitkeep
```

**Step 4: Commit**

```bash
git add requirements.txt .gitignore data/.gitkeep
git commit -m "feat: add project structure and dependencies"
```

---

## Task 2: Download Sefaria Links Data

**Files:**
- Create: `scripts/download_data.py`

**Step 1: Create download script**

Create `scripts/download_data.py`:
```python
#!/usr/bin/env python3
"""Download Sefaria links dataset from HuggingFace."""
import requests
import json
from pathlib import Path

def download_sefaria_links():
    """Download the Sefaria links dataset."""
    url = "https://huggingface.co/datasets/Sefaria/links/resolve/main/links.json"
    output_path = Path("data/sefaria_links.json")

    print(f"Downloading Sefaria links from {url}")
    print("This may take a few minutes...")

    response = requests.get(url, stream=True)
    response.raise_for_status()

    with open(output_path, 'wb') as f:
        for chunk in response.iter_content(chunk_size=8192):
            f.write(chunk)

    print(f"Downloaded to {output_path}")

    # Quick validation
    with open(output_path, 'r') as f:
        first_line = f.readline()
        data = json.loads(first_line)
        print(f"Sample record: {data}")

if __name__ == "__main__":
    download_sefaria_links()
```

**Step 2: Make script executable and run**

Run:
```bash
chmod +x scripts/download_data.py
mkdir -p scripts
python scripts/download_data.py
```

Expected: Downloads data file, prints sample record with fields like "refs", "anchorRef", etc.

**Step 3: Commit**

```bash
git add scripts/download_data.py
git commit -m "feat: add script to download Sefaria links data"
```

---

## Task 3: Reference Parsing Helper Functions

**Files:**
- Create: `src/ref_parser.py`
- Create: `tests/test_ref_parser.py`

**Step 1: Write failing test for parsing Torah refs**

Create `tests/test_ref_parser.py`:
```python
import pytest
from src.ref_parser import parse_ref, is_in_range

def test_parse_single_verse():
    """Test parsing a single verse reference."""
    result = parse_ref("Genesis 23:4")
    assert result == {"book": "Genesis", "chapter": 23, "verse": 4}

def test_parse_range():
    """Test parsing a verse range."""
    result = parse_ref("Genesis 23:1-18")
    assert result == {
        "book": "Genesis",
        "start_chapter": 23,
        "start_verse": 1,
        "end_chapter": 23,
        "end_verse": 18
    }
```

**Step 2: Run test to verify it fails**

Run:
```bash
pytest tests/test_ref_parser.py -v
```

Expected: FAIL with "No module named 'src.ref_parser'"

**Step 3: Write minimal implementation**

Create `src/ref_parser.py`:
```python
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
```

**Step 4: Run tests to verify they pass**

Run:
```bash
pytest tests/test_ref_parser.py -v
```

Expected: PASS (2 tests)

**Step 5: Add more tests for edge cases**

Add to `tests/test_ref_parser.py`:
```python
def test_is_in_range_true():
    """Test that a verse is correctly identified as in range."""
    assert is_in_range("Genesis 23:4", "Genesis 23:1", "Genesis 25:18") == True

def test_is_in_range_false():
    """Test that a verse outside range is correctly identified."""
    assert is_in_range("Genesis 26:1", "Genesis 23:1", "Genesis 25:18") == False

def test_is_in_range_different_book():
    """Test that different book returns False."""
    assert is_in_range("Exodus 1:1", "Genesis 23:1", "Genesis 25:18") == False
```

**Step 6: Run expanded tests**

Run:
```bash
pytest tests/test_ref_parser.py -v
```

Expected: PASS (5 tests)

**Step 7: Commit**

```bash
git add src/ref_parser.py tests/test_ref_parser.py
git commit -m "feat: add reference parsing and range checking utilities"
```

---

## Task 4: Talmud Reference Helper Functions

**Files:**
- Modify: `src/ref_parser.py`
- Modify: `tests/test_ref_parser.py`

**Step 1: Write failing test for Talmud proximity**

Add to `tests/test_ref_parser.py`:
```python
def test_get_nearby_talmud_refs_same_daf():
    """Test getting nearby refs for same daf (page)."""
    from src.ref_parser import get_nearby_talmud_refs

    result = get_nearby_talmud_refs("Bava Batra 58a")
    assert "Bava Batra 58a" in result
    assert "Bava Batra 58b" in result
    assert len(result) == 2

def test_parse_talmud_ref():
    """Test parsing Talmud references."""
    from src.ref_parser import parse_talmud_ref

    result = parse_talmud_ref("Bava Batra 58a")
    assert result == {"tractate": "Bava Batra", "daf": 58, "amud": "a"}
```

**Step 2: Run test to verify it fails**

Run:
```bash
pytest tests/test_ref_parser.py::test_get_nearby_talmud_refs_same_daf -v
```

Expected: FAIL with "cannot import name 'get_nearby_talmud_refs'"

**Step 3: Implement Talmud reference functions**

Add to `src/ref_parser.py`:
```python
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
```

**Step 4: Run tests to verify they pass**

Run:
```bash
pytest tests/test_ref_parser.py -v
```

Expected: PASS (7 tests)

**Step 5: Commit**

```bash
git add src/ref_parser.py tests/test_ref_parser.py
git commit -m "feat: add Talmud reference parsing and proximity detection"
```

---

## Task 5: Create Initial Notebook Structure

**Files:**
- Create: `notebooks/chayei_sarah_analysis.ipynb`

**Step 1: Create notebook with initial cells**

Create `notebooks/chayei_sarah_analysis.ipynb`:
```json
{
 "cells": [
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "# Chayei Sarah - Citation Proximity Analysis\n",
    "\n",
    "**Goal:** Find evidence of Torah-Haftarah connection in Bavli\n",
    "\n",
    "**Torah Portion:** Genesis 23:1-25:18\n",
    "**Haftarah:** I Kings 1:1-31"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": null,
   "metadata": {},
   "outputs": [],
   "source": [
    "import pandas as pd\n",
    "import json\n",
    "import sys\n",
    "sys.path.append('..')\n",
    "from src.ref_parser import parse_ref, is_in_range, get_nearby_talmud_refs"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 1. Define the Portion"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": null,
   "metadata": {},
   "outputs": [],
   "source": [
    "portion = {\n",
    "    'name': 'Chayei Sarah',\n",
    "    'torah_start': 'Genesis 23:1',\n",
    "    'torah_end': 'Genesis 25:18',\n",
    "    'haftarah_start': 'I Kings 1:1',\n",
    "    'haftarah_end': 'I Kings 1:31'\n",
    "}\n",
    "print(f\"Analyzing: {portion['name']}\")\n",
    "print(f\"Torah: {portion['torah_start']} - {portion['torah_end']}\")\n",
    "print(f\"Haftarah: {portion['haftarah_start']} - {portion['haftarah_end']}\")"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 2. Load Sefaria Links Data"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": null,
   "metadata": {},
   "outputs": [],
   "source": [
    "# Note: Will be implemented in next step\n",
    "print(\"Data loading to be implemented\")"
   ]
  }
 ],
 "metadata": {
  "kernelspec": {
   "display_name": "Python 3",
   "language": "python",
   "name": "python3"
  },
  "language_info": {
   "name": "python",
   "version": "3.9.0"
  }
 },
 "nbformat": 4,
 "nbformat_minor": 4
}
```

**Step 2: Test notebook opens**

Run:
```bash
jupyter notebook notebooks/chayei_sarah_analysis.ipynb
```

Expected: Notebook opens in browser, first cells run without error

**Step 3: Commit**

```bash
git add notebooks/chayei_sarah_analysis.ipynb
git commit -m "feat: create initial analysis notebook structure"
```

---

## Task 6: Load and Explore Sefaria Data

**Files:**
- Modify: `notebooks/chayei_sarah_analysis.ipynb`

**Step 1: Add data loading cell**

Add cell to notebook after "Load Sefaria Links Data" section:
```python
# Load the links data
print("Loading Sefaria links...")
links_data = []
with open('../data/sefaria_links.json', 'r') as f:
    for line in f:
        links_data.append(json.loads(line))

print(f"Loaded {len(links_data)} links")
print(f"Sample link: {links_data[0]}")
```

**Step 2: Add cell to convert to DataFrame**

Add cell:
```python
# Convert to DataFrame for easier filtering
df = pd.DataFrame(links_data)
print(f"DataFrame shape: {df.shape}")
print(f"Columns: {df.columns.tolist()}")
df.head()
```

**Step 3: Add cell to explore data structure**

Add cell:
```python
# Understand the link structure
print("Sample refs field:")
if 'refs' in df.columns:
    print(df['refs'].iloc[0])
print("\nSample anchorRef field:")
if 'anchorRef' in df.columns:
    print(df['anchorRef'].iloc[0])
```

**Step 4: Run cells and verify**

Run all notebook cells.

Expected: Data loads, shows ~3.74M rows, displays sample link structure

**Step 5: Commit**

```bash
git add notebooks/chayei_sarah_analysis.ipynb
git commit -m "feat: add Sefaria data loading and exploration"
```

---

## Task 7: Filter for Bavli Links

**Files:**
- Modify: `notebooks/chayei_sarah_analysis.ipynb`

**Step 1: Add section for filtering**

Add markdown cell:
```markdown
## 3. Filter for Bavli Links to Torah/Prophets
```

**Step 2: Add filtering logic**

Add code cell:
```python
# Filter for Bavli sources
# Bavli tractates start with tractate names (e.g., "Bava Batra", "Sanhedrin")
# We need links where one ref is from Bavli and another is from Torah/Prophets

def is_bavli_ref(ref):
    """Check if reference is from Bavli."""
    bavli_tractates = [
        "Berakhot", "Shabbat", "Eruvin", "Pesachim", "Yoma", "Sukkah",
        "Beitzah", "Rosh Hashanah", "Taanit", "Megillah", "Moed Katan",
        "Chagigah", "Yevamot", "Ketubot", "Nedarim", "Nazir", "Sotah",
        "Gittin", "Kiddushin", "Bava Kamma", "Bava Metzia", "Bava Batra",
        "Sanhedrin", "Makkot", "Shevuot", "Avodah Zarah", "Horayot",
        "Zevachim", "Menachot", "Chullin", "Bekhorot", "Arakhin", "Temurah",
        "Keritot", "Meilah", "Niddah"
    ]
    return any(ref.startswith(tractate) for tractate in bavli_tractates)

def is_tanakh_ref(ref):
    """Check if reference is from Tanakh (Torah/Prophets)."""
    tanakh_books = [
        "Genesis", "Exodus", "Leviticus", "Numbers", "Deuteronomy",
        "Joshua", "Judges", "I Samuel", "II Samuel", "I Kings", "II Kings",
        "Isaiah", "Jeremiah", "Ezekiel", "Hosea", "Joel", "Amos",
        "Obadiah", "Jonah", "Micah", "Nahum", "Habakkuk", "Zephaniah",
        "Haggai", "Zechariah", "Malachi"
    ]
    return any(ref.startswith(book) for book in tanakh_books)

# Test the filters
test_bavli = "Bava Batra 58a"
test_tanakh = "Genesis 23:4"
print(f"Is '{test_bavli}' Bavli? {is_bavli_ref(test_bavli)}")
print(f"Is '{test_tanakh}' Tanakh? {is_tanakh_ref(test_tanakh)}")
```

**Step 3: Apply filter to data**

Add code cell:
```python
# Filter links where source is Bavli and target is Tanakh
# The structure might vary - explore first
print("Exploring link structure to understand how to filter...")

# Check if we need to look at 'refs' array or individual fields
if 'refs' in df.columns:
    sample_refs = df['refs'].iloc[:100]
    print("Sample refs structures:")
    for i, refs in enumerate(sample_refs[:5]):
        print(f"{i}: {refs}")
```

**Step 4: Run cells and examine output**

Run cells to understand data structure.

Expected: See structure of links, understand how to filter for Bavli→Tanakh links

**Step 5: Commit**

```bash
git add notebooks/chayei_sarah_analysis.ipynb
git commit -m "feat: add filtering logic for Bavli and Tanakh references"
```

---

## Task 8: Find Torah Portion Citations

**Files:**
- Modify: `notebooks/chayei_sarah_analysis.ipynb`

**Step 1: Add section for finding Torah citations**

Add markdown cell:
```markdown
## 4. Find Bavli Citations to Chayei Sarah
```

**Step 2: Add citation search logic**

Add code cell:
```python
# Find all Bavli links that cite verses in Chayei Sarah range
torah_citations = []

for idx, row in df.iterrows():
    # Check structure and extract refs
    # This will depend on actual data structure discovered in previous task
    # Placeholder logic:
    if 'refs' in row and isinstance(row['refs'], list):
        refs = row['refs']

        # Look for Bavli source and Genesis target
        bavli_ref = None
        genesis_ref = None

        for ref in refs:
            if is_bavli_ref(str(ref)):
                bavli_ref = ref
            elif is_tanakh_ref(str(ref)) and str(ref).startswith("Genesis"):
                genesis_ref = ref

        # If we have both, check if Genesis ref is in our portion
        if bavli_ref and genesis_ref:
            try:
                if is_in_range(genesis_ref, portion['torah_start'], portion['torah_end']):
                    torah_citations.append({
                        'bavli_location': bavli_ref,
                        'torah_ref': genesis_ref
                    })
            except ValueError:
                # Skip refs we can't parse
                pass

print(f"Found {len(torah_citations)} Bavli citations to Chayei Sarah")
torah_df = pd.DataFrame(torah_citations)
torah_df.head(20)
```

**Step 3: Add early termination check**

Add code cell:
```python
if len(torah_citations) == 0:
    print("⚠️  No Torah citations found in Bavli for Chayei Sarah")
    print("Analysis complete: No evidence to search for.")
else:
    print(f"✓ Found {len(torah_citations)} citations - proceeding to proximity search")
```

**Step 4: Run and verify**

Run cells.

Expected: Either finds citations (list of Bavli locations) or terminates with "no citations"

**Step 5: Commit**

```bash
git add notebooks/chayei_sarah_analysis.ipynb
git commit -m "feat: implement Torah portion citation search"
```

---

## Task 9: Search for Nearby Haftarah Citations

**Files:**
- Modify: `notebooks/chayei_sarah_analysis.ipynb`

**Step 1: Add section for proximity search**

Add markdown cell:
```markdown
## 5. Search for Nearby Haftarah Citations

For each Bavli location that cites Chayei Sarah, check if it also cites the Haftarah (I Kings 1:1-31) on the same daf.
```

**Step 2: Add proximity search logic**

Add code cell:
```python
# For each Torah citation location, look for nearby Haftarah citations
evidence = []

for citation in torah_citations:
    bavli_location = citation['bavli_location']
    torah_ref = citation['torah_ref']

    # Get nearby refs (same daf)
    try:
        nearby_refs = get_nearby_talmud_refs(bavli_location, proximity_type="same_daf")
    except ValueError:
        # Can't parse - skip
        continue

    # Search for links from nearby locations to Haftarah
    for nearby_ref in nearby_refs:
        for idx, row in df.iterrows():
            if 'refs' not in row:
                continue

            refs = row['refs']
            if not isinstance(refs, list):
                continue

            # Check if this link is from our nearby location
            has_nearby_bavli = any(str(ref) == nearby_ref for ref in refs)
            if not has_nearby_bavli:
                continue

            # Check if it links to our Haftarah
            for ref in refs:
                ref_str = str(ref)
                if ref_str.startswith("I Kings") or ref_str.startswith("1 Kings"):
                    try:
                        if is_in_range(ref_str, portion['haftarah_start'], portion['haftarah_end']):
                            evidence.append({
                                'bavli_location': bavli_location,
                                'torah_citation': torah_ref,
                                'haftarah_citation': ref_str,
                                'nearby_location': nearby_ref,
                                'proximity_score': 0.0 if nearby_ref == bavli_location else 0.5
                            })
                    except ValueError:
                        # Can't parse - skip
                        pass

print(f"Found {len(evidence)} instances of nearby Torah-Haftarah citations")
```

**Step 3: Add results display**

Add code cell:
```python
if len(evidence) == 0:
    print("No evidence found: Chayei Sarah and its Haftarah are not cited together in Bavli")
else:
    print(f"✓ Found {len(evidence)} co-citations!")
    evidence_df = pd.DataFrame(evidence)
    print(evidence_df)
```

**Step 4: Run and verify**

Run cells.

Expected: Either finds evidence (likely 0-2 instances) or reports none

**Step 5: Commit**

```bash
git add notebooks/chayei_sarah_analysis.ipynb
git commit -m "feat: implement proximity search for Haftarah citations"
```

---

## Task 10: Add Sefaria Links and Summary

**Files:**
- Modify: `notebooks/chayei_sarah_analysis.ipynb`

**Step 1: Add summary section**

Add markdown cell:
```markdown
## 6. Summary and Results
```

**Step 2: Add summary statistics**

Add code cell:
```python
print("="*60)
print("CHAYEI SARAH CITATION PROXIMITY ANALYSIS")
print("="*60)
print(f"\nTorah Portion: {portion['torah_start']} - {portion['torah_end']}")
print(f"Haftarah: {portion['haftarah_start']} - {portion['haftarah_end']}")
print(f"\nSource: Bavli (Babylonian Talmud)")
print(f"Proximity: Same daf (page)")
print(f"\nResults:")
print(f"  Total Bavli citations to Torah portion: {len(torah_citations)}")
print(f"  Citations with nearby Haftarah: {len(evidence)}")
if len(torah_citations) > 0:
    ratio = len(evidence) / len(torah_citations) * 100
    print(f"  Evidence ratio: {ratio:.1f}%")
print("\n" + "="*60)
```

**Step 3: Add Sefaria links**

Add code cell:
```python
# Generate clickable Sefaria links for manual verification
if len(evidence) > 0:
    print("\nEvidence locations (click to verify on Sefaria):\n")
    for i, ev in enumerate(evidence, 1):
        bavli_url = f"https://www.sefaria.org/{ev['bavli_location'].replace(' ', '_')}"
        print(f"{i}. {ev['bavli_location']}")
        print(f"   Torah: {ev['torah_citation']}")
        print(f"   Haftarah: {ev['haftarah_citation']}")
        print(f"   Verify: {bavli_url}")
        print()
```

**Step 4: Add interpretation notes**

Add markdown cell:
```markdown
## 7. Interpretation

**What does this tell us?**

- If evidence found: Suggests the Torah-Haftarah connection was known in the Bavli period (~500 CE)
- If no evidence: Connection likely established later, or not discussed in Bavli contexts
- Low hit count is expected and valuable data

**Next Steps:**
- Verify findings manually on Sefaria
- Expand to other portions
- Add other sources (Yerushalmi, Midrash Rabbah)
- Refine proximity (same sugya instead of same daf)
```

**Step 5: Run complete notebook**

Run all cells from top to bottom.

Expected: Complete analysis with summary and links

**Step 6: Commit**

```bash
git add notebooks/chayei_sarah_analysis.ipynb
git commit -m "feat: add summary statistics and Sefaria links"
```

---

## Task 11: Add README Documentation

**Files:**
- Create: `README.md`

**Step 1: Create README**

Create `README.md`:
```markdown
# Haftarah Citation Proximity Analysis

Estimating the age of Torah-Haftarah portion connections by analyzing citation proximity in pre-medieval rabbinic literature.

## Research Question

Can we find evidence that Torah portions and their Haftarah readings were already connected in early rabbinic texts (Talmud, Midrash) by looking for places where commentaries cite both passages in close proximity?

## Quick Start

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Download data:**
   ```bash
   python scripts/download_data.py
   ```

3. **Run analysis:**
   ```bash
   jupyter notebook notebooks/chayei_sarah_analysis.ipynb
   ```

## Current Status

**Prototype:** Analysis for Chayei Sarah portion using Bavli citations

**Data Source:** Sefaria links dataset (~3.74M links)

**Method:** Find Bavli passages citing Torah portion, check for nearby citations to Haftarah

## Project Structure

```
.
├── data/                  # Data files (gitignored)
├── docs/plans/            # Design and planning documents
├── notebooks/             # Jupyter analysis notebooks
├── scripts/               # Data download and utilities
├── src/                   # Helper functions and modules
└── tests/                 # Tests for helper functions
```

## Next Steps

- [ ] Expand to all Torah portions
- [ ] Add Yerushalmi (Jerusalem Talmud)
- [ ] Add Midrash Rabbah
- [ ] Refine proximity detection (sugya vs. daf)
- [ ] Add evidence strength scoring

## References

- Design document: `docs/plans/2025-10-31-haftarah-citation-proximity-design.md`
- Sefaria dataset: https://huggingface.co/datasets/Sefaria/links
- Haftarah listings: https://mechon-mamre.org/jewfaq/readings.htm
```

**Step 2: Commit**

```bash
git add README.md
git commit -m "docs: add README with project overview and quick start"
```

---

## Task 12: Run Full Test Suite and Verification

**Files:**
- None (verification step)

**Step 1: Run all tests**

Run:
```bash
pytest tests/ -v
```

Expected: All tests pass

**Step 2: Run notebook from clean state**

Run:
```bash
jupyter nbconvert --to notebook --execute notebooks/chayei_sarah_analysis.ipynb --output chayei_sarah_analysis_executed.ipynb
```

Expected: Notebook executes without errors, produces output

**Step 3: Review output**

Open executed notebook and verify:
- Data loads successfully
- Torah citations found (or explicitly states none found)
- Proximity search completes
- Summary displays correctly

**Step 4: Final commit**

```bash
git add -A
git commit -m "chore: verify prototype complete and functional"
```

---

## Completion Criteria

**Prototype is complete when:**
- ✓ All tests pass
- ✓ Data downloads successfully
- ✓ Notebook runs end-to-end without errors
- ✓ Results display with summary and Sefaria links
- ✓ Code is committed to git

**Success looks like:**
- Clear answer: "Found X citations, Y with nearby Haftarah" (even if X=0 or Y=0)
- Verifiable links to Sefaria for manual checking
- Foundation ready to extend to other portions/sources
