"""Test uncertain spaces inside comma-linked groups on later continuing lines."""
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from io import StringIO
from itertools import combinations
from math import ceil, inf, isclose, isnan
from pathlib import Path
from random import Random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t680_spaces as gaps
import t704_first as first
from t636_roles import row, table

ROOT = gaps.ROOT / "t711"
CLASSES = ("y+t", "y", "t", "o", "d", "q", "ch", "s")


def check(ok, why):
    if not ok:
        raise ValueError(why)


def joined(words, seps):
    check(len(words) == len(seps), "separator length")
    tokens = []
    for w, sep in zip(words, seps):
        if not tokens or sep != ",":
            tokens.append(([], set()))
        glyphs, marks = tokens[-1]
        if sep == "," and glyphs:
            marks.add(len(glyphs))
        glyphs.extend(first.lines.glyphs(w) if w else [None])
    return tokens


def events(tokens, fault=""):
    for j, (g, marked) in enumerate(tokens):
        if None in g or (j == len(tokens)-1 and fault != "last"):
            continue
        for after in (1, 2):
            if len(g) > after:
                yield g[0], after, j == 0, after in marked


def samples(repo, dl):
    refs = (ROOT.parent / "t704/tables.md").read_text()
    records = defaultdict(list)
    for key, blocks in first.lines.voynich(repo, dl):
        name, lang = key.split("-")
        if name == "IT2a":
            continue
        if lang == "A":
            path = (dl / "ivtff/GC2a-n.txt" if name == "GC2a"
                    else repo / "voynich_20261028/data/ZL3b-n.txt")
            hdr, loci = gaps.gc.iv.read(path)
            mapping = gaps.gc.mapping.tables()["GC"] if name == "GC2a" else None
            _, text = first.lines.read(path, mapping)
            check(sum(r["seps"].count(",") for r in loci if r["ltype"].startswith("P"))
                  == {"ZL3b": 2460, "GC2a": 2242}[name], "T680 separator totals")
        source = iter(r for r in loci if r["ltype"].startswith("P") and hdr[r["page"]].get("L") == lang)
        actual = []
        for page, block, vocab in blocks:
            roles = [first.lines.boundary(block, j, vocab) for j in range(len(block))]
            for j, (_, words) in enumerate(block):
                loc = next(source)
                check(page == loc["page"] and words == text[page, loc["num"]], "locus alignment")
                start, remove = roles[j]
                if start or j == len(block)-1 or any(roles[j+1]):
                    continue
                following = block[j+1][1]
                cut = int(bool(remove))
                kept = words[cut:]
                if (not following or not following[0] or not kept or not kept[0] or not kept[-1]
                        or sum(map(bool, kept)) < 4):
                    continue
                actual.append((page, tuple(len(first.lines.glyphs(w)) for w in kept if w)))
                records[name].append((page, joined(kept, loc["seps"][cut:])))
        expected = first.adjust(list(first.annotate(blocks)), "ii")[0]
        check(next(source, None) is None and actual == expected, "T704 ii sample")
        check(f"| {key} | ii | {len(set(p for p, _ in actual))} | {len(actual)} |" in refs,
              "published T704 inventory")
    return records


def pools(records, label, after):
    eligible = label.split("+")
    groups = defaultdict(list)
    for page, tokens in records:
        for g, pos, target, marked in events(tokens):
            if g in eligible and pos == after:
                groups[page].append((target, marked))
    return groups


def margins(groups):
    return [(len(items), sum(t for t, _ in items), sum(m for _, m in items))
            for items in groups.values()]


def cells(sizes, hits):
    return [(a, t-a, m-a, n-t-m+a) for (n, t, m), a in zip(sizes, hits, strict=True)]


def draw(sizes, rng):
    # Sampling the marked slots or the exposed slots gives the same overlap law.
    return [sum(i < max(t, m) for i in rng.sample(range(n), min(t, m)))
            if min(t, m) > 0 and max(t, m) < n else min(t, m) for n, t, m in sizes]


def mobile(sizes):
    return [(n, t, m) for n, t, m in sizes if 0 < t < n and 0 < m < n]


def null(sizes):
    active = mobile(sizes)
    rng = Random(711)
    return [gaps.mh(cells(active, draw(active, rng))) for _ in range(10000)] if active else []


def plant(sizes, hits, rng, fault=""):
    before = gaps.mh(cells(sizes, hits))
    sign = 1 if before < 2 else -1
    ids = []
    for i, ((n, t, m), a) in enumerate(zip(sizes, hits)):
        room = min(t, m)-a if sign == 1 else a-max(0, m+t-n)
        ids.extend([i]*room)
    rng.shuffle(ids)
    for j, i in enumerate(ids, 1):
        if before == 2:
            return before, j-1, True
        hits[i] += sign
        after = gaps.mh(cells(sizes, hits))
        if (after-2)*sign >= 0:
            if (abs(before-2) <= abs(after-2)) != (fault == "plant"):
                hits[i] -= sign
                return before, j-1, True
            return after, j, True
        before = after
    return before, len(ids), before == 2


def fixture(fault):
    gaps.fixtures(None)
    words = ("y", "ch", "r", None, "t", "cho", "ty", "o")
    tokens = joined(words, ("", ",", ",", ".", ",", "-", ".", ","))
    if fault == "join":
        tokens[0][1].clear()
    check(list(events(tokens, fault)) == [("y", 1, True, True), ("y", 2, True, True),
                                          ("ch", 1, False, False)], "joined positions")
    sizes = [(5, 2, 2)]
    direct = []
    for marked in combinations(range(5), 2):
        v = [0]*4
        for i in range(5):
            v[2*(i >= 2)+int(i not in marked)] += 1
        direct.append(gaps.mh([v]))
    algebra = [gaps.mh(cells(sizes, [sum(i < 2 for i in subset)])) for subset in combinations(range(5), 2)]
    if fault == "exchange":
        algebra.pop()
    check(sorted(direct) == sorted(algebra), "page exchange")
    check(plant([(20, 10, 10)], [3], Random(711), fault) == (2.25, 3, True), "nearest crossing")


