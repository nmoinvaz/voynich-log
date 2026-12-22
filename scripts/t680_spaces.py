"""Uncertain spaces by physical gap position, holding line and left class fixed."""
from collections import Counter, defaultdict
from itertools import combinations
from math import fsum, isclose
from pathlib import Path
from random import Random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t418d2_margin_squeeze_page as legacy
import t663_lines as lines
from t636_roles import row, table

gc = lines.gc
ROOT = Path(__file__).resolve().parents[1] / "results"
CLASSES = ("o", "closer", "other")


def mh(cells):
    num, den = [], []
    for a, b, c, d in cells:
        n = a+b+c+d
        if n:
            num.append(a*d/n)
            den.append(b*c/n)
    return fsum(num)/fsum(den) if fsum(den) else float("inf")


def reference(path, mutation):
    gaps = legacy.pgaps(legacy.full_lines(path))
    cells = defaultdict(lambda: [0]*4)
    for _, pos, _, context, marked in gaps:
        if pos == "k2":
            continue
        cells[context if mutation != "context" else None][2*(pos == "mid")+int(not marked)] += 1
    values = list(cells.values())
    total = tuple(map(sum, zip(*values)))
    adjusted = mh(values)
    table("Original ZL3b selection", "Gaps Strata Last-marked Last-plain Mid-marked Mid-plain Crude Adjusted")
    row(len(gaps), len(values), *total, f"{mh([total]):.6f}", f"{adjusted:.6f}")
    if len(gaps) != 19465 or abs(adjusted-2.24) > .05:
        raise ValueError("original ZL control failed")


def gaps(words, seps, start):
    if len(words) != len(seps):
        raise ValueError("separator misalignment")
    pairs = []
    for j in range(start+1, len(words)):
        if not words[j-1] or not words[j] or seps[j] not in (".", ","):
            continue
        glyph = lines.glyphs(words[j-1])[-1]
        k = 0 if glyph == "o" else 1 if glyph in set("ynrlmsg") else 2
        pairs.append((len(words)-j, k, seps[j] == ","))
    return pairs


def read(name, path):
    mapping = gc.mapping.tables()["GC"] if name == "GC2a" else None
    hdr, tokens = lines.read(path, mapping)
    _, loci = gc.iv.read(path)
    counts = Counter()
    records = []
    for loc in loci:
        counts["all"] += loc["seps"].count(",")
        counts["raw"] += loc["raw"].count(",")
        if loc["ltype"].startswith("P"):
            counts["P"] += loc["seps"].count(",")
    if counts["P"] != {"ZL3b": 2460, "GC2a": 2242}[name]:
        raise ValueError("T442a paragraph inventory differs")
    for section in "AB":
        vocab, blocks = Counter(), []
        previous = None
        for loc in loci:
            page = loc["page"]
            if hdr[page].get("L") != section or not loc["ltype"].startswith("P"):
                continue
            if page != previous or loc["pstart"]:
                blocks.append((page, [], []))
            w = tokens[page, loc["num"]]
            vocab.update(x for x in w[1:-1] if x)
            blocks[-1][1].append(("", w))
            blocks[-1][2].append(loc["seps"])
            previous = None if loc["pend"] else page
        retained = [[], []]
        for page, block, separators in blocks:
            remove = [bool(lines.boundary(block, i, vocab)[1]) for i in range(len(block))]
            for i, (_, w) in enumerate(block):
                final = i == len(block)-1
                if not w or not w[-1] or sum(bool(x) for x in w[remove[i]:]) < 4:
                    continue
                if not final and (remove[i+1] or not block[i+1][1] or not block[i+1][1][0]):
                    continue
                pairs = gaps(w, separators[i], int(remove[i]))
                retained[final].append((page, tuple(len(lines.glyphs(x)) for x in w[remove[i]:] if x)))
                records.append((section, final, pairs))
        check = lines.collect([(p, b, vocab) for p, b, _ in blocks], False)
        for k in (0, 1):
            if retained[k] != [(p, w) for p, w, _, _ in check[k]]:
                raise ValueError("eligible line inventory differs")
        key = name + "-" + section
        prefix = f"| {key} | Main | {len(retained[0])} |"
        suffix = f"| {key} | Final | {len(retained[1])} |"
        prior = (ROOT / "t667/tables.md").read_text()
        if prefix not in prior or suffix not in prior:
            raise ValueError("T667 counts differ")
        counts[section] = len(retained[0])
        counts[section+"-end"] = len(retained[1])
    # The earlier reader accepts numeric folios only. Audit the other locus IDs separately.
    for line in path.read_text().splitlines():
        if line.startswith("<f") and "," in line.partition(">")[0] and not gc.iv.LOCUS.match(line):
            if not line.startswith("<fRos."):
                raise ValueError("unexpected nonnumeric folio")
            counts["ros"] += line.partition(">")[2].count(",")
    row(name, counts["raw"]+counts["ros"], counts["ros"], *(counts[k] for k in ("raw", "all", "P", "A", "B", "A-end", "B-end")))
    return records


