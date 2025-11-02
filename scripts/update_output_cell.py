#!/usr/bin/env python3
"""Update the output cell to group citations by daf."""
import json

# Load notebook
with open('notebooks/chayei_sarah_analysis.ipynb') as f:
    nb = json.load(f)

# Find cell 18 and update it
new_code = """if len(evidence) > 0:
    # Group by tractate and daf
    grouped = evidence.groupby(['tractate', 'daf'])

    print(f"\\nEvidence locations ({len(grouped)} unique daf pages):\\n")
    print("="*70)

    for i, ((tractate, daf), group) in enumerate(grouped, 1):
        # Get all unique Torah citations on this daf
        torah_citations = group[['torah_ref', 'talmud_location_torah']].drop_duplicates()
        # Get all unique Haftarah citations on this daf
        haftarah_citations = group[['haftarah_ref', 'talmud_location_haftarah']].drop_duplicates()

        # Create Sefaria URL (use first Torah location)
        first_location = torah_citations.iloc[0]['talmud_location_torah']
        url = f"https://www.sefaria.org/{first_location.replace(' ', '_')}"

        print(f"\\n{i}. {tractate} {int(daf)}")
        print(f"   Verify: {url}")

        print(f"\\n   Torah citations ({len(torah_citations)}):")
        for _, row in torah_citations.iterrows():
            print(f"     • {row['torah_ref']} (at {row['talmud_location_torah']})")

        print(f"\\n   Haftarah citations ({len(haftarah_citations)}):")
        for _, row in haftarah_citations.iterrows():
            print(f"     • {row['haftarah_ref']} (at {row['talmud_location_haftarah']})")

        print("\\n" + "-"*70)
else:
    print("\\nNo evidence locations to display.")"""

# Update cell 18
for i, cell in enumerate(nb['cells']):
    if cell.get('id') == 'cell-18':
        cell['source'] = new_code
        print(f"Updated cell {i} (cell-18)")
        break

# Save notebook
with open('notebooks/chayei_sarah_analysis.ipynb', 'w') as f:
    json.dump(nb, f, indent=1)

print("Notebook updated successfully")
