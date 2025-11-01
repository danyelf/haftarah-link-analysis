# Haftarah Citation Proximity Analysis - Design Document

**Date:** 2025-10-31
**Goal:** Estimate the age of Torah-Haftarah portion connections by analyzing citation proximity in pre-medieval rabbinic literature

## Research Question

Can we find evidence that Torah portion and Haftarah portion were already connected in early rabbinic texts (Talmud, Midrash) by looking for places where commentaries cite both passages in close proximity?

## Methodology

**Core Hypothesis:** If early commentaries cite both the Torah portion and its Haftarah passage in the same discussion (same page, same sugya), this suggests the connection was already known in that period.

**Approach:**
1. For each Torah portion, find all citations in early texts (using Sefaria links data)
2. For each citation location, check "nearby" for citations to the Haftarah passage
3. Count and score the evidence

**Expected outcome:** Most portions will have 0-2 hits. Absence of evidence is valuable data suggesting later establishment of the connection.

## Scope & Constraints

### Initial Prototype Scope
- **Single portion:** Chayei Sarah (Genesis 23:1-25:18 → I Kings 1:1-31)
- **Single source:** Bavli (Babylonian Talmud)
- **Simple proximity:** Same daf (Talmud page)
- **Output:** Jupyter notebook with interactive exploration

### Full Analysis Scope (Future Iterations)
- **All Torah portions**
- **Multiple sources:** Bavli, Yerushalmi, Midrash Rabbah, early Midrashim
- **Refined proximity:** Source-specific definitions (sugya for Talmud, adjacent passages for Midrash)
- **Multiple insights:** Age estimation, source patterns, evidence strength scoring

### Key Constraints
- **Realistic expectations:** Few or zero hits per portion is normal and informative
- **No infinite searching:** Deterministic, bounded search that terminates quickly
- **Pragmatic over robust:** Start simple, add sophistication based on actual findings
- **Incremental iteration:** Add one dimension at a time

## Data Sources

### Sefaria Links Dataset
- **Source:** https://huggingface.co/datasets/Sefaria/links or https://github.com/Sefaria/Sefaria-Export/tree/master/links
- **Size:** ~3.74M rows, 313 MB (manageable in-memory)
- **Format:** Links between text references (source_ref → target_ref)
- **Usage:** Filter for links from rabbinic texts to Torah/Prophets

### Haftarah Listings
- **Source:** https://mechon-mamre.org/jewfaq/readings.htm (exhaustive)
- **Format:** Web page (will need parsing or manual entry for prototype)
- **Tradition handling:** Unify Ashkenazi + Sephardi ranges (take union of verse ranges)
- **Example:** If Ashkenazi = 1 Kings 1:1-29, Sephardi = 1 Kings 1:10-2:10 → Unified = 1 Kings 1:1-2:10

### Text Corpora
- **Bavli** (Babylonian Talmud, ~500 CE) - Primary focus
- **Yerushalmi** (Jerusalem Talmud, ~400 CE) - Future
- **Midrash Rabbah** (200-1000 CE, varied dates) - Future
- **Other early Midrashim** (Mekhilta, Sifra, Sifrei) - Future

## Data Structures

### Portion Definition
```python
portion = {
    'name': 'Chayei Sarah',
    'torah_refs': ['Genesis 23:1-25:18'],
    'haftarah_refs_unified': ['I Kings 1:1-31'],  # union of all traditions
    'traditions': {
        'Ashkenazi': ['I Kings 1:1-29'],
        'Sephardi': ['I Kings 1:1-31']
    }
}
```

### Proximity Rules (Source-Specific)
```python
proximity_rules = {
    'Bavli': {
        'type': 'talmud_page',  # same daf
        'distance': 0  # 0 = same page (a/b sides)
    },
    'Midrash Rabbah': {
        'type': 'passage',
        'distance': 1  # same or adjacent passage
    }
}
```

### Evidence Record
```python
evidence = {
    'portion_name': 'Chayei Sarah',
    'source_corpus': 'Bavli',
    'location': 'Bava Batra 58a',
    'torah_citation': 'Genesis 23:4',
    'haftarah_citation': 'I Kings 1:15',
    'proximity_score': 0.0  # distance in pages/passages
}
```

## Algorithm

### Step 1: Find Torah Portion Citations
- Filter Sefaria links where target is in Torah portion verse range
- Extract all unique source locations from target corpus (e.g., Bavli)
- **Termination:** If zero citations found, stop and return "no Torah citations"

### Step 2: Check Each Location for Nearby Haftarah
For each Torah citation location:
- Define "nearby" range based on corpus proximity rules
- Filter links where source is in nearby range AND target is in Haftarah range
- If found: record as evidence
- If not found: continue to next location

