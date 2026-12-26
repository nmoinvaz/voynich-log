#!/bin/bash
# T1810: counts of the tune cipher and Timm's text, read before the plan. Prints no score.
cd "$(dirname "$0")/.."
jq -s 'def w: [.[][]]; (w[0:23000]) as $x | {lines: length, words: (w|length), cut_units: ($x|map(length)|add),
  roles: ($x|add|map(.[0])|group_by(.)|map({(.[0]): length})|add), letters_per_unit: ($x|add|map(.[2]|length)|unique)}' results/t587/t580_B_units.jsonl
grep -v '^#' ~/Source/voynich-log/dl/timm_gen/repo/executable/generate/generated_text.txt | awk '{n+=NF; l++; for(i=1;i<=NF;i++) if($i !~ /^[a-z]+$/) bad++} END {print "timm lines", l, "words", n, "non-alpha", bad+0}'
