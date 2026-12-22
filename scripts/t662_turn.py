"""T662. Does the opening tie cross a page turn? Plan: results/t662/plan.md.

Usage: t662_turn.py REPO BIBLES SCRIPTS DL OUTDIR gate|score|report [READING,...]
READING is ZL3b, IT2a or GC2a (GC2a through T637's adapter).
"""
import json
import math
import re
import sys
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from io import StringIO
from itertools import permutations
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory

ARGS = sys.argv[:]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.argv = ARGS[:5]
import t442_ivtff as iv  # noqa: E402
import t442_load as mapping  # noqa: E402
import t637_openings as t637  # noqa: E402
from t635_adjacent import headers, lines_from  # noqa: E402
sys.argv = ARGS

DRAWS, FRESH, GATE_HITS, GATE_P = 10000, 20, 16, .01
SEVEN = {("y", "o"), ("y", "d"), ("o", "q"), ("d", "q"), ("s", "q"), ("q", "ch"), ("q", "sh")}
# T658 (fcdec0b, results/t658/tables.md): forward count and exact expectation of the seven pairs, in file order
# y>o, y>d, o>q, d>q, s>q, q>ch, q>sh
T658 = {
    "ZL3b": [(94, 73.884380), (114, 89.069491), (130, 93.410137), (119, 87.425266), (75, 59.508787),
             (63, 37.105852), (52, 31.810093)],
    "GC2a": [(93, 71.091820), (107, 85.754447), (128, 92.977954), (115, 87.545757), (74, 57.015189),
             (62, 38.667158), (50, 32.418393)],
    "IT2a": [(90, 69.523118), (110, 85.503180), (134, 95.748665), (123, 90.302147), (76, 59.025379),
             (62, 35.752610), (53, 32.812960)],
}
READINGS = ("ZL3b", "IT2a", "GC2a")
MUTATE = "--mutate=foldout" in ARGS


def page_lines(path):
    """Pages in file order: name -> paragraph-text lines as (first glyph, starts a paragraph)."""
    rows = lines_from(path)
    pages = {name: [] for name in headers(path)}
    for _, page, words, start, _ in rows:
        pages[page].append((words[0][0], bool(start)))
    return pages


def adjacent_within(pages):
    return sum(1 for lines in pages.values() for _, start in lines[1:] if not start)


def pairs_of(pages):
    """Page-turn pairs: (class, upper glyph, lower glyph, role of the lower line, page above, page below)."""
    names = list(pages)
    out = []
    for a, b in zip(names, names[1:]):
        if (not MUTATE and (re.search(r"\d$", a) or re.search(r"\d$", b))) or not pages[a] or not pages[b]:
            continue
        n_a, n_b = int(re.match(r"f(\d+)", a)[1]), int(re.match(r"f(\d+)", b)[1])
        sa, sb = a.rstrip("0123456789")[-1], b.rstrip("0123456789")[-1]
        if sa == "v" and sb == "r" and n_b > n_a:
            kind = "facing"
        elif sa == "r" and sb == "v" and n_a == n_b:
            kind = "turned"
        else:
            continue
        lines = pages[b]
        role = "first" if len(lines) > 1 and not lines[1][1] else "only"
        out.append((kind, pages[a][-1][0], lines[0][0], role, a, b))
    return out


