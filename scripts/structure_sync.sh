#!/bin/sh
# Push STRUCTURE.md, the diagram and the graphs in gist_graphs.txt to the structure gist.
set -e
cd "$(dirname "$0")/.."
G=9ccdd235d7f1346b9d2646f282fe98e2
python3 -B scripts/structure_diagram.py results/structure.svg >/dev/null
gh gist edit $G -f voynich_word_structure.md STRUCTURE.md
gh gist edit $G -f voynich_word_structure.svg results/structure.svg
have=$(gh api gists/$G -q '.files | keys[]')
tmp=$(mktemp -d)
while read -r name path; do
  if printf '%s\n' "$have" | grep -qx "$name"; then
    gh gist edit $G -f "$name" "$path"
  else
    cp "$path" "$tmp/$name" && gh gist edit $G -a "$tmp/$name"
  fi
done < scripts/gist_graphs.txt
