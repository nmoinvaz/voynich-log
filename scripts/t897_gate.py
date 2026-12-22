"""Check page margins and exact power without measuring overlap."""
from bisect import bisect_right
from collections import Counter
from hashlib import sha256
from itertools import accumulate, combinations, product
from pathlib import Path
from random import Random
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import csv
from collections import defaultdict
import re
from t824_gate import require, table
from t862_gate import cutoff, distribution

OUT = HERE.parent/"results/t897"


def save(name, header, rows, verify=False):
    path = OUT/(name+".csv")
    data = table(header, rows)
    if verify or "--verify" in sys.argv:
        require(path.read_bytes() == data, name)
    else:
        path.write_bytes(data)


import t847_gate as old
from t745_gaps import RX, LX

FROZEN = {"ZL3b": "78bdd85b8477b4841d2da262b708d35a55a82013e1d4e8d732a81365eed9b68c",
          "IT2a": "9e94e74e9140f598147a5189b2b98bd3c2e3a088c3fc770c72e4c6e21ae71c03"}


def inputs():
    raw, info, keys = old.sources(Path(sys.argv[1]), Path(sys.argv[4]))
    ref = OUT.parent/"t847"
    require(table("reading sha256", info) == (ref/"sources.csv").read_bytes(), "source hashes")
    require(table("page number section slots T653", keys) == (ref/"parents.csv").read_bytes(), "parents")
    with (ref/"lines.csv").open() as f:
        shifted = {(r["page"], int(r["number"])) for r in csv.DictReader(f)
                   if r["sample"] == "T709" and r["other"] == "IT2a" and r["kind"] == "balanced"}
    require(len(shifted) == 3, "balanced cuts")
    data = []
    for page, num, _, n, sub in keys:
        a, b = [raw[r][page, num] for r in FROZEN]
        if n >= 3 and all(a+b):
            data.append((page, a, b, bool(sub), (page, num) in shifted))
    for side in (1, 2):
        copies = [(r[0], r[side], r[side], True, False) for r in data]
        require(not any(flag for _, _, flag in records(copies, "ZL3b")), "self-copy")
    return data


def records(data, name, arm="last"):
    first = (arm == "first") != ("--mutate=end" in sys.argv)
    for page, a, b, sub, shifted in data:
        if (arm == "T653" and not sub) or (arm == "no_shifts" and shifted):
            continue
        base = a if name == "ZL3b" else b
        end = 0 if first else len(a)-1
        for j in [end, *range(1, len(a)-1)]:
            u = old.glyphs(base[j])
            key = page, len(u), RX.get(u[0], 7), LX.get(u[-1], 7)
            yield key, j == end, a[j] != b[j]


def fixture():
    line = [("p", ("ok", "chk", "chk"), ("ok", "chk", "shk"), True, False)]
    cell = ("p", 2, 1, 7)
    require(margins(records(line, "ZL3b"), True) == {cell: [1, 1, 1, 1]}, "planted last")
    require(not any(x[2] for x in records(line, "IT2a", "first")), "first")
    rev = [("p", a[::-1], b[::-1], sub, shift) for p, a, b, sub, shift in line]
    require(margins(records(rev, "IT2a", "first"), True) == {cell: [1, 1, 1, 1]}, "reversal")


def margins(records, split=False):
    cells = defaultdict(lambda: [0, 0, 0, 0])
    for key, target, flag in records:
        c = cells[key]
        c[int(not target)] += 1
        c[2] += flag
        if split:
            c[3] += target and flag
    return cells


def variable(cells):
    return [(k, a, b, d) for k, (a, b, d, _) in sorted(cells.items()) if a*b and 0 < d < a+b]


def toy():
    rows = [(0, 3, 4, 3), (1, 1, 3, 2)]
    places = [combinations(range(a+b), d) for _, a, b, d in rows]
    brute = Counter(sum(i < 3 for i in x) + sum(i == 0 for i in y)
                    for x, y in product(*places))
    w = distribution(rows)
    require(w == [brute[i] for i in range(5)] and cutoff([19, 1]) == 1, "exact tail")
    sample = [(0, True, True), (0, False, False), (1, True, False), (2, False, True)]
    require(variable(margins(sample)) == [(0, 1, 1, 1)], "constant cells")


def gate(verify=False):
    toy()
    fixture()
    data = inputs()
    rng = Random(897)
    summary, trials, frozen = [], [], []
    ok = True
    for name, digest in FROZEN.items():
        rows = variable(margins(records(data, name)))
        require(sha256(repr(rows).encode()).hexdigest() == digest, "pilot margins "+name)
        frozen.extend((name, *key, a, b, d) for key, a, b, d in rows)
        w = distribution(rows)
        cut = cutoff(w)
        for odds in (1, 2):
            cdf = list(accumulate(v*odds**i for i, v in enumerate(w)))
            den = cdf[-1]
            num = den-cdf[cut-1]
            calls = 0
            for rep in range(200):
                x = bisect_right(cdf, rng.randrange(den))
                calls += x >= cut
                trials.append((name, odds, rep, x, int(x >= cut)))
            passed = (20*num <= den and calls <= 16) if odds == 1 else (5*num >= 4*den and calls >= 160)
            ok &= passed
            summary.append((name, len(rows), odds, cut, calls, f"{num/den:.10f}", int(passed)))
    save("margins", "reading page length first_class last_class target internal_or_running flags", frozen, verify)
    save("gate", "reading cells odds cutoff calls exact_probability passed", summary, verify)
    save("trials", "reading odds trial synthetic_X call", trials, verify)
    print(summary, "pass" if ok else "control-failed")
    return ok


if __name__ == "__main__":
    if not gate():
        raise SystemExit(2)