def fixture():
    text = "\n".join([
        "<f1r> <! $L=A>", "<f1r.1,@P0> <%>a.b", "<f1r.2,+P0> c.d",
        "<f1v> <! $L=A>", "<f1v.1,@P0> <%>q.o", "<f1v.2,+P0> ch.s",
        "<f2r> <! $L=A>", "<f2r.1,@P0> <%>o.q", "<f2r.2,+P0> ch.s",
        "<f2v> <! $L=A>", "<f2v.1,@P0> <%>y.q",
        "<f3r> <! $L=A>", "<f3r.1,@L0> o",
        "<f3v> <! $L=A>", "<f3v.1,@P0> <%>t.o",
        "<f4r1> <! $L=A>", "<f4r1.1,@P0> <%>d.o",
        "<f4v1> <! $L=A>", "<f4v1.1,@P0> <%>d.o",
        "<f5r> <! $L=A>", "<f5r.1,@P0> <%>s.o",
        "<f5v> <! $L=A>", "<f5v.1,@P0> <%>k.o", "<f5v.2,@P0> <%>d.o",
        "<f7r> <! $L=A>", "<f7r.1,@P0> <%>y.o",
        "<f7v> <! $L=A>", "<f7v.1,@P0> <%>y.o",
        "<f9r> <! $L=A>", "<f9r.1,@P0> <%>y.o", ""])
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "toy.txt"
        path.write_text(text)
        got = pairs_of(page_lines(path))
    want = [("turned", "c", "q", "first", "f1r", "f1v"), ("facing", "ch", "o", "first", "f1v", "f2r"),
            ("turned", "ch", "y", "only", "f2r", "f2v"), ("turned", "s", "k", "only", "f5r", "f5v"),
            ("facing", "d", "y", "only", "f5v", "f7r"), ("turned", "y", "y", "only", "f7r", "f7v"),
            ("facing", "y", "y", "only", "f7v", "f9r")]
    if got != want:
        raise ValueError(f"page pair fixture differs: {got}")
    upper, lower = list("yqosd"), ["o", "q", "q", "o", "q"]
    rows = [("t", u, v, "first") for u, v in zip(upper, lower)]
    pools = pools_of(rows)
    total = n = 0
    for perm in permutations(range(5)):
        total += hits(upper, [lower[i] for i in perm])
        n += 1
    if abs(total / n - exact_mean(upper, lower, pools)) > 1e-12:
        raise ValueError("exact mean differs from enumeration")
    start = ["y", "q", "x", "x", "y", "x"]
    base = ["x", "x", "o", "q", "x", "d"]
    rows = [("t", u, v, "first") for u, v in zip(start, base)]
    low, ok = plant(start, base, pools_of(rows), 2, Random(1))
    if not ok or hits(start, low) - hits(start, base) != 2 or sorted(low) != sorted(base):
        raise ValueError("plant fixture differs")


def pools_of(rows):
    pools = defaultdict(list)
    for i, r in enumerate(rows):
        pools[r[0], r[3]].append(i)
    return pools


def draw(lower, pools, rng):
    out = list(lower)
    for idx in pools.values():
        if len(idx) > 1:
            copy = idx[:]
            rng.shuffle(copy)
            for i, j in zip(idx, copy):
                out[i] = lower[j]
    return out


def hits(upper, lower):
    return sum((u, v) in SEVEN for u, v in zip(upper, lower))


def mutual(upper, lower):
    pairs = [(u, v) for u, v in zip(upper, lower) if u != v]
    n = len(pairs)
    if not n:
        return 0.0
    c, a, b = Counter(pairs), Counter(u for u, _ in pairs), Counter(v for _, v in pairs)
    return sum(k / n * math.log2(k * n / (a[u] * b[v])) for (u, v), k in c.items())


def exact_mean(upper, lower, pools):
    total = 0.0
    for idx in pools.values():
        n = len(idx)
        freq = Counter(lower[j] for j in idx)
        total += sum(freq[v] / n for i in idx for (u, v) in SEVEN if u == upper[i])
    return total


def plant(upper, lower, pools, target, rng):
    lower = list(lower)
    remaining = target
    while remaining > 0:
        cand = []
        for idx in pools.values():
            for i, j in permutations(idx, 2):
                gain = ((upper[i], lower[j]) in SEVEN) + ((upper[j], lower[i]) in SEVEN) \
                    - ((upper[i], lower[i]) in SEVEN) - ((upper[j], lower[j]) in SEVEN)
                if 1 <= gain <= remaining:
                    cand.append((i, j, gain))
        if not cand:
            return lower, False
        i, j, gain = cand[rng.randrange(len(cand))]
        lower[i], lower[j] = lower[j], lower[i]
        remaining -= gain
    return lower, True


