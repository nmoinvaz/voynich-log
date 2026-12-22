"""T768. Does item 6's vertical echo follow the word physically above or the word with the same index? Plan: results/t768/plan.md.

Usage: t768_echo.py REPO BIBLES SCRIPTS DL OUTDIR fixture|repro|gate|score|report [READING,...] [--mutate=NAME]
READING is ZL3b or IT2a. Pairing is T357's and T348's (item 6's d = 0 pairs, strata and null), kept unchanged.
"""
import json
import sys
from collections import Counter
from pathlib import Path
from random import Random

import numpy as np

ARGS = sys.argv[:]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.argv = ARGS[:5]
from t328_gap_junction import lines  # noqa: E402
from t348_vertical_avoid import cover, offsets as item_offsets  # noqa: E402
from t357_null_audit import collect, ok, same_para  # noqa: E402
sys.argv = ARGS

MUTATE = next((a.split("=")[1] for a in ARGS if a.startswith("--mutate=")), "")
SEED, DRAWS, BOOT, TRIALS, PLANT = 768, 10000, 2000, 20, 1.10
HITS = 15 if MUTATE == "cut" else 16
READINGS = ("ZL3b", "IT2a")
SECTIONS = ("B", "A")
DECIDING = ("ZL3b", "B")


def offsets(ws):
    if MUTATE != "space":
        return item_offsets(ws)
    o, x = [], 0
    for w in ws:
        o.append(x)
        x += len(w)
    return o, x


def pairs(L, last=False):
    """One row per non-first word under item 6's pairing: (key, lo, off, idx, c, k, is_last).
    key is T358's stratum (page, fifth of the line, parity); lo, off, idx are first glyphs of the word, its offset partner and its
    index partner (None when the upper line has no word k); c is the offset partner's index."""
    out = []
    for i in range(1, len(L)):
        a, b = L[i - 1], L[i]
        if not same_para(L, i - 1, i) or not (ok(a) and ok(b)):
            continue
        oa, _ = offsets(a[2])
        ob, nb = offsets(b[2])
        for k in range(1, len(b[2])):
            c = cover(a[2], oa, ob[k])
            key = (b[1], min(4, 5 * ob[k] // max(nb, 1)), i % 2)
            j = k + 1 if MUTATE == "idxshift" else k
            idx = a[2][j][0] if j < len(a[2]) else None
            out.append((key, b[2][k][0], a[2][c][0], idx, c, k, k == len(b[2]) - 1))
    return out


def units(L):
    """Mid-line words with both partners whose partners differ: (key, lo, off, idx)."""
    return [(r[0], r[1], r[2], r[3]) for r in pairs(L)
            if r[3] is not None and (MUTATE == "last" or not r[6]) and (MUTATE == "same" or r[4] != r[5])]


def encode(rows):
    st, gl, pg = {}, {}, {}
    S = np.array([st.setdefault(r[0], len(st)) for r in rows])
    P = np.array([pg.setdefault(r[0][0], len(pg)) for r in rows])
    cols = [np.array([gl.setdefault(r[j], len(gl)) for r in rows]) for j in (1, 2, 3)]
    order = np.argsort(S, kind="stable")
    c = dict(S=S[order], P=P[order], lo=cols[0][order], off=cols[1][order], idx=cols[2][order], ns=len(st), ng=len(gl), npg=len(pg))
    sp = np.zeros(len(st), dtype=int)
    sp[c["S"]] = c["P"]
    c["sp"] = sp
    for name in ("off", "idx"):
        m = np.zeros((c["ns"], c["ng"]))
        np.add.at(m, (c["S"], c[name]), 1)
        c["c" + name] = m
    c["n"] = np.bincount(c["S"], minlength=c["ns"]).astype(float)
    return c


def tally(c, lo):
    """Per-page observed hits and exact exchange expectations (sum over strata of n_up(g) n_lo(g) / n) for the two partners."""
    cl = np.zeros((c["ns"], c["ng"]))
    np.add.at(cl, (c["S"], lo), 1)
    eo = (cl * c["coff"]).sum(1) / c["n"]
    ei = (cl * c["cidx"]).sum(1) / c["n"]
    npg = c["npg"]
    return (np.bincount(c["P"], weights=(lo == c["off"]), minlength=npg), np.bincount(c["sp"], weights=eo, minlength=npg),
            np.bincount(c["P"], weights=(lo == c["idx"]), minlength=npg), np.bincount(c["sp"], weights=ei, minlength=npg))


def diff(a, b):
    return b - a if MUTATE == "sign" else a - b


def stat(t):
    oo, eo, oi, ei = (x.sum() for x in t)
    return dict(o_off=oo, e_off=eo, o_idx=oi, e_idx=ei, oe_off=oo / eo, oe_idx=oi / ei, d=diff(oo / eo, oi / ei))


def boot(t, rng, draws=BOOT):
    oo, eo, oi, ei = t
    ix = rng.integers(0, len(oo), (draws, len(oo)))
    d = diff(oo[ix].sum(1) / eo[ix].sum(1), oi[ix].sum(1) / ei[ix].sum(1))
    return float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))


