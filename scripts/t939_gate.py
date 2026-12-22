"""Check unordered sheet totals, toy face swaps and directional power."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import product
from math import comb
from pathlib import Path
from random import Random
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t787_sheet as original
from t824_gate import require, table

OUT = HERE.parent / "results/t939"
PILOT = {
    "ZL3b": "e8d1727a7d7a9b858aa95b0b989ed3453e395147b54c5f26d3d93f932d6705ef",
    "IT2a": "42cf8c82b429ef77f7f1e185c539e13ae85f8b1a2ce032a3d9eda60ae689460a",
}


def save(name, header, rows, verify=False):
    path = OUT / (name + ".csv")
    data = table(header, rows)
    if verify or "--verify" in sys.argv:
        require(data == path.read_bytes(), "replay " + name)
    else:
        path.write_bytes(data)


def group(pages, meta):
    sheets = defaultdict(dict)
    exclusions = []
    for r in sorted(pages):
        if not re.fullmatch("f[0-9]+r", r):
            continue
        leaf = r[:-1]
        v = leaf + "v"
        h = meta[r]
        if leaf == "f101":
            reason = "joined_panels"
        elif v not in pages:
            reason = "missing_face"
        elif not min(pages[r], pages[v]):
            reason = "no_P"
        elif any(not h.get(k) or h[k] != meta[v].get(k) for k in ("$Q", "$B", "$H", "$L", "$I")):
            reason = "tags"
        elif h["$H"] not in set("12345") or h["$L"] not in ("A", "B"):
            reason = "hand_language"
        else:
            sheets[h["$Q"], h["$B"]][leaf] = (pages[r], pages[v])
            continue
        exclusions.append((leaf, reason))
    require(all(1 <= len(d) <= 2 for d in sheets.values()), "sheet membership")
    return sheets, exclusions


def totals(leaves):
    return tuple(map(sum, zip(*leaves.values())))


def count(pairs):
    return sum(a > b for a, b in pairs), sum(a != b for a, b in pairs)


def pvalue(x, n):
    tail = sum(comb(n, j) for j in range(min(x, n-x)+1))
    return min(Fraction(1), Fraction(2*tail, 2**n))


def call(x, n):
    if 20*pvalue(x, n) > 1:
        return "none"
    return "recto" if x > n-x else "verso"


def fixture(swap):
    pages, meta = {}, {}
    for leaf, sheet, a, b in [(1, 1, 9, 2), (2, 1, 3, 7), (3, 2, 6, 6),
                              (4, 3, 2, 8), (5, 4, 8, 2), (6, 4, 2, 8), (101, 5, 5, 2)]:
        if leaf == 2 and swap:
            a, b = b, a
        for face, value in zip("rv", (a, b)):
            page = f"f{leaf}{face}"
            pages[page] = value
            meta[page] = {"$Q": "A", "$B": str(sheet), "$H": "2", "$L": "A", "$I": "H"}
    sheets, dropped = group(pages, meta)
    require(dropped == [("f101", "joined_panels")], "panel")
    require(totals(sheets["A", "1"]) == (12, 9), "opposed leaf faces")
    require(count([totals(s) for s in sheets.values()]) == (1, 2), "ties")
    outcomes = Counter()
    for flips in product((False, True), repeat=len(sheets)):
        pairs = []
        for sheet, flip in zip(sheets.values(), flips):
            pairs.append(totals({k: v[::-1] if flip else v for k, v in sheet.items()}))
        outcomes[count(pairs)] += 1
    require(outcomes == {(0, 2): 4, (1, 2): 8, (2, 2): 4}, "joint flips")
    require(pvalue(1, 2) == 1 and pvalue(0, 2) == pvalue(2, 2) == Fraction(1, 2), "tail")
    require([call(x, 39) for x in (12, 13, 26, 27)] == ["verso", "none", "none", "recto"], "cuts")


def gate(verify=False):
    fixture("--mutate=face" in sys.argv)
    try:
        fixture(True)
    except ValueError as exc:
        require(str(exc) == "opposed leaf faces", "wrong mutation failure")
    else:
        raise ValueError("face swap survived")
    rng = Random(939)
    checks, inventory, frozen, excluded, trials = [], [], [], [], []
    for name, expected in PILOT.items():
        pages, meta = original.load(Path(sys.argv[4]) / "ivtff" / (name + "-n.txt"))
        if name == "ZL3b":
            old = original.counts(original.sheets(pages, meta))["pooled"]
            base = tuple(old[k] for k in ("sheets", "pages", "lines"))
            require(base == original.EXPECT == (26, 104, 1808), "original sample")
            save("baseline", "sheets pages lines", [base], verify)
        sheets, drops = group(pages, meta)
        excluded.extend((name, *d) for d in drops)
        rows = sorted((key, tuple(d), tuple(sorted(totals(d)))) for key, d in sheets.items())
        digest = sha256(repr(rows).encode()).hexdigest()
        require(digest == expected, "frozen margins " + name)
        pairs = [ab for _, _, ab in rows if ab[0] != ab[1]]
        n = len(pairs)
        info = sum(map(len, sheets.values())), len(rows), n
        require(info == (81, 46, 39), "inventory")
        inventory.append((name, *info, len(rows)-n, digest))
        frozen.extend((name, *key, " ".join(ids), *ab) for key, ids, ab in rows)
        for arm, r, v in [("null", 1, 1), ("recto", 4, 1), ("verso", 1, 4)]:
            def detected(x):
                result = call(x, n)
                return result != "none" if arm == "null" else result == arm
            num = sum(comb(n, i)*r**i*v**(n-i) for i in range(n+1) if detected(i))
            den = (r+v)**n
            calls = 0
            for j in range(1, 201):
                synthetic = [(b, a) if rng.randrange(r+v) < r else (a, b) for a, b in pairs]
                x, m = count(synthetic)
                require(m == n, "simulated ties")
                calls += detected(x)
                trials.append((name, arm, j, x, call(x, n), int(detected(x))))
            ok = (20*num <= den and calls <= 16 if arm == "null"
                  else 5*num >= 4*den and calls >= 160)
            checks.append((name, arm, f"{num/den:.12f}", calls, int(ok)))
    save("inventory", "reading leaves sheets untied tied sha256", inventory, verify)
    save("excluded", "reading leaf reason", excluded, verify)
    save("margins", "reading quire sheet leaves smaller larger", frozen, verify)
    save("trials", "reading arm trial synthetic_X direction detected", trials, verify)
    save("gate", "reading arm probability calls passed", checks, verify)
    for row in checks:
        print(*row)
    require(all(row[-1] for row in checks), "control-failed")


if __name__ == "__main__":
    gate()
