"""Exchange lower line openings within a paragraph position and compare the seven pairs."""
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from fractions import Fraction
from io import StringIO
from itertools import permutations, product
from pathlib import Path
from random import Random
from statistics import mean, pstdev
import sys
from tempfile import TemporaryDirectory

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t658_screen as screen
from t637_openings import iv, mapping, shares
from t636_roles import row, table, lines_from, headers, original
from t661_check import REFERENCE

ROOT = Path(__file__).resolve().parents[1] / "results/t707"
LINKS = "yo yd oq dq sq qC qH".split()
PARTS = ("1→2", "2→3", "Middle", "Last")
NEXT = {a: "".join(b for x, b in LINKS if x == a) for a in screen.NAME}
N = 10000


def require(ok, why):
    if not ok:
        raise ValueError(why)


def load(path):
    rows, hdr = lines_from(path), headers(path)
    data = []
    for lang in "AB":
        for p in original.T.build(rows, lang, hdr):
            text = "".join(screen.classify(line[0][0]) for line in p["lines"])
            data.append((lang, p["sec"] or "?", p["page"], text))
    require([p[-1] for p in data] == screen.load(path, False), "opening stream changed")
    return data


def readings(repo, dl):
    shares.old.vx.setup(repo, dl)
    for key in ("ZL3b", "IT2a"):
        yield key, load(repo / "voynich_20261028/data" / f"{key}-n.txt")
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "gc.txt"
        iv.render(dl / "ivtff/GC2a-n.txt", mapping.tables()["GC"], path)
        yield "GC2a", load(path)


def edges(data, fault=""):
    out = {part: [] for part in PARTS}
    for lang, sec, page, text in data:
        for i in range(1, len(text)):
            part = PARTS[i-1] if i < 3 else ("Last" if i == len(text)-1 else "Middle")
            if fault == "role" and i == len(text)-1:
                part = "Last"
            out[part].append((lang, sec, page, text[i-1], text[i]))
    return out


def blind(records):
    top, bottom = defaultdict(list), defaultdict(list)
    for lang, sec, _, a, b in records:
        top[lang, sec].append(a)
        bottom[lang, sec].append(b)
    return [(k, sorted(top[k]), sorted(bottom[k])) for k in sorted(top)]


def expected(groups, fault=""):
    result = Counter()
    for _, upper, lower in groups:
        u, v = Counter(upper), Counter(lower)
        for a, b in LINKS:
            result[a+b] += Fraction(u[a]*v[b], len(upper) + int(fault == "mean"))
    return result


def total(pools):
    return sum(b in NEXT[a] for _, upper, lower in pools for a, b in zip(upper, lower, strict=True))


def exchange(pools, rng):
    out = []
    for key, top, bottom in pools:
        lower = bottom.copy()
        rng.shuffle(lower)
        out.append((key, top, lower))
    return out


def null(pools, rng):
    result = []
    for _ in range(N):
        a = b = 0
        for (lang, _), upper, lower in exchange(pools, rng):
            hits = sum(y in NEXT[x] for x, y in zip(upper, lower))
            if lang == "A":
                a += hits
            else:
                b += hits
        result.append((a+b, a, b))
    return dict(zip(("AB", "A", "B"), zip(*result)))


def pvalue(values, n):
    return (1 + sum(x >= n for x in values))/(len(values)+1)


def threshold(values):
    cut = sorted(values)[-500]+1
    require(pvalue(values, cut) < .05 <= pvalue(values, cut-1), "wrong significance cutoff")
    return cut