def exchange(c, rng):
    """Lower first glyphs exchanged within strata; the same as exchanging the partners."""
    return c["lo"][np.argsort(c["S"] + rng.random(len(c["S"])))]


def null(c, rng, draws=DRAWS):
    s = stat(tally(c, c["lo"]))
    out = np.empty(draws)
    for i in range(draws):
        lo = exchange(c, rng)
        out[i] = diff((lo == c["off"]).sum() / s["e_off"], (lo == c["idx"]).sum() / s["e_idx"])
    return out


def verdict(testable, lo, hi):
    if not testable:
        return "untestable"
    if lo > 0:
        return "glance"
    if hi < 0:
        return "index"
    return "neither"


def enough(h):
    return h >= HITS


def plant(c, lo, q, rng, which="off"):
    target = c["idx"] if (which == "idx") != (MUTATE == "plantidx") else c["off"]
    return np.where(rng.random(len(lo)) < q, target, lo)


def calibrate(c, goal, which):
    """q whose planted copies reach O/E = goal for the planted partner, on three exchanged bases (14-step bisection)."""
    bases = [exchange(c, np.random.default_rng(SEED * 1000 + 900 + j)) for j in range(3)]

    def reach(q):
        oe = []
        for j, b in enumerate(bases):
            s = stat(tally(c, plant(c, b, q, np.random.default_rng(SEED * 1000 + 950 + j), which)))
            oe.append(s["oe_off"] if which == "off" else s["oe_idx"])
        return sum(oe) / len(oe)

    if reach(1.0) < goal:
        return 1.0, reach(1.0)
    lo, hi = 0.0, 1.0
    for _ in range(14):
        mid = (lo + hi) / 2
        if reach(mid) < goal:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2, reach((lo + hi) / 2)


def cell_rows(dl, name, section):
    return [l for l in lines(dl / "ivtff" / f"{name}-n.txt") if l[0] == section]


def run_gate(dl, out, names):
    fixture()
    for name in names:
        res = {}
        for section in SECTIONS:
            c = encode(units(cell_rows(dl, name, section)))
            row = dict(units=len(c["lo"]), pages=c["npg"], strata=c["ns"])
            for which in ("off", "idx"):
                q, got = calibrate(c, PLANT, which)
                copies = []
                for i in range(TRIALS):
                    base = exchange(c, np.random.default_rng(SEED * 1000 + i))
                    lo = plant(c, base, q, np.random.default_rng(SEED * 1000 + 100 + i), which)
                    t = tally(c, lo)
                    s = stat(t)
                    lo_, hi_ = boot(t, np.random.default_rng(SEED * 1000 + 200 + i))
                    copies.append(dict(oe_off=s["oe_off"], oe_idx=s["oe_idx"], d=s["d"], lo=lo_, hi=hi_,
                                       detected=bool(lo_ > 0 if which == "off" else hi_ < 0)))
                row[which] = dict(q=q, calibrated=got, detected=sum(x["detected"] for x in copies), copies=copies,
                                  mean_oe_off=float(np.mean([x["oe_off"] for x in copies])), mean_oe_idx=float(np.mean([x["oe_idx"] for x in copies])))
            plain = []
            for i in range(TRIALS):
                t = tally(c, exchange(c, np.random.default_rng(SEED * 1000 + 500 + i)))
                lo_, hi_ = boot(t, np.random.default_rng(SEED * 1000 + 600 + i))
                plain.append(dict(d=stat(t)["d"], lo=lo_, hi=hi_))
            row["false_up"] = sum(x["lo"] > 0 for x in plain)
            row["false_down"] = sum(x["hi"] < 0 for x in plain)
            row["testable"] = enough(row["off"]["detected"])
            res[section] = row
            print(name, section, {k: v for k, v in row.items() if k not in ("off", "idx")}, "off", row["off"]["detected"], "idx", row["idx"]["detected"], flush=True)
        (out / f"gate_{name}.json").write_text(json.dumps(res, indent=1))


