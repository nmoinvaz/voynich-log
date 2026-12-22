"""Check each changed offset from independently accumulated token lengths."""
import csv
from pathlib import Path
import sys
from collections import Counter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t847_gate import OUT, sources, require
from t681_gaps import sequence, glyphs


def read(stem):
    with (OUT / (stem + ".csv")).open() as f:
        return list(csv.DictReader(f))


def cuts(words):
    pos = 0
    result = [0]
    for w in words:
        pos += len(glyphs(w))
        result.append(pos)
    return result


def verify(repo, dl):
    data, _, keys = sources(repo, dl)
    saved = {(r["sample"], r["other"], r["page"], int(r["number"])):r for r in read("lines")}
    changed = []
    for name in ("IT2a", "GC2a"):
        for sample in ("T653", "T709"):
            counts = Counter()
            for page, num, _, n, retained in keys:
                if sample == "T653" and not retained:
                    continue
                tag = sample, name, page, num
                r = saved[tag]
                a, b = [data[k][page, num] for k in ("ZL3b", name)]
                s, t = sequence((a,)), sequence((b,))
                if not s or s != t:
                    require(r["kind"] not in ("same", "shift", "balanced"), "excluded")
                    continue
                z, v = cuts(a), cuts(b)
                different = [j for j in range(1, n) if z[j] != v[j]]
                slots = sorted({i for j in different for i in (j-1, j)})
                shared = sorted(set(z) & set(v))
                counts["slots"] += n
                counts["changed"] += len(slots)
                kind = "shift" if slots else "same"
                for lo, hi in zip(shared, shared[1:]):
                    if sum(lo < x < hi for x in z) != sum(lo < x < hi for x in v):
                        kind = "balanced"
                require(r["kind"] == kind and len(different) == int(r["starts"]), "class")
                for i in slots:
                    changed.append([*tag, kind, i+1, z[i], z[i+1], v[i], v[i+1]])
            print(sample, name, counts)
    require([[str(c) for c in r] for r in changed] == [list(r.values()) for r in read("offsets")],
            "offsets")


if __name__ == "__main__":
    verify(Path(sys.argv[1]), Path(sys.argv[4]))
