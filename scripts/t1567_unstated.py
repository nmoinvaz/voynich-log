#!/usr/bin/env python3
"""Dioscorides under T1282's word rule (no Unicode normalization), on the recount's own seeds."""
import os
import re
import statistics
import sys
import unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1567_count as C  # noqa: E402

LETTERS = re.compile(r"[^\W\d_]+")

units = []
plan_tokens = code_tokens = differ = 0
for element in ET.parse(C.DIOSC).getroot().iter():
    if element.tag.endswith("}div") and element.get("subtype") == "chapter":
        text = C.chapter_text(element).lower()
        words = LETTERS.findall(text)
        normal = unicodedata.normalize("NFC", text)
        planned = "".join(c if c.isalpha() else " " for c in normal).split()
        code_tokens += len(words)
        plan_tokens += len(planned)
        differ += words != planned
        lines = [words[i:i + 10] for i in range(0, len(words), 10)]
        if len(lines) >= 6:
            units.append(C.unit([(i == 0, x) for i, x in enumerate(lines)]))

with open(sys.argv[1], "w", encoding="utf-8") as out:
    types, _, hits, adjusted = C.run_test(units, "t1567:dioscorides:perm")
    floor = [types[k] for k in range(len(types)) if hits[k] == 0]
    C.emit(out, "dioscorides.tokens_code_rule", code_tokens)
    C.emit(out, "dioscorides.tokens_plan_rule", plan_tokens)
    C.emit(out, "dioscorides.chapters_with_other_words", differ)
    C.emit(out, "dioscorides.units", len(units))
    C.emit(out, "dioscorides.types", len(types))
    C.emit(out, "dioscorides.found", sum(a < 0.01 for a in adjusted))
    C.emit(out, "dioscorides.at_floor", len(floor))
    C.emit(out, "dioscorides.floor_types", " ".join(floor))
    C.emit(out, "dioscorides.adj_min", f"{min(adjusted):.6f}")
    mins, founds = [], []
    for r in range(C.REPLICATES):
        adjusted = C.run_test(units, f"t1567:dioscorides:rep:{r}")[3]
        mins.append(min(adjusted))
        founds.append(sum(a < 0.01 for a in adjusted))
    C.emit(out, "dioscorides.adj_min_sd", f"{statistics.stdev(mins):.6f}")
    C.emit(out, "dioscorides.rep_seeds_with_a_type", sum(f > 0 for f in founds))
    C.emit(out, "dioscorides.rep_found", " ".join(map(str, founds)))