def summarize(c, seed):
    t = tally(c, c["lo"])
    s = stat(t)
    lo_, hi_ = boot(t, np.random.default_rng(seed))
    nl = null(c, np.random.default_rng(seed + 1))
    sd = float(nl.std())
    return dict(units=len(c["lo"]), pages=c["npg"], **{k: float(v) for k, v in s.items()}, lo=lo_, hi=hi_,
                null_mean=float(nl.mean()), null_sd=sd, z=float((s["d"] - nl.mean()) / sd),
                p_up=float((1 + (nl >= s["d"]).sum()) / (DRAWS + 1)), p_down=float((1 + (nl <= s["d"]).sum()) / (DRAWS + 1)))


def run_score(dl, out, names):
    for name in names:
        gate = json.loads((out / f"gate_{name}.json").read_text())
        res = {}
        for section in SECTIONS:
            L = cell_rows(dl, name, section)
            p = pairs(L)
            both = [(r[0], r[1], r[2], r[3]) for r in p if r[3] is not None and not r[6]]
            differ = units(L)
            row = dict(non_first=len(p), mid_both=len(both), differ=len(differ), testable=gate[section]["testable"])
            row["differ_stat"] = summarize(encode(differ), SEED)
            row["all_stat"] = summarize(encode(both), SEED + 10)
            row["call"] = verdict(row["testable"], row["differ_stat"]["lo"], row["differ_stat"]["hi"])
            res[section] = row
            print(name, section, row["call"], flush=True)
        (out / f"score_{name}.json").write_text(json.dumps(res, indent=1))


def run_repro(dl, out, names):
    res = {}
    for name in names:
        for section in SECTIONS:
            L = cell_rows(dl, name, section)
            mine = [(r[0], r[2], r[1]) for r in pairs(L)]
            theirs = [(k, u[0], w[0]) for k, u, w in collect(L, Random(0))["d0"]]
            res[f"{name}_{section}"] = dict(rows=len(mine), equal=mine == theirs)
            print(name, section, res[f"{name}_{section}"], flush=True)
    (out / "repro.json").write_text(json.dumps(res, indent=1))


def fmt(x, n=2):
    return f"{x:.{n}f}"


