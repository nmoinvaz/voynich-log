"""Repeat the census on each near sample and report its gate misses and main counts."""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from t1596_census import search, tally, write
from t1596_sample import build, gate

root, dl, out = (pathlib.Path(a) for a in sys.argv[1:4])
rows = []
for rule in json.loads((root / "results/t1596/near_rules.json").read_text()):
    lines = build(root, dl, rule)
    checks = gate(lines)
    missed = sum(str(want) != str(got) for _n, want, got in checks)
    for row in tally(*search(lines, dl))[1]:
        if not row["witness"].startswith("reader_"):
            rows.append((rule["name"], len(lines), missed, row["witness"], row["shared_C"],
                         row["shared_known"], row["shared_sites"], row["all_C"], row["all_known"],
                         row["all_sites"]))
write(out / "near.csv", ["sample", "lines", "gate_rows_missed", "witness", "shared_C", "shared_known",
                         "shared_sites", "all_C", "all_known", "all_sites"], rows)
