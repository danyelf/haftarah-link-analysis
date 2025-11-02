#!/usr/bin/env python3
"""Show the grouped output from the notebook."""
import json
import sys

notebook_path = sys.argv[1] if len(sys.argv) > 1 else '/tmp/test_grouped.ipynb'

with open(notebook_path) as f:
    nb = json.load(f)

# Find cell 18 (the output cell)
for i, cell in enumerate(nb['cells']):
    if cell['cell_type'] == 'code' and 'outputs' in cell:
        for output in cell['outputs']:
            if 'text' in output:
                text = ''.join(output['text']) if isinstance(output['text'], list) else output['text']
                if 'Evidence locations' in text and 'unique daf' in text:
                    print(text)
                    break
