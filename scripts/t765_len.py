"""T765. Does a line's first word match the length of the first word above? Plan: results/t765/plan.md.

Usage: t765_len.py REPO BIBLES DL fixture|gate|score|report OUTDIR [ZL3b|IT2a] [--mutate=para|class|cut]
"""
import json
import sys
from collections import Counter
from itertools import permutations, product
from pathlib import Path
from random import Random

import numpy as np

ARGS = sys.argv[:]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t762_rerun as W  # noqa: E402  (first: it sets the argv the older modules read on import)
import t343_stem_columns as P3  # noqa: E402
from t328_gap_junction import mi  # noqa: E402
from t658_screen import classify  # noqa: E402
sys.argv = ARGS

MUTATE = next((a.split("=")[1] for a in ARGS if a.startswith("--mutate=")), "")
ARGS = [a for a in ARGS if not a.startswith("--mutate=")]
SEED, DRAWS, COPIES, BOOT = 765, 10000, 20, 2000
HITS = 15 if MUTATE == "cut" else 16
PLANT, LEVEL = .05, .05
READINGS = ("ZL3b", "IT2a")
SECTIONS = "AB"


def pairs_of(L):
    """(section, page, upper word, lower word) for T343's line-opener pairs, words as glyph lists."""
    out = []
    for a, b in zip(L, L[1:]):
        if a[1] != b[1] or a[5] or (b[4] and MUTATE != "para"):
            continue
        out.append((b[0], b[1], a[2][0], b[2][0]))
    return out


def load(repo, reading, words="logged"):
    L = W.loader(words)(repo / f"voynich_20261028/data/{reading}-n.txt")
    pairs = pairs_of(L)
    if words == "logged":
        assert L == W.ORIGINAL(repo / f"voynich_20261028/data/{reading}-n.txt"), "lines differ from T328"
        firsts = [(page, a[0], b[0]) for _, page, a, b in pairs]
        assert firsts == P3.pairs(L)[1], "pairs differ from T343"
    return pairs


def stratum(pair, level):
    """What the exchange holds: page, then page and the lower opener's first and second class."""
    _, page, _, low = pair
    key = [page]
    if level >= 1 and MUTATE != "class":
        key.append(classify(low[0]))
    if level >= 2:
        key.append(classify(low[1]) if len(low) > 1 else "-")
    return tuple(key)


def ranks(v):
    _, inverse, counts = np.unique(v, return_inverse=True, return_counts=True)
    return (np.cumsum(counts) - (counts - 1) / 2)[inverse]


class Test:
    """Rank sums of one section under one exchange. S is the sum of rank products; rho is linear in it."""

    def __init__(self, x, y, keys):
        self.n = len(x)
        rx, ry = ranks(x), ranks(y)
        self.rx, self.ry = rx.tolist(), ry.tolist()
        self.base = self.n * rx.mean() * ry.mean()
        self.scale = self.n * rx.std() * ry.std()
        by = {}
        for i, k in enumerate(keys):
            by.setdefault(k, []).append(i)
        self.strata = list(by.values())
        self.moving = [s for s in self.strata if len({self.ry[i] for i in s}) > 1 and len({self.rx[i] for i in s}) > 1]
        self.mean = sum(sum(self.rx[i] for i in s) * sum(self.ry[i] for i in s) / len(s) for s in self.strata)

    def total(self, v):
        return sum(a * b for a, b in zip(self.rx, v))

    def rho(self, s):
        return (s - self.base) / self.scale

    def draw(self, rng):
        v = self.ry[:]
        for idx in self.moving:
            take = [v[i] for i in idx]
            rng.shuffle(take)
            for i, t in zip(idx, take):
                v[i] = t
        return v

    def null(self, rng):
        sums = np.array([self.total(self.draw(rng)) for _ in range(DRAWS)])
        se = sums.std() / DRAWS ** .5
        assert abs(sums.mean() - self.mean) <= 4 * se + 1e-6, "simulated mean differs from the exact one"
        return sums

    def p(self, s, sums):
        return (1 + int((sums >= s - 1e-6).sum())) / (len(sums) + 1)

    def highest(self):
        """The largest sum the exchange allows."""
        out = self.total(self.ry)
        for idx in self.moving:
            out -= sum(self.rx[i] * self.ry[i] for i in idx)
            out += sum(a * b for a, b in zip(sorted(self.rx[i] for i in idx), sorted(self.ry[i] for i in idx)))
        return out

    def plant(self, v, add, rng):
        """Swap lower ranks within strata, only upward, until rho has risen by add."""
        v, s = v[:], self.total(v)
        goal = s + add * self.scale
        pool = [(i, idx) for idx in self.moving for i in idx]
        for _ in range(2_000_000):
            if s >= goal:
                return v, s
            i, idx = rng.choice(pool)
            j = rng.choice(idx)
            gain = (self.rx[i] - self.rx[j]) * (v[j] - v[i])
            if gain > 0:
                v[i], v[j] = v[j], v[i]
                s += gain
        raise ValueError("plant target out of reach")