def run_report(out):
    gates = {n: json.loads((out / f"gate_{n}.json").read_text()) for n in READINGS if (out / f"gate_{n}.json").exists()}
    scores = {n: json.loads((out / f"score_{n}.json").read_text()) for n in READINGS if (out / f"score_{n}.json").exists()}
    md = ["## Gate: planted offset-partner echo of 1.10, 20 copies per cell", "",
          "| Cell | Units | Pages | q | Planted O/E offset (mean) | Detected of 20 | Testable | False up | False down | Index-echo plant detected of 20 |",
          "|---|---:|---:|---:|---:|---:|:---:|---:|---:|---:|"]
    for n, g in gates.items():
        for s, r in g.items():
            md.append(f"| {n} {s} | {r['units']} | {r['pages']} | {fmt(r['off']['q'], 3)} | {fmt(r['off']['mean_oe_off'], 3)} | {r['off']['detected']} | "
                      f"{'yes' if r['testable'] else 'no'} | {r['false_up']} | {r['false_down']} | {r['idx']['detected']} |")
    if scores:
        md += ["", "## Words whose two partners differ", "",
               "| Cell | Non-first words | Mid-line with both partners | Partners differ | Share |", "|---|---:|---:|---:|---:|"]
        for n, sc in scores.items():
            for s, r in sc.items():
                md.append(f"| {n} {s} | {r['non_first']} | {r['mid_both']} | {r['differ']} | {fmt(100 * r['differ'] / r['mid_both'], 1)}% |")
        md += ["", "## Echo O/E by partner, and the paired difference", "",
               "| Cell | Words | O/E offset | O/E index | Offset - index | 95% interval | Exchange z | Call |", "|---|---:|---:|---:|---:|---|---:|---|"]
        for n, sc in scores.items():
            for s, r in sc.items():
                d = r["differ_stat"]
                md.append(f"| {n} {s} | {d['units']} | {fmt(d['oe_off'], 3)} | {fmt(d['oe_idx'], 3)} | {d['d']:+.3f} | [{d['lo']:+.3f}, {d['hi']:+.3f}] | {fmt(d['z'], 1)} | {r['call']} |")
        md += ["", "## Beside: every mid-line word with both partners", "",
               "| Cell | Words | O/E offset | O/E index | Offset - index | 95% interval |", "|---|---:|---:|---:|---:|---|"]
        for n, sc in scores.items():
            for s, r in sc.items():
                d = r["all_stat"]
                md.append(f"| {n} {s} | {d['units']} | {fmt(d['oe_off'], 3)} | {fmt(d['oe_idx'], 3)} | {d['d']:+.3f} | [{d['lo']:+.3f}, {d['hi']:+.3f}] |")
    (out / "tables.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


def line(page, words, start=False, end=False):
    ws = [tuple(w) for w in words]
    return ("B", page, ws, [False] * len(ws), start, end)


def fixture():
    A = ["qo", "ka", "tol", "da"]
    L = [line("p1", A, start=True), line("p1", ["o", "tol", "ka", "dal", "so"], end=True),
         line("p2", A, start=True), line("p2", ["da", "ka", "qo", "tol", "o", "ko"], end=True),
         line("p3", A, start=True), line("p3", ["o"] * 6, end=True),
         line("p4", ["qo", "ka", "tol", "da", "so", "ko"], start=True), line("p4", ["o", "o", "tol", "ka"], end=True),
         line("p5", ["o", "t", "k", "d"], start=True), line("p5", ["qqqqqqq", "ssssss", "cc", "o", "y"], end=True)]
    want = [("t", "q", "k"), ("d", "t", "d"), ("t", "t", "d"), ("o", "q", "k"), ("o", "k", "t"), ("o", "t", "d"), ("o", "q", "k"), ("t", "k", "t"),
            ("s", "d", "t"), ("c", "d", "k")]
    got = [u[1:] for u in units(L)]
    if got != want:
        raise ValueError(f"units differ: {got}")
    if [u[0][0] for u in units(L)] != ["p1", "p1", "p2", "p3", "p3", "p3", "p4", "p4", "p5", "p5"] or [u[0][1] for u in units(L)][:2] != [0, 3]:
        raise ValueError("strata differ")
    allp = pairs(L)
    if [r[1:] for r in allp if r[0][0] == "p4"] != [("o", "q", "k", 0, 1, False), ("t", "k", "t", 1, 2, False), ("k", "t", "d", 2, 3, True)]:
        raise ValueError(f"p4 rows differ: {[r for r in allp if r[0][0] == 'p4']}")
    if [r[4] for r in allp if r[0][0] == "p5"][:3] != [3, 3, 3]:
        raise ValueError("beyond-the-end partner differs")
    if [r[3] for r in allp if r[0][0] == "p2"][-2:] != [None, None] or not allp[0][0][0] == "p1":
        raise ValueError("missing index partner differs")
    gaps = [line("p1", A, start=True), ("B", "p1", [tuple("ab"), tuple("cd"), tuple("ef")], [False, True, False], False, True)]
    if units(gaps) or pairs([line("p1", A, end=True), line("p1", A)]):
        raise ValueError("gap line or paragraph end kept")
    c = dict(S=np.array([0, 0, 0, 0, 1, 1]), P=np.array([0, 0, 0, 0, 1, 1]), lo=np.array([0, 0, 1, 1, 0, 1]), off=np.array([0, 1, 0, 0, 0, 1]),
             idx=np.array([0, 0, 1, 1, 1, 0]), ns=2, ng=2, npg=2, sp=np.array([0, 1]), n=np.array([4.0, 2.0]))
    for name in ("off", "idx"):
        m = np.zeros((2, 2))
        np.add.at(m, (c["S"], c[name]), 1)
        c["c" + name] = m
    t = tally(c, c["lo"])
    if [list(x) for x in t] != [[1, 2], [2, 1], [4, 0], [2, 1]]:
        raise ValueError(f"tally differs: {t}")
    s = stat(t)
    if abs(s["oe_off"] - 1.0) > 1e-12 or abs(s["oe_idx"] - 4 / 3) > 1e-12 or abs(s["d"] + 1 / 3) > 1e-12:
        raise ValueError(f"stat differs: {s}")
    same = tuple(np.array(x, dtype=float) for x in ([3] * 8, [2] * 8, [1] * 8, [2] * 8))
    if boot(same, np.random.default_rng(1)) != (1.0, 1.0):
        raise ValueError("equal pages should give a point interval")
    spread = tuple(np.array(x, dtype=float) for x in ([5, 1, 4, 0, 3, 6], [3, 3, 3, 3, 3, 3], [2, 2, 2, 2, 2, 2], [3, 3, 3, 3, 3, 3]))
    a = boot(spread, np.random.default_rng(5))
    if a != boot(spread, np.random.default_rng(5)) or not a[0] < stat(spread)["d"] < a[1]:
        raise ValueError(f"bootstrap interval differs: {a}")
    rng = np.random.default_rng(3)
    big = encode([((f"p{i % 20}", 0, i % 2), g1, g2, g3) for i in range(4000)
                  for g1, g2, g3 in [tuple(rng.choice(list("abcd"), 3, p=[.4, .3, .2, .1]))]])
    nl = null(big, np.random.default_rng(4), 400)
    if abs(nl.mean()) > 4 * nl.std() / 20:
        raise ValueError(f"exchange null is off centre: {nl.mean()} {nl.std()}")
    full = plant(big, big["lo"], 1.0, np.random.default_rng(1), "off")
    if not (full == big["off"]).all() or (plant(big, big["lo"], 0.0, np.random.default_rng(1), "off") != big["lo"]).any():
        raise ValueError("plant differs")
    if not (plant(big, big["lo"], 1.0, np.random.default_rng(1), "idx") == big["idx"]).all():
        raise ValueError("index plant differs")
    q, got = calibrate(big, 1.10, "off")
    if abs(got - 1.10) > .02 or not 0 < q < 1:
        raise ValueError(f"calibration differs: {q} {got}")
    cases = [(False, .1, .3, "untestable"), (True, .01, .3, "glance"), (True, -.3, -.01, "index"), (True, -.1, .2, "neither"), (True, 0.0, .2, "neither"),
             (True, -.2, 0.0, "neither")]
    got = [verdict(*x[:3]) for x in cases]
    if got != [x[3] for x in cases]:
        raise ValueError(f"verdict fixture differs: {got}")
    if enough(15) or not enough(16):
        raise ValueError("gate threshold differs")
    if diff(1.5, 1.0) != .5:
        raise ValueError("difference sign differs")


if __name__ == "__main__":
    dl, out = Path(ARGS[4]).resolve(), Path(ARGS[5]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    phase, rest = ARGS[6], [a for a in ARGS[7:] if not a.startswith("--")]
    names = rest[0].split(",") if rest else list(READINGS)
    if phase == "fixture":
        fixture()
        print("fixture ok")
    elif phase == "repro":
        run_repro(dl, out, names)
    elif phase == "gate":
        run_gate(dl, out, names)
    elif phase == "score":
        run_score(dl, out, names)
    else:
        run_report(out)