class Exchange:
    def __init__(self, records, position):
        self.n, self.marked, self.targets = [0]*3, [0]*3, [0]*3
        self.mobile, self.fixed = [], [0]*3
        self.source = records
        self.position = position
        for pairs in records:
            local, flags = Counter(), Counter()
            target = None
            for j, k, flag in pairs:
                self.n[k] += 1
                local[k] += 1
                self.marked[k] += int(flag)
                flags[k] += int(flag)
                if j == position:
                    if target is not None:
                        raise ValueError("multiple targets in line")
                    target = k
            if target is None:
                continue
            k = target
            self.targets[k] += 1
            if 0 < flags[k] < local[k]:
                self.mobile.append((k, flags[k], local[k]))
            else:
                self.fixed[k] += int(flags[k] > 0)

    def cells(self, hits):
        for n, m, t, a in zip(self.n, self.marked, self.targets, hits):
            yield a, t-a, m-a, n-t-m+a

    def odds(self, hits):
        return mh(self.cells(hits))

    def draw(self, rng):
        return [int(rng.randrange(n) < m) for _, m, n in self.mobile]

    def hits(self, bits):
        values = self.fixed.copy()
        for bit, (k, _, _) in zip(bits, self.mobile, strict=True):
            values[k] += bit
        return values

    def distribution(self):
        r = Random(680)
        return [self.odds(self.hits(self.draw(r))) for _ in range(10000)]

    def observed(self):
        a = [0]*3
        for pairs in self.source:
            for j, k, flag in pairs:
                if j == self.position:
                    a[k] += int(flag)
        return a

    def plant(self, bits, rng):
        hits = self.hits(bits)
        before = self.odds(hits)
        sign = 1 if before < 2 else -1
        ids = [i for i, value in enumerate(bits) if value == (sign < 0)]
        rng.shuffle(ids)
        for steps, i in enumerate(ids, 1):
            if before == 2:
                return before, steps-1, True
            # A mobile target always has an opposite mark in its own line and class.
            hits[self.mobile[i][0]] += sign
            after = self.odds(hits)
            if (after-2)*sign >= 0:
                if abs(before-2) <= abs(after-2):
                    return before, steps-1, True
                return after, steps, True
            before = after
        return before, len(ids), before == 2


def tail(draws, value):
    return (1+sum(v >= value for v in draws))/(1+len(draws))


def verdict(odds, p):
    if odds >= 1.5 and p < .01:
        return "replicates"
    if odds < 1.2 or p > .05:
        return "no crowding"
    return "undecided"


