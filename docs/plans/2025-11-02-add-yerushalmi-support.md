# Add Yerushalmi (Jerusalem Talmud) Support Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Extend the citation proximity analysis to include Jerusalem Talmud (Yerushalmi) alongside Babylonian Talmud (Bavli).

**Architecture:** Yerushalmi uses a different reference format (chapter:verse instead of daf/amud). We'll add a Yerushalmi parser to ref_parser.py, extend proximity_search.py to handle both formats, and update the notebook to analyze both Talmuds separately and combined.

**Tech Stack:** Python, pandas, pytest

---

## Current State

**What works:**
- Bavli parsing: "Bava Kamma 92b:6" → {tractate, daf, amud}
- Bavli proximity: within N daf (same/adjacent pages)
- Text filtering: `is_actual_talmud()` already includes Jerusalem Talmud

**What's missing:**
- Yerushalmi parsing: "Jerusalem Talmud Berakhot 1:5" → {tractate, chapter, verse}
- Yerushalmi proximity: definition and implementation
- Analysis workflow for Yerushalmi

**Design Decisions:**
- Proximity for Yerushalmi: same chapter (chapter:verse format doesn't map to physical pages)
- Keep Bavli and Yerushalmi analysis separate initially, then combine results
- Reuse existing citation_analysis.py (works for both)

---

## Task 1: Add Yerushalmi Reference Parser

**Files:**
- Modify: `src/ref_parser.py`
- Modify: `tests/test_ref_parser.py`

**Step 1: Write failing test for Yerushalmi parsing**

```python
def test_parse_yerushalmi_ref():
    """Test parsing Jerusalem Talmud references."""
    # Basic format: "Jerusalem Talmud Berakhot 1:5"
    result = parse_yerushalmi_ref("Jerusalem Talmud Berakhot 1:5")
    assert result == {
        "tractate": "Jerusalem Talmud Berakhot",
        "chapter": 1,
        "verse": 5
    }

def test_parse_yerushalmi_ref_range():
    """Test parsing Jerusalem Talmud with verse range."""
    result = parse_yerushalmi_ref("Jerusalem Talmud Shabbat 7:2")
    assert result == {
        "tractate": "Jerusalem Talmud Shabbat",
        "chapter": 7,
        "verse": 2
    }

def test_parse_yerushalmi_ref_invalid():
    """Test that invalid Yerushalmi references raise ValueError."""
    with pytest.raises(ValueError):
        parse_yerushalmi_ref("Berakhot 1:5")  # Missing "Jerusalem Talmud"

    with pytest.raises(ValueError):
        parse_yerushalmi_ref("Jerusalem Talmud Berakhot")  # Missing chapter:verse
```

Add to `tests/test_ref_parser.py`

**Step 2: Run tests to verify they fail**

```bash
pytest tests/test_ref_parser.py::test_parse_yerushalmi_ref -v
pytest tests/test_ref_parser.py::test_parse_yerushalmi_ref_range -v
pytest tests/test_ref_parser.py::test_parse_yerushalmi_ref_invalid -v
```

Expected: FAIL with "parse_yerushalmi_ref not defined"

**Step 3: Implement Yerushalmi parser**

Add to `src/ref_parser.py`:

```python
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
```

**Step 4: Run tests to verify they pass**

```bash
pytest tests/test_ref_parser.py::test_parse_yerushalmi_ref -v
pytest tests/test_ref_parser.py::test_parse_yerushalmi_ref_range -v
pytest tests/test_ref_parser.py::test_parse_yerushalmi_ref_invalid -v
```

Expected: All PASS

**Step 5: Commit**

```bash
git add src/ref_parser.py tests/test_ref_parser.py
git commit -m "feat: add Yerushalmi (Jerusalem Talmud) reference parser"
```

---

## Task 2: Add Yerushalmi Proximity Matching

**Files:**
- Modify: `src/proximity_search.py`
- Modify: `tests/test_proximity_search.py`

**Step 1: Write failing test for Yerushalmi proximity**

Add to `tests/test_proximity_search.py`:

```python
def test_find_proximity_yerushalmi_same_chapter():
    """Test finding Yerushalmi matches in the same chapter."""
    torah = pd.DataFrame({
        'talmud_location': ['Jerusalem Talmud Berakhot 1:5', 'Jerusalem Talmud Berakhot 2:3'],
        'torah_ref': ['Genesis 24:34', 'Genesis 24:67']
    })

    haftarah = pd.DataFrame({
        'talmud_location': ['Jerusalem Talmud Berakhot 1:8', 'Jerusalem Talmud Shabbat 1:2'],
        'haftarah_ref': ['I Kings 1:26', 'I Kings 1:1']
    })

    # For Yerushalmi, max_daf_distance is interpreted as max_chapter_distance
    evidence = find_proximity_matches(torah, haftarah, max_daf_distance=0)

    # Should find 1 match (both in Berakhot chapter 1)
    assert len(evidence) == 1
    assert evidence.iloc[0]['tractate'] == 'Jerusalem Talmud Berakhot'
```

**Step 2: Run test to verify it fails**

```bash
pytest tests/test_proximity_search.py::test_find_proximity_yerushalmi_same_chapter -v
```

Expected: FAIL (extract_talmud_location doesn't handle Yerushalmi)

**Step 3: Update extract_talmud_location to detect format**

Modify `src/proximity_search.py`:

```python
from src.ref_parser import parse_talmud_ref, parse_yerushalmi_ref


def extract_talmud_location(matches_df, location_column='talmud_location'):
    """
    Extract tractate, daf/chapter, and amud/verse from Talmud location strings.

    Handles both Bavli (daf/amud) and Yerushalmi (chapter/verse) formats.

    Args:
        matches_df: DataFrame with a column containing Talmud references
        location_column: Name of the column with Talmud references

    Returns:
        DataFrame with added columns: tractate, daf, amud (or chapter, verse for Yerushalmi)
    """
    def parse_location(ref):
        """Parse Talmud reference - auto-detect Bavli vs Yerushalmi."""
        try:
            # Try Yerushalmi first (has "Jerusalem Talmud" prefix)
            if ref.startswith("Jerusalem Talmud "):
                parsed = parse_yerushalmi_ref(ref)
                return pd.Series({
                    'tractate': parsed['tractate'],
                    'daf': parsed['chapter'],  # Use 'daf' column for chapter
                    'amud': str(parsed['verse'])  # Use 'amud' column for verse (as string)
                })
            else:
                # Bavli format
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
```

**Step 4: Run test to verify it passes**

```bash
pytest tests/test_proximity_search.py::test_find_proximity_yerushalmi_same_chapter -v
```

Expected: PASS

**Step 5: Run all proximity tests to ensure no regression**

```bash
pytest tests/test_proximity_search.py -v
```

Expected: All PASS

**Step 6: Commit**

```bash
git add src/proximity_search.py tests/test_proximity_search.py
git commit -m "feat: add Yerushalmi support to proximity search"
```

---

## Task 3: Update Notebook to Analyze Yerushalmi

**Files:**
- Modify: `notebooks/chayei_sarah_analysis.ipynb`

**Step 1: Add markdown explanation cell**

Add new cell after cell 10 (commentary filtering):

```markdown
## Note on Bavli vs Yerushalmi

This analysis covers both:
- **Babylonian Talmud (Bavli)**: Uses daf/amud format (e.g., "Bava Kamma 92b")
- **Jerusalem Talmud (Yerushalmi)**: Uses chapter:verse format (e.g., "Jerusalem Talmud Berakhot 1:5")

The `is_actual_talmud()` filter includes both. Results are displayed together, with proximity
defined as:
- Bavli: within 1 daf (same or adjacent pages)
- Yerushalmi: within same chapter
```

**Step 2: Update summary cell to show Bavli vs Yerushalmi breakdown**

Modify cell 17 to add breakdown:

```python
# After existing summary stats, add:
if len(evidence) > 0:
    print(f"\n  Talmud breakdown:")
    bavli_count = len(evidence[~evidence['tractate'].str.startswith('Jerusalem Talmud')])
    yerushalmi_count = len(evidence[evidence['tractate'].str.startswith('Jerusalem Talmud')])
    print(f"    Bavli: {bavli_count}")
    print(f"    Yerushalmi: {yerushalmi_count}")
```

**Step 3: Execute notebook to test**

```bash
venv/bin/jupyter nbconvert --to notebook --execute notebooks/chayei_sarah_analysis.ipynb --output chayei_sarah_analysis_yerushalmi.ipynb
```

**Step 4: Verify output shows Yerushalmi if present**

Check the executed notebook for:
- Yerushalmi citations in the evidence
- Correct chapter-based proximity
- Breakdown in summary

**Step 5: Replace main notebook if successful**

```bash
cp notebooks/chayei_sarah_analysis_yerushalmi.ipynb notebooks/chayei_sarah_analysis.ipynb
rm notebooks/chayei_sarah_analysis_yerushalmi.ipynb
```

**Step 6: Commit**

```bash
git add notebooks/chayei_sarah_analysis.ipynb
git commit -m "feat: add Yerushalmi analysis to notebook"
```

---

## Task 4: Update Documentation

**Files:**
- Modify: `PROGRESS.md`
- Modify: `README.md`

**Step 1: Update PROGRESS.md with Yerushalmi support**

Add section after current results:

```markdown
### 7. Yerushalmi (Jerusalem Talmud) Support

**Implementation:**
- Added `parse_yerushalmi_ref()` to handle chapter:verse format
- Extended `extract_talmud_location()` to auto-detect Bavli vs Yerushalmi
- Proximity for Yerushalmi: same chapter (vs same/adjacent daf for Bavli)

**Coverage:**
- Total Talmud texts: 36 Bavli tractates + Jerusalem Talmud (all tractates)
- Single analysis covers both Bavli and Yerushalmi
- Results show breakdown of evidence sources
```

**Step 2: Update README.md methodology section**

Update the "How It Works" section:

```markdown
2. **Filter for Talmud**: Keeps only actual Talmud text (Bavli + Yerushalmi), excluding:
   - Modern commentaries (Steinsaltz, Ben Yehoyada)
   - Medieval commentaries (Rashi, Tosafot, Rif)
   - Uses hardcoded allowlist of 36 Bavli tractates + Jerusalem Talmud

3. **Proximity Definition**:
   - Bavli: within 1 daf (same or adjacent pages, e.g., 92b and 93a)
   - Yerushalmi: same chapter (chapter:verse format)
```

**Step 3: Commit documentation**

```bash
git add PROGRESS.md README.md
git commit -m "docs: update for Yerushalmi support"
```

---

## Task 5: Run Full Test Suite and Final Verification

**Step 1: Run all tests**

```bash
pytest tests/ -v
```

Expected: All tests PASS (should be 29 tests now: 26 previous + 3 new)

**Step 2: Execute full notebook**

```bash
venv/bin/jupyter nbconvert --to notebook --execute notebooks/chayei_sarah_analysis.ipynb --output chayei_sarah_analysis_final.ipynb
```

**Step 3: Verify results**

Check that output includes:
- Both Bavli and Yerushalmi results
- Correct proximity matching for each
- Clear breakdown in summary

**Step 4: Clean up temp files**

```bash
rm notebooks/chayei_sarah_analysis_final.ipynb
```

**Step 5: Final commit**

```bash
git add -A
git commit -m "chore: final verification of Yerushalmi support"
```

---

## Testing Strategy

**Unit Tests:**
- Yerushalmi parser: valid refs, invalid refs, edge cases
- Proximity search: Yerushalmi same chapter, mixed Bavli/Yerushalmi

**Integration Tests:**
- Full notebook execution with real data
- Verify both Bavli and Yerushalmi appear in results

**Edge Cases:**
- Jerusalem Talmud tractate names that might conflict with Bavli
- References with special characters
- Missing chapter or verse numbers

---

## Success Criteria

- [ ] All 29 tests passing
- [ ] Notebook executes without errors
- [ ] Results include both Bavli and Yerushalmi evidence
- [ ] Summary shows breakdown by Talmud type
- [ ] Documentation updated
- [ ] All commits follow conventional commit format

---

## Rollback Plan

If issues arise:
1. Each task is independently committed
2. Can `git revert` individual commits
3. Tests verify no regression at each step
4. Previous notebook versions preserved during development