def lengths(pairs):
    return [len(p[2]) for p in pairs], [len(p[3]) for p in pairs]


def build(pairs, level):
    x, y = lengths(pairs)
    return Test(x, y, [stratum(p, level) for p in pairs])


def interval(pairs, level):
    """Page bootstrap of rho minus its exact exchange mean."""
    pages = {}
    for p in pairs:
        key = stratum(p, level)
        pages.setdefault(p[1], []).append((len(p[2]), len(p[3]), "|".join(key[1:])))
    codes = {c: i for i, c in enumerate(sorted({r[2] for v in pages.values() for r in v}))}
    arrays = [np.array([(a, b, codes[c]) for a, b, c in pages[k]]) for k in sorted(pages)]
    rng = np.random.default_rng(SEED)
    out = []
    for _ in range(BOOT):
        take = rng.integers(0, len(arrays), len(arrays))
        m = np.concatenate([arrays[i] for i in take])
        copy = np.repeat(np.arange(len(take)), [len(arrays[i]) for i in take])
        rx, ry = ranks(m[:, 0]), ranks(m[:, 1])
        key = copy * len(codes) + m[:, 2]
        size = np.bincount(key)
        used = size > 0
        expected = (np.bincount(key, rx)[used] * np.bincount(key, ry)[used] / size[used]).sum()
        out.append((rx @ ry - expected) / (len(rx) * rx.std() * ry.std()))
    return [float(np.percentile(out, q)) for q in (2.5, 97.5)]


def gate_section(pairs):
    t = build(pairs, 1)
    rng = Random(SEED)
    sums = t.null(rng)
    found = false = 0
    added = []
    for _ in range(COPIES):
        v = t.draw(rng)
        false += t.p(t.total(v), sums) < LEVEL
        _, s = t.plant(v, PLANT, rng)
        added.append((s - t.total(v)) / t.scale)
        found += t.p(s, sums) < LEVEL
    crit = float(np.quantile(sums, 1 - LEVEL))
    return {"pairs": t.n, "pages": len({p[1] for p in pairs}), "strata": len(t.strata),
            "movable": sum(len(s) for s in t.moving), "null_mean": t.rho(t.mean),
            "null_sd": float(sums.std() / t.scale), "needed": (crit - t.mean) / t.scale,
            "highest": (t.highest() - t.mean) / t.scale, "added": [min(added), max(added)],
            "detected": int(found), "false": int(false)}


def length_score(pairs, level):
    t = build(pairs, level)
    sums = t.null(Random(SEED))
    obs = t.total(t.ry)
    return {"pairs": t.n, "movable": sum(len(s) for s in t.moving), "rho": t.rho(obs), "null_mean": t.rho(t.mean),
            "null_sd": float(sums.std() / t.scale), "excess": (obs - t.mean) / t.scale, "p": t.p(obs, sums),
            "interval": interval(pairs, level)}