### Step 3: Collect and Score
- No infinite searching - finite set of locations to check
- Count total Torah citations, count with nearby Haftarah
- Evidence strength = ratio and proximity scores

### Result Categories
- **No Torah citations:** Portion not discussed in this corpus
- **Torah citations, no nearby Haftarah:** Most common (informative negative result)
- **Evidence found:** Record count, locations, and strength

## Technical Stack

- **Python 3.x**
- **Pandas:** Data manipulation and filtering (in-memory DataFrames)
- **Jupyter Notebook:** Interactive exploration and documentation
- **Data storage:** In-memory (313 MB dataset fits comfortably)

### Rationale for In-Memory Approach
- Dataset size is manageable (~300 MB)
- Fast filtering with Pandas
- Simple code for interactive exploration
- Can migrate to SQLite later if needed (but unlikely)

## Edge Cases & Validation

### Reference Parsing
- **Assumption:** Sefaria uses standardized formats ("Genesis 23:4", "I Kings 1:15")
- **Approach:** Don't over-engineer; catch mismatches as we find them
- **Variations:** May need to handle "1 Kings" vs "I Kings" - address if encountered

### "Nearby" Definition for Bavli
- **Start simple:** Same daf (e.g., "58a" → nearby = "58a" and "58b")
- **Future refinement:** Same sugya (conceptually related discussion spanning multiple pages)
- **Implementation:** String parsing of Talmud references

### Missing/Malformed Data
- **Mechon-mamre:** Exhaustive but may need alignment with Sefaria naming
- **Malformed refs:** Log and skip, don't crash
- **Missing portions:** Some portions may have zero citations (that's data!)

### Validation Strategy
- **Positive case:** User knows at least one Bavli passage citing both - verify we detect it
- **Negative case:** Test with unrelated portions - verify no false positives
- **Manual verification:** All findings should have clickable Sefaria links for spot-checking

## Implementation Structure

### Jupyter Notebook Organization

**1. Setup & Data Loading**
- Download/load Sefaria links dataset
- Parse haftarah list (start with hard-coded Chayei Sarah for prototype)
- Load into Pandas DataFrame

**2. Helper Functions**
- `parse_ref(ref_string)` → book, chapter, verse components
- `is_in_range(ref, start_ref, end_ref)` → boolean
- `get_nearby_refs(bavli_ref, proximity_type='same_daf')` → list of nearby locations
- `find_citations(df, target_range)` → filtered DataFrame

**3. Analysis for Chayei Sarah**
- Find all Bavli citations to Genesis 23:1-25:18
- For each location, check for citations to I Kings 1:1-31
- Collect evidence records

**4. Results Display**
- Summary statistics (N Torah citations, N with nearby Haftarah, ratio)
- Evidence table (DataFrame with all findings)
- Clickable Sefaria links for manual verification

**5. Notes & Next Steps**
- Document discoveries and questions
- Track what to generalize/refine next

## Output & Deliverables

### Prototype Output (Chayei Sarah)
1. **Summary:** "Found X citations to Chayei Sarah in Bavli, Y with nearby Haftarah"
2. **Evidence table:** DataFrame with columns: bavli_location, torah_ref, haftarah_ref, proximity_score
3. **Verification links:** Clickable URLs to Sefaria.org for each finding
4. **Findings interpretation:** Brief notes on what the evidence suggests

### Future Iterations
Each iteration adds ONE dimension:
- Iteration 2: Loop over all portions
- Iteration 3: Add Midrash Rabbah (new proximity logic)
- Iteration 4: Add Yerushalmi
- Iteration 5: Refine proximity (sugya detection)
- Iteration 6: Sophisticated scoring (multiple citations = stronger evidence)

## Key Insights & Decisions

1. **Union of traditions:** Unify Ashkenazi/Sephardi haftarot to maximize detection, not validate traditions
2. **Negative results are valuable:** No evidence = connection likely established later
3. **Bounded search:** No infinite loops; deterministic termination
4. **Incremental development:** Proof of concept over big design up front
5. **Simple over robust:** Handle common cases, catch edge cases as discovered
6. **Flexible proximity:** Source-specific definitions (same daf vs same passage)
7. **Interactive exploration:** Notebook format for iterative discovery

## Success Criteria

**Prototype is successful if:**
- Finds all Bavli citations to Chayei Sarah (even if 0)
- Correctly identifies nearby Haftarah citations (even if 0)
- Provides clear evidence records with verification links
- Terminates quickly without infinite searching
- Code is easy to extend to other portions/sources

**Full analysis is successful if:**
- Covers all major portions and sources
- Identifies patterns (which portions have early evidence, which don't)
- Provides confidence scores for findings
- Enables deep-dives into specific portions
- Generates insights about Torah-Haftarah connection ages