def fixtures(mutation):
    if not isclose(mh([(3, 1, 2, 4), (1, 2, 2, 3)]), 2.25 if mutation != "odds" else 1):
        raise ValueError("odds fixture failed")
    words = ["o", "ch", None, "dy", "or", "y", "s"]
    seps = ["", ",", ".", ".", "-", ",", "."]
    result = gaps(words, seps, 0)
    if mutation == "gap":
        result.append((4, 2, True))
    if result != [(6, 0, True), (2, 1, True), (1, 1, False)] or gaps(words, seps, 1) != result[1:]:
        raise ValueError("separator fixture failed")
    test = [(4, 0, False), (3, 1, True), (2, 1, False), (1, 1, True)]
    other = [(2, 1, False), (1, 1, False)]
    x = Exchange([test, other], 1)
    if x.mobile != [(1, 2, 3)] or x.observed() != [0, 1, 0]:
        raise ValueError("class or line leakage")
    direct = sorted(mh([(int(1 in choice), 2-int(1 in choice), 2-int(1 in choice), 1+int(1 in choice))])
                    for choice in combinations((1, 2, 3), 2))
    _, m, n = x.mobile[0]
    values = sorted(x.odds(x.hits([int(i < m)])) for i in range(n))
    if mutation == "exchange":
        values.pop()
    if direct != values:
        raise ValueError("enumerated exchange mismatch")
    y = Exchange([[(1, 1, False), (2, 1, True)]]*20, 1)
    value, steps, reached = y.plant([0]*20 if mutation == "plant" else [0]*10+[1]*10, Random(680))
    if not reached or steps != 2 or not isclose(value, 2.25):
        raise ValueError("target transfer failed")


def control(x, draws):
    rng = Random(1680)
    false = found = 0
    table("GC2a controls", "Trial Base-OR Base-p Swaps Bracketed Plant-OR Plant-p Detected")
    for i in range(1, 21):
        bits = x.draw(rng)
        base = x.odds(x.hits(bits))
        p = tail(draws, base)
        value, moves, reached = x.plant(bits, rng)
        q = tail(draws, value)
        ok = reached and verdict(value, q) == "replicates"
        false += p < .01
        found += ok
        row(i, f"{base:.6f}", f"{p:.6f}", moves, reached, f"{value:.6f}", f"{q:.6f}", ok)
    print(f"\nUnplanted p below .01 in {false}/20. Recovered {found}/20 plants.")
    if false > 1 or found < 18:
        raise SystemExit("GC2a controls failed")


def report(data, test, draws):
    import numpy as np
    details = []
    table("Position tests", "Reading Lines Section Position Target Marked Rate Others Marked Rate Mobile OR Null-mean P2.5 P97.5 Upper-p")
    for name, records in data.items():
        for final, group in [(False, "AB"), (False, "A"), (False, "B"), (True, "AB"), (True, "A"), (True, "B")]:
            selected = [g for lg, end, g in records if lg in group and end == final]
            for j in (1, 2):
                primary = name == "GC2a" and not final and group == "AB" and j == 1
                x = test if primary else Exchange(selected, j)
                null = draws if primary else x.distribution()
                hits = x.observed()
                cells = list(x.cells(hits))
                a, b, c, d = map(sum, zip(*cells))
                ratio = x.odds(hits)
                p = tail(null, ratio)
                tag = (name, "final" if final else "continuing", group, j)
                row(*tag, a+b, a, f"{a/(a+b):.4%}", c+d, c, f"{c/(c+d):.4%}", len(x.mobile),
                    f"{ratio:.6f}", f"{fsum(null)/len(null):.6f}",
                    *(f"{v:.6f}" for v in np.percentile(null, [2.5, 97.5])), f"{p:.6f}")
                for k, cell in zip(CLASSES, cells):
                    details.append((*tag, k, *cell))
                if primary:
                    decision = verdict(ratio, p)
    print(f"\nGC2a continuing lines, final gap · {decision}.")
    table("Counts by left class", "Reading Lines Section Position Class Target-marked Target-plain Other-marked Other-plain")
    for detail in details:
        row(*detail)


def main(repo, dl, mutation):
    print("# T680 · Uncertain spaces by gap position")
    fixtures(mutation)
    gc.shares.old.vx.setup(repo, dl)
    path = repo / "voynich_20261028/data/ZL3b-n.txt"
    reference(path, mutation)
    table("Native comma inventory and retained lines", "Reading File-text Rosette Raw-locus All-separators P-separators A B A-final B-final")
    data = {"ZL3b": read("ZL3b", path), "GC2a": read("GC2a", dl / "ivtff/GC2a-n.txt")}
    test = Exchange([g for _, final, g in data["GC2a"] if not final], 1)
    draws = test.distribution()
    control(test, draws)
    if "--controls" not in sys.argv:
        report(data, test, draws)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[4]),
         next((a.split("=")[1] for a in sys.argv if a.startswith("--mutate=")), ""))