def second_score(pairs):
    kept = [p for p in pairs if len(p[2]) > 1 and len(p[3]) > 1]
    a = [classify(p[2][1]) for p in kept]
    b = [classify(p[3][1]) for p in kept]
    by = {}
    for i, p in enumerate(kept):
        by.setdefault(stratum(p, 1), []).append(i)
    rng = Random(SEED)
    obs_same, obs_mi = sum(x == y for x, y in zip(a, b)), mi(a, b)
    same, info = [], []
    for _ in range(DRAWS):
        v = b[:]
        for idx in by.values():
            take = [b[i] for i in idx]
            rng.shuffle(take)
            for i, t in zip(idx, take):
                v[i] = t
        same.append(sum(x == y for x, y in zip(a, v)))
        info.append(mi(a, v))
    tail = lambda o, n: (1 + sum(k >= o - 1e-9 for k in n)) / (len(n) + 1)
    mean = sum(same) / len(same)
    return {"pairs": len(kept), "same": obs_same, "same_expected": mean, "ratio": obs_same / mean,
            "same_p": tail(obs_same, same), "mi": obs_mi, "mi_expected": sum(info) / len(info),
            "mi_p": tail(obs_mi, info)}


def verdict(p, found):
    if all(v < LEVEL for v in p):
        return "form carried"
    if any(n < HITS for n in found):
        return "untestable"
    if all(v >= LEVEL for v in p):
        return "first glyph only"
    return "mixed"


def expect(ok, what):
    if not ok:
        raise SystemExit(f"fixture failed: {what}")


def fixture():
    def line(page, words, start=False, end=False):
        return ("A", page, [list(w) for w in words], [False] * len(words), start, end)
    L = [line("f1r", ["po", "d"], start=True), line("f1r", ["daiin"]), line("f1r", ["qo"], end=True),
         line("f1r", ["tol"], start=True), line("f1r", ["sol"]),
         line("f1r", ["pa"], start=True), line("f2r", ["yk"])]
    got = ["".join(a) + ">" + "".join(b) for _, _, a, b in pairs_of(L)]
    expect(got == ["po>daiin", "daiin>qo", "tol>sol"], f"pairs {got}")
    expect(ranks(np.array([5, 3, 5, 9])).tolist() == [2.5, 1, 2.5, 4], "tied ranks")
    expect(abs(Test([1, 2, 3, 4], [1, 2, 4, 3], [0] * 4).rho(1 * 1 + 2 * 2 + 3 * 4 + 4 * 3) - .8) < 1e-12, "rho")
    pairs = [("A", "p", ["d"] * u, [g] + ["o"] * (n - 1)) for u, g, n in
             ((2, "d", 2), (5, "d", 6), (3, "q", 1), (6, "q", 4), (4, "q", 7), (7, "s", 3))]
    t = build(pairs, 1)
    every = []
    for orders in product(*(permutations(s) for s in t.strata)):
        v = t.ry[:]
        for idx, order in zip(t.strata, orders):
            for i, j in zip(idx, order):
                v[i] = t.ry[j]
        every.append(t.total(v))
    expect(sorted(map(len, t.strata)) == [1, 2, 3], "strata follow page and lower class")
    expect(abs(sum(every) / len(every) - t.mean) < 1e-9, "exact mean")
    expect(t.highest() == max(every), "highest sum")
    rng = Random(1)
    v = t.draw(rng)
    expect(all(sorted(v[i] for i in s) == sorted(t.ry[i] for i in s) for s in t.strata), "exchange keeps strata")
    low = min(every)
    start = next(list(v) for v in (t.draw(rng) for _ in range(500)) if t.total(v) == low)
    _, s = t.plant(start, (max(every) - low) / t.scale * .5, rng)
    expect(low + (max(every) - low) * .5 - 1e-9 <= s <= max(every), "plant")
    same = [(a, page, x, y) for page in ("p", "r", "s") for a, _, x, y in pairs]
    lo, hi = interval(same, 1)
    expect(hi - lo < 1e-9, f"identical pages {lo} {hi}")
    cases = [(((.01, .01), (20, 20)), "form carried"), (((.01, .01), (3, 20)), "form carried"),
             (((.5, .5), (16, 16)), "first glyph only"), (((.5, .5), (15, 20)), "untestable"),
             (((.5, .5), (20, 3)), "untestable"), (((.01, .5), (20, 20)), "mixed"),
             (((.05, .05), (20, 20)), "first glyph only")]
    for args, want in cases:
        expect(verdict(*args) == want, f"verdict {args}")
    print("fixture passes")


