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


def counts(records):
    return Counter(a+b for _, _, _, a, b in records if a+b in LINKS)


def bootstrap(records, pages, weights, fault=""):
    # Recompute both margins in each stratum after drawing whole pages.
    groups = defaultdict(list)
    for lang, sec, page, a, b in records:
        groups[lang, sec].append((pages[page], a, b))
    obs = np.zeros(len(weights))
    exp = np.zeros(len(weights))
    for group in groups.values():
        ids = sorted({p for p, _, _ in group})
        index = {p: j for j, p in enumerate(ids)}
        stats = np.zeros((len(ids), 16), dtype=np.int64)
        for p, a, b in group:
            stats[index[p]] += [1, int(a+b in LINKS)] + [a == x for x, _ in LINKS] + [b == y for _, y in LINKS]
        summed = weights[:, ids] @ stats
        obs += summed[:, 1]
        exp += (summed[:, 2:9]*summed[:, 9:]).sum(axis=1) / np.maximum(1, summed[:, 0])
    if fault == "page":
        exp[1] += 1
    # Check the unchanged inventory and the first resample against literal duplication.
    for i in (0, 1):
        sample = [r for r in records for _ in range(weights[i, pages[r[2]]])]
        direct = float(sum(expected(blind(sample)).values()))
        require(obs[i] == sum(counts(sample).values()) and abs(exp[i]-direct) < 1e-8, "page multiplicity")
    ok = exp[1:] > 0
    lo, hi = np.percentile(obs[1:][ok]/exp[1:][ok], [2.5, 97.5])
    return lo, hi, int((~ok).sum())


def decision(bounds):
    if "Middle" not in bounds:
        return "untestable"
    low, high = bounds["Middle"]
    if "1→2" in bounds and bounds["1→2"][0] > high:
        return "front-loaded"
    if all(a <= high and b >= low for a, b in bounds.values()):
        return "even"
    return "mixed"


def check_pages(fault):
    toy = edges([("A", "H", "p1", "yo"), ("A", "H", "p1", "so"),
                 ("A", "H", "p2", "oq")])["1→2"]
    bootstrap(toy, {"p1": 0, "p2": 1}, np.array([[1, 1], [2, 0], [0, 2]]), fault)
    ref = {"Middle": (1., 2.)}
    require([decision({**ref, "1→2": x}) for x in ((2., 3.), (2.1, 3.), (.1, .9))]
            == ["even", "front-loaded", "mixed"] and decision({}) == "untestable", "interval decision")


def compare(name, paras):
    across = [(lang, sec, page, a[-1], b[0])
              for (lang, sec, page, a), (lg, _, pg, b) in zip(paras, paras[1:])
              if (lang, page) == (lg, pg)]
    pages = {r[2] for r in across}
    inside = [r for r in edges(paras)["1→2"] if r[2] in pages]
    values = []
    for records in (across, inside):
        observed = sum(counts(records).values())
        exp = float(sum(expected(blind(records)).values()))
        values.append((len(records), observed, exp, observed/exp))
    (n, o, e, ratio), (_, _, _, first) = values
    target = {"ZL3b": (23, 19.1, 1.20, 2.23), "IT2a": (27, 19.9, 1.36, 2.60)}
    require((o, round(e, 1), round(ratio, 2), round(first, 2)) == target[name],
            f"{name} cross-break mismatch {values}")
    for label, (n, o, e, ratio) in zip(("Cross-break", "1→2 on break pages"), values):
        row(name, label, n, o, f"{e:.5f}", f"{ratio:.5f}", f"{o/n:.3%}", f"{e/n:.3%}")


def score(data, controls):
    print("# Opening pairs by paragraph position")
    table("T705 comparison", "Reading Scope Edges O E O/E Observed-share Expected-share")
    for name in ("ZL3b", "IT2a"):
        compare(name, data[name])
    rows, details = [], []
    for name, paras in data.items():
        parts = edges(paras)
        seen = sum((counts(r) for r in parts.values()), Counter())
        require(tuple(seen[k] for k in LINKS) == REFERENCE[name], "T658 totals differ")
        bounds = {}
        for lang in ("AB", "A", "B"):
            pages = {p: i for i, p in enumerate(sorted({p for lg, _, p, _ in paras if lg in lang}))}
            rng = Random(1707)
            w = [np.ones(len(pages), dtype=np.int64)]
            for _ in range(2000):
                w.append(np.bincount(rng.choices(range(len(pages)), k=len(pages)), minlength=len(pages)))
            weights = np.stack(w)
            for part, records in parts.items():
                subset = [r for r in records if r[0] in lang]
                ok, draws = controls[name, part]
                observed, exp = counts(subset), expected(blind(subset))
                o, e = sum(observed.values()), float(sum(exp.values()))
                lo, hi, lost = bootstrap(subset, pages, weights)
                if lang == "AB" and ok:
                    bounds[part] = lo, hi
                status = ("yes" if ok else "no") if lang == "AB" else "beside"
                rows.append((name, lang, part, status, len(subset), o, f"{e:.5f}", f"{o/e:.5f}",
                             f"{lo:.5f}", f"{hi:.5f}", lost, f"{pvalue(draws[lang], o):.5f}",
                             f"{o/len(subset):.3%}", f"{e/len(subset):.3%}"))
                for k in LINKS:
                    ratio = f"{float(observed[k]/exp[k]):.5f}" if exp[k] else "—"
                    details.append((name, lang, part, "→".join(screen.NAME[c] for c in k),
                                    observed[k], f"{float(exp[k]):.5f}", ratio,
                                    f"{observed[k]/len(subset):.3%}", f"{float(exp[k])/len(subset):.3%}"))
        if name == "ZL3b":
            print(f"\n**ZL decision · {decision(bounds)}** on " + ", ".join(bounds) + ".")
    table("Positions", "Reading Scope Position Testable Edges O E O/E Low High Undefined-draws Upper-p Observed-share Expected-share")
    for record in rows:
        row(*record)
    table("Individual pairs", "Reading Scope Position Pair O E O/E Observed-share Expected-share")
    for record in details:
        row(*record)


if __name__ == "__main__":
    mode = sys.argv[5]
    fault = next((a[9:] for a in sys.argv if a.startswith("--mutate=")), "")
    fixture(fault)
    check_pages(fault)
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
