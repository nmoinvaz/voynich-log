#!/bin/sh
# Push STRUCTURE.md and the diagram to the structure gist.
set -e
cd "$(dirname "$0")/.."
python3 -B scripts/structure_diagram.py results/structure.svg >/dev/null
gh gist edit 9ccdd235d7f1346b9d2646f282fe98e2 -f voynich_word_structure.md STRUCTURE.md
gh gist edit 9ccdd235d7f1346b9d2646f282fe98e2 -f voynich_word_structure.svg results/structure.svg