def report(out):
    gate = {r: json.loads((out / f"gate_{r}.json").read_text()) for r in READINGS}
    score = {r: json.loads((out / f"score_{r}.json").read_text()) for r in READINGS}
    md = []

    def table(title, head, rows):
        md.extend([f"## {title}", "", "| " + " | ".join(head) + " |",
                   "|" + "|".join("---" if i < 2 else "---:" for i in range(len(head))) + "|"])
        md.extend("| " + " | ".join(map(str, r)) + " |" for r in rows)
        md.append("")

    f3 = lambda v: f"{v:+.3f}"
    pv = lambda v: f"{v:.4f}"
    span = lambda v: f"{v[0]:+.3f} to {v[1]:+.3f}"
    md.extend(["# T765 · Length of the first word above", ""])
    table("Gate (plant of +.05)", ["Reading", "Section", "Pairs", "Pages", "Movable pairs", "Null mean", "Null SD",
                                   "Excess needed", "Highest possible", "Detected", "False alarms"],
          [[r, s, g["pairs"], g["pages"], g["movable"], f3(g["null_mean"]), f"{g['null_sd']:.3f}", f3(g["needed"]),
            f3(g["highest"]), f"{g['detected']}/{COPIES}", f"{g['false']}/{COPIES}"]
           for r in READINGS for s in SECTIONS for g in [gate[r][s]]])

    def rows(key):
        return [[r, s, v["pairs"], v["movable"], f3(v["rho"]), f3(v["null_mean"]), f3(v["excess"]), span(v["interval"]),
                 pv(v["p"])] for r in READINGS for s in SECTIONS for v in [score[r][s][key]]]

    head = ["Reading", "Section", "Pairs", "Movable pairs", "Spearman", "Null mean", "Excess", "95% interval", "p"]
    table("Main test: page and first-glyph class held", head, rows("class"))
    table("Beside: page held only", head, rows("page"))
    table("Beside: first and second glyph class held", head, rows("class2"))
    table("Beside: words read as written", head, rows("written"))
    table("Beside: the second glyph's class", ["Reading", "Section", "Pairs", "Same class", "Expected", "O/E", "p",
                                              "Mutual information", "Expected", "p"],
          [[r, s, v["pairs"], v["same"], f"{v['same_expected']:.1f}", f"{v['ratio']:.3f}", pv(v["same_p"]),
            f"{v['mi']:.4f}", f"{v['mi_expected']:.4f}", pv(v["mi_p"])]
           for r in READINGS for s in SECTIONS for v in [score[r][s]["second"]]])
    calls = [[r, verdict([score[r][s]["class"]["p"] for s in SECTIONS], [gate[r][s]["detected"] for s in SECTIONS])]
             for r in READINGS]
    md.extend(["## Verdict", "", f"**{calls[0][1]}** (ZL3b). IT2a beside: {calls[1][1]}.", ""])
    (out / "t765.md").write_text("\n".join(md))
    print("\n".join(md))


def main():
    repo, cmd, out = Path(ARGS[1]).resolve(), ARGS[4], Path(ARGS[5]).resolve()
    if cmd == "fixture":
        return fixture()
    if cmd == "report":
        return report(out)
    reading = ARGS[6]
    assert reading in READINGS and not MUTATE
    pairs = load(repo, reading)
    result = {}
    if cmd == "gate":
        for s in SECTIONS:
            result[s] = gate_section([p for p in pairs if p[0] == s])
            print(f"{reading} {s}: {result[s]['detected']}/{COPIES} detected", flush=True)
    else:
        assert cmd == "score"
        written = load(repo, reading, "written")
        for s in SECTIONS:
            part = [p for p in pairs if p[0] == s]
            result[s] = {"class": length_score(part, 1), "page": length_score(part, 0),
                         "class2": length_score(part, 2),
                         "written": length_score([p for p in written if p[0] == s], 1), "second": second_score(part)}
            print(f"{reading} {s}: scored", flush=True)
        result["differ_as_written"] = sum((Counter((p[1], tuple(p[2]), tuple(p[3])) for p in written) -
                                           Counter((p[1], tuple(p[2]), tuple(p[3])) for p in pairs)).values())
    (out / f"{cmd}_{reading}.json").write_text(json.dumps(result, indent=1) + "\n")


if __name__ == "__main__":
    main()