def gate(data):
    print("# Power on exchanged page margins")
    trials, result = [], {}
    table("Detection", "Reading Lines Pages Informative Target-reached False Hits Testable")
    for name, records in data.items():
        sizes = margins(pools(records, "y+t", 1))
        active = mobile(sizes)
        draws = null(sizes)
        rng = Random(1711)
        false = reached = hit = 0
        for i in range(20):
            hits = draw(active, rng)
            unplanted = gaps.mh(cells(active, hits))
            p0 = gaps.tail(draws, unplanted)
            value, n, ok = plant(active, hits, rng)
            check(all(min(r) >= 0 for r in cells(active, hits))
                  and gaps.mh(cells(active, hits)) == value, "plant margins")
            p = gaps.tail(draws, value)
            trials.append((name, i+1, f"{unplanted:.6f}", f"{p0:.5f}", n, ok, f"{value:.6f}", f"{p:.5f}"))
            false += p0 < .05
            reached += ok
            hit += ok and p < .05
        result[name] = hit >= 16, draws
        row(name, len(records), len(sizes), len(active), reached, false, hit, "yes" if hit >= 16 else "no")
    table("Controls", "Reading Trial Base-OR Base-p Swaps Bracket Plant-OR Plant-p")
    for values in trials:
        row(*values)
    return result


def interval(rows):
    rng = Random(2711)
    draws = []
    for _ in range(2000):
        sample = rng.choices(rows, k=len(rows))
        if not any((a+b)*(a+c)*(b+d)*(c+d) for a, b, c, d in sample):
            continue
        draws.append(gaps.mh(sample))
    if not draws:
        return float("nan"), float("nan"), 2000
    draws.sort()
    return draws[ceil(.025*len(draws))-1], draws[ceil(.975*len(draws))-1], 2000-len(draws)


def verdict(testable):
    if not testable:
        return "untestable"
    if len(testable) == 2 and all(v > 1 and p < .05 for v, p, lo, hi in testable):
        return "gap"
    if all(v < 1.5 and lo <= 1 <= hi for v, p, lo, hi in testable):
        return "no gap"
    return "mixed"


def check_ci(fault):
    known = [(3, 1, 2, 4)]
    lo, hi, omitted = interval(known)
    check(isclose(lo, 6., rel_tol=1e-14) and lo == hi and omitted == 0, "constant pages")
    check(interval([(0, 1, 0, 3)])[2] == 2000, "uninformative pages")
    a = (2., .01, 1.1, 2.7)
    b = (1.1, .4, 1., 1.4)
    check([verdict(x) for x in ([], [a], [a, a], [b, b], [b, a])] ==
          ["untestable", "mixed", "gap", "no gap", "mixed"], "decision rule")
    if fault == "ci":
        known[0] = (3, 1, 1, 4)
    check(isclose(interval(known)[0], 6., rel_tol=1e-14), "page endpoint")


def fmt(v):
    return "—" if isnan(v) else f"{v:.6f}"


def score(data, controls):
    print("# Uncertain joins by initial and position")
    table("Page-stratified odds", "Reading Initial After Pages Informative First-marked First-total First-rate "
          "Internal-marked Internal-total Internal-rate OR Low High Omitted Upper-p")
    deciding = []
    for name, records in data.items():
        for after in (1, 2):
            for label in CLASSES:
                groups = pools(records, label, after)
                sizes = margins(groups)
                primary = label == "y+t" and after == 1
                draws = controls[name][1] if primary else null(sizes)
                hits = [sum(a and b for a, b in v) for v in groups.values()]
                values = cells(sizes, hits)
                direct = []
                for v in groups.values():
                    tally = Counter(v)
                    direct.append(tuple(tally[t, m] for t in (True, False) for m in (True, False)))
                check(values == direct and values, "page cell mismatch")
                a, b, c, d = map(sum, zip(*values))
                odds = gaps.mh(values) if draws else float("nan")
                p = gaps.tail(draws, odds) if draws else float("nan")
                lo, hi, lost = interval(values)
                if primary and controls[name][0]:
                    deciding.append((odds, p, lo, hi))
                row(name, label, after, len(sizes), len(mobile(sizes)), a, a+b, f"{a/(a+b):.3%}" if a+b else "—",
                    c, c+d, f"{c/(c+d):.3%}" if c+d else "—", fmt(odds), fmt(lo), fmt(hi), lost, fmt(p))
                sys.stdout.flush()
    print(f"\n**Decision · {verdict(deciding)}**")


if __name__ == "__main__":
    fault = next((arg[9:] for arg in sys.argv if arg.startswith("--mutate=")), "")
    mode = sys.argv[5]
    fixture(fault)
    check_ci(fault)
    if mode == "fixture":
        sys.exit(0)
    data = samples(Path(sys.argv[1]), Path(sys.argv[4]))
    if mode == "gate":
        gate(data)
    elif mode == "score":
        with redirect_stdout(StringIO()) as buf:
            controls = gate(data)
        check(buf.getvalue() == (ROOT / "gate.md").read_text(), "gate changed")
        score(data, controls)
    else:
        raise ValueError(mode)