def plant(groups, rng, goal, fault=""):
    current = total(groups)
    while current != goal:
        direction = 1 if current < goal else -1
        options = []
        # Equal pairs of letters are interchangeable when looking for a swap.
        for _, upper, lower in groups:
            slots = {}
            for i, pair in enumerate(zip(upper, lower)):
                slots.setdefault(pair, i)
            for (a, b), i in slots.items():
                for (x, y), j in slots.items():
                    if i >= j or a == x or b == y:
                        continue
                    change = (y in NEXT[a]) + (b in NEXT[x]) - (b in NEXT[a]) - (y in NEXT[x])
                    if 0 < direction*change <= abs(goal-current):
                        options.append((lower, i, j, change))
        if not options:
            return False
        lower, i, j, change = rng.choice(options)
        lower[i], lower[j] = lower[j], lower[i]
        current += change
    require(total(groups) == goal + int(fault == "plant"), "target mismatch")
    return True


def fixture(fault):
    screen.fixture(False)
    toy = [("A", "S", "f", "yodqCH"[:m]) for m in range(1, 7)]
    parts = edges(toy, fault)
    require([len(v) for v in parts.values()] == [5, 4, 3, 3], "role counts")
    require(["".join(r[-2:]) for r in parts["Middle"]] == ["dq", "dq", "qC"], "middle edges")
    groups = [(("A", "S"), list("oydq"), list("oqHC")), (("B", "S"), list("ys"), list("qo"))]
    cases = [total([(key, upper, perm) for (key, upper, _), perm in zip(groups, perms)])
             for perms in product(*(permutations(r[-1]) for r in groups))]
    require(sum(expected(groups, fault).values()) == Fraction(sum(cases), len(cases)), "null mean")
    rng = Random(707)
    worked = exchange(groups, rng)
    require(plant(worked, rng, 4, fault), "toy target unreachable")
    require(all(sorted(g[-1]) == sorted(h[-1]) for g, h in zip(groups, worked)), "changed inventory")
    require(threshold([3]*9500 + [7]*500) == 8, "tied cutoff")


def control(records):
    rng = Random(707)
    groups = blind(records)
    exact = sum(expected(groups).values())
    draws = null(groups, rng)
    values = draws["AB"]
    sd = pstdev(values)
    require(abs(mean(values)-float(exact)) <= 4*sd/N**.5 + 1e-12, "exchange mean differs")
    goal = round(Fraction(137, 100)*exact)
    cut = threshold(values)
    hit = reached = false = 0
    for _ in range(20):
        base = exchange(groups, rng)
        false += pvalue(values, total(base)) < .05
        ok = plant(base, rng, goal)
        require(all(upper == a and sorted(lower) == b for (_, upper, lower), (_, a, b)
                    in zip(base, groups, strict=True)), "inventory changed")
        reached += ok
        hit += ok and pvalue(values, total(base)) < .05
    return (len(records), f"{float(exact):.5f}", f"{mean(values):.5f}", f"{sd:.5f}",
            goal, cut, f"{goal-cut:+d}", f"{pvalue(values, goal):.5f}", reached, false, hit,
            "yes" if hit >= 16 else "no"), draws


def gate(data):
    print("# Gate on exchanged lower openings")
    print("\nCut is the smallest count significant at .05. Margin is target minus cut."
          " Reached, false calls and hits are out of 20.\n")
    row(*"Reading Position Edges Exact-E Mean SD Target Cut Margin Target-p Reached False Hits Testable".split())
    row(*(["---"]*14))
    store = {}
    for name, paras in data.items():
        for part, records in edges(paras).items():
            summary, draws = control(records)
            row(name, part, *summary)
            store[name, part] = summary[-1] == "yes", draws
            sys.stdout.flush()
    return store


if __name__ == "__main__":
    mode = sys.argv[5]
    fault = next((a[9:] for a in sys.argv if a.startswith("--mutate=")), "")
    fixture(fault)
    if mode == "fixture":
        sys.exit(0)
    data = dict(readings(Path(sys.argv[1]), Path(sys.argv[4])))
    if mode == "gate":
        gate(data)
    elif mode == "score":
        with redirect_stdout(StringIO()) as buf:
            controls = gate(data)
        require(buf.getvalue() == (ROOT / "gate.md").read_text(), "frozen gates differ")
        score(data, controls)
    else:
        raise ValueError(mode)