def load(name, repo, dl):
    if name != "GC2a":
        path = dl / "ivtff" / f"{name}-n.txt"
        if path.read_bytes() != (repo / "voynich_20261028/data" / path.name).read_bytes():
            raise ValueError(f"{path.name} differs from the repo copy")
        return page_lines(path)
    t637.shares.old.vx.setup(repo, dl)
    table = mapping.tables()["GC"]
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "GC-eva.txt"
        iv.render(dl / "ivtff/GC2a-n.txt", table, path)
        return page_lines(path)


def classes(pairs):
    return {k: [p for p in pairs if p[0] == k] for k in ("facing", "turned")}


def gate_one(name, pages):
    pairs = pairs_of(pages)
    excess = sum(o - e for o, e in T658[name])
    adj = adjacent_within(pages)
    rate = excess / adj
    out = dict(name=name, excess=excess, within_pairs=adj, rate=rate, classes={})
    for kind, rows in classes(pairs).items():
        rng = Random(662)
        upper, lower, pools = [r[1] for r in rows], [r[2] for r in rows], pools_of(rows)
        null = sorted(hits(upper, draw(lower, pools, rng)) for _ in range(DRAWS))
        mean = exact_mean(upper, lower, pools)
        sim_mean = sum(null) / DRAWS
        sd = (sum((x - sim_mean) ** 2 for x in null) / DRAWS) ** .5
        if abs(sim_mean - mean) > 4 * sd / DRAWS ** .5:
            raise ValueError("null mean differs from the exact mean")

        def p_of(x):
            return (1 + sum(1 for v in null if v >= x)) / (1 + DRAWS)

        target = int(rate * len(rows) + .5)
        fresh = [draw(lower, pools, rng) for _ in range(FRESH)]
        false = sum(p_of(hits(upper, f)) < GATE_P for f in fresh)
        done = found = 0
        for f in fresh:
            planted, ok = plant(upper, f, pools, target, rng)
            done += ok
            found += ok and p_of(hits(upper, planted)) < GATE_P
        cut = next((x for x in range(len(rows) + 1) if p_of(x) < GATE_P), None)
        sweep = {}
        for extra in range(2, 13):
            r2 = Random(6620 + extra)
            batch = [draw(lower, pools, r2) for _ in range(FRESH)]
            sweep[extra] = sum(ok and p_of(hits(upper, pl)) < GATE_P
                               for pl, ok in (plant(upper, f, pools, extra, r2) for f in batch))
        out["classes"][kind] = dict(
            pairs=len(rows), roles=dict(Counter(r[3] for r in rows)), pools=len(pools),
            gap=sum(1 for r in rows if int(re.match(r"f(\d+)", r[5])[1]) - int(re.match(r"f(\d+)", r[4])[1]) > 1),
            lower_open=sum(v in {b for _, b in SEVEN} for v in lower),
            upper_open=sum(u in {a for a, _ in SEVEN} for u in upper),
            expected=mean, sd=sd, cut=cut, sweep=sweep, target=target, completed=done, detected=found, false=false,
            testable=found >= GATE_HITS)
    return out


def gate(repo, dl, out, names):
    fixture()
    for name in names:
        result = gate_one(name, load(name, repo, dl))
        (out / f"gate_{name}.json").write_text(json.dumps(result, indent=1))
        print(name, {k: (c["pairs"], c["detected"], c["testable"]) for k, c in result["classes"].items()}, flush=True)


def score_one(name, pages):
    pairs = pairs_of(pages)
    res = {}
    for kind, rows in classes(pairs).items():
        rng = Random(662)
        upper, lower, pools = [r[1] for r in rows], [r[2] for r in rows], pools_of(rows)
        o, m = hits(upper, lower), mutual(upper, lower)
        c = mi_c = 0
        sumh = summ = 0.0
        for _ in range(DRAWS):
            d = draw(lower, pools, rng)
            h, mm = hits(upper, d), mutual(upper, d)
            c += h >= o
            mi_c += mm >= m - 1e-12
            sumh += h
            summ += mm
        res[kind] = dict(pairs=len(rows), count=o, expected=sumh / DRAWS, p=(1 + c) / (1 + DRAWS),
                         mi=m, mi_null=summ / DRAWS, mi_p=(1 + mi_c) / (1 + DRAWS))
    return res


