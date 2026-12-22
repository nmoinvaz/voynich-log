"""Score one sign per sheet and check it against the original page counts."""
from collections import Counter
from fractions import Fraction
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t939_gate import PILOT, call, count, gate, group, original, pvalue, require, save, totals


def check_tail(x, n):
    # Sum both extreme tails by expanding one independent flip at a time.
    weights = [1]
    for _ in range(n):
        weights = [a+b for a, b in zip(weights+[0], [0]+weights)]
    extreme = sum(w for j, w in enumerate(weights) if abs(2*j-n) >= abs(2*x-n))
    return Fraction(extreme, sum(weights))


def differing_records(leaves):
    # Only inspect faces on which the two inventories disagree.
    counts = {}
    for name, _, _, leaf, _, _, _, a, b in leaves:
        counts[name, leaf+"r"] = a
        counts[name, leaf+"v"] = b
    faces = {p for _, p in counts if counts.get(("ZL3b", p)) != counts.get(("IT2a", p))}
    records = {}
    for name in PILOT:
        c = Counter()
        path = Path(sys.argv[4]) / "ivtff" / (name + "-n.txt")
        with path.open() as f:
            for line in f:
                m = re.match(r"<(f[0-9]+[rv])\.(\d+),([@+*=&-]P\w?)>", line)
                if m and m[1] in faces:
                    c[m.groups()] += 1
        records[name] = c
    a, b = records.values()
    rows = [(*k, a[k], b[k]) for k in sorted(a.keys() | b.keys()) if a[k] != b[k]]
    save("records", "page locus locator ZL3b IT2a", rows)


def score():
    gate(verify=True)
    leaves, sheets, results = [], [], []
    for name in PILOT:
        pages, meta = original.load(Path(sys.argv[4]) / "ivtff" / (name + "-n.txt"))
        groups, _ = group(pages, meta)
        pairs = []
        for key, members in sorted(groups.items()):
            r, v = totals(members)
            pairs.append((r, v))
            delta = sum(pages[k+"r"] - pages[k+"v"] for k in members)
            require(delta == r-v, "face assignment")
            sign = "tie" if not delta else "recto" if delta > 0 else "verso"
            sheets.append((name, *key, " ".join(members), r, v, delta, sign))
            for k, (a, b) in members.items():
                h = meta[k+"r"]
                leaves.append((name, *key, k, h["$H"], h["$L"], h["$I"], a, b))
        x, n = count(pairs)
        p = pvalue(x, n)
        require(n == 39 and p == check_tail(x, n), "exact two-sided probability")
        direction = call(x, n)
        if name == "ZL3b":
            decision = "supported" if direction != "none" else "refuted"
        results.append((name, len(groups), len(groups)-n, n, x, n-x, p.numerator, p.denominator,
                        f"{float(p):.12f}", direction, decision if name == "ZL3b" else "sensitivity"))
    differing_records(leaves)
    save("leaves", "reading quire sheet leaf hand language illustration recto verso", leaves)
    save("sheets", "reading quire sheet leaves recto verso difference sign", sheets)
    save("score", "reading sheets tied untied recto_wins verso_wins numerator denominator p direction status",
         results)
    for row in results:
        print(*row)


if __name__ == "__main__":
    score()
