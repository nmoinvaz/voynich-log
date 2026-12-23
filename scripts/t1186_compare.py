"""T1186: list every value in T789's JSON files and table beside the replay's."""
import csv
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]/"results"
old, new = root/"t789", root/"t1186/replay"


def leaves(v, key=""):
    if isinstance(v, (dict, list)):
        for k, x in v.items() if isinstance(v, dict) else enumerate(v):
            yield from leaves(x, f"{key}.{k}" if key else str(k))
    else:
        yield key, repr(v)


def values(path):
    if path.suffix == ".json":
        return dict(leaves(json.loads(path.read_text())))
    head, _sep, *rows = [[c.strip() for c in s.split("|")[1:-1]] for s in path.read_text().splitlines() if s.startswith("|")]
    return {f"{r[0]}.{r[1]}.{h}": c for r in rows for h, c in zip(head[2:], r[2:])}


bad = 0
with (root/"t1186/compare.csv").open("w", newline="") as f:
    out = csv.writer(f, lineterminator="\n")
    out.writerow(["file", "key", "t789", "replay", "same"])
    for path in sorted(old.glob("*.json"))+[old/"tables.md"]:
        a, b = values(path), values(new/path.name)
        for k in list(a)+[k for k in b if k not in a]:
            same = a.get(k) == b.get(k)
            bad += not same
            out.writerow([path.name, k, a.get(k), b.get(k), int(same)])
        print(path.name, len(a), "values", "bytes same" if path.read_bytes() == (new/path.name).read_bytes() else "BYTES DIFFER")
print(bad, "values differ")