def score(repo, dl, out, names):
    for name in names:
        g = json.loads((out / f"gate_{name}.json").read_text())
        if not all(c["testable"] for c in g["classes"].values()):
            print(name, "untestable: score withheld", flush=True)
            continue
        (out / f"score_{name}.json").write_text(json.dumps(score_one(name, load(name, repo, dl)), indent=1))
        print(name, "scored", flush=True)


def call(f, t):
    if f["p"] < .01 and t["p"] > .05:
        return "glance"
    if f["p"] < .01 and t["p"] < .01:
        return "remembered"
    if f["p"] > .05 and t["p"] > .05:
        return "none"
    return "mixed"


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(map(str, r)) + " |" for r in rows]


def report(out):
    gates = {n: json.loads((out / f"gate_{n}.json").read_text()) for n in READINGS}
    scores = {n: json.loads((out / f"score_{n}.json").read_text()) for n in READINGS if (out / f"score_{n}.json").exists()}
    md = ["# T662 · Does the opening tie cross a page turn?\n"]
    primary_ok = "ZL3b" in scores
    verdict = call(scores["ZL3b"]["facing"], scores["ZL3b"]["turned"]) if primary_ok else "untestable"
    md.append(f"ZL3b verdict: **{verdict}**.\n")
    md.append("## Pairs per class and power gate\n")
    rows = []
    for n, g in gates.items():
        for k, c in g["classes"].items():
            rows.append((n, k, c["pairs"], f"{c['roles'].get('first', 0)}/{c['roles'].get('only', 0)}", f"{c['expected']:.2f}",
                         c["target"], c["completed"], c["detected"], c["false"], "testable" if c["testable"] else "untestable"))
    md += table("Reading Class Pairs First/only Null-mean Planted Completed Detected False Gate".split(), rows)
    md.append("\n## Why the pairs have little to detect\n")
    md.append("Pairs whose lower line opens with o, d, q, ch or sh (the second glyph of a pair), and pairs whose upper line opens with y, o, d, s or q (the first glyph). A page's first paragraph line mostly opens with a gallows, so few pairs can be hits.\n")
    md += table("Reading Class Pairs Lower-opens-o/d/q/ch/sh Upper-opens-y/o/d/s/q".split(),
                [(n, k, c["pairs"], c["lower_open"], c["upper_open"]) for n, g in gates.items() for k, c in g["classes"].items()])
    md.append("\n## Detections out of 20 by planted excess (descriptive)\n")
    extras = range(2, 13)
    md += table(["Reading", "Class", *map(str, extras)],
                [(n, k, *(c["sweep"][str(x)] for x in extras)) for n, g in gates.items() for k, c in g["classes"].items()])
    md.append("\n## Observed\n")
    rows = []
    for n, s in scores.items():
        for k, c in s.items():
            rows.append((n, k, c["pairs"], c["count"], f"{c['expected']:.2f}", f"{c['p']:.5f}", f"{c['mi']:.4f}", f"{c['mi_null']:.4f}", f"{c['mi_p']:.5f}"))
    md += table("Reading Class Pairs Seven-count Null-mean p MI Null-MI MI-p".split(), rows) if rows else ["Withheld: gate failed."]
    (out / "t662.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    repo, dl, out = Path(ARGS[1]).resolve(), Path(ARGS[4]).resolve(), Path(ARGS[5]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    names = ARGS[7].split(",") if len(ARGS) > 7 else list(READINGS)
    {"gate": lambda: gate(repo, dl, out, names), "score": lambda: score(repo, dl, out, names),
     "report": lambda: report(out)}[ARGS[6]]()
