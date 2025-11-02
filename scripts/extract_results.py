#!/usr/bin/env python3
"""Extract results from executed notebook."""
import json
import sys

notebook_path = sys.argv[1] if len(sys.argv) > 1 else '/tmp/test_final.ipynb'

with open(notebook_path) as f:
    nb = json.load(f)

# Find the cell with the results summary (cell 16)
for i, cell in enumerate(nb['cells']):
    if cell['cell_type'] == 'code' and 'outputs' in cell:
        for output in cell['outputs']:
            if 'text' in output:
                text = ''.join(output['text']) if isinstance(output['text'], list) else output['text']
                if 'CHAYEI SARAH CITATION PROXIMITY ANALYSIS' in text:
                    print(f"=== RESULTS (Cell {i}) ===")
                    print(text)
                    break
