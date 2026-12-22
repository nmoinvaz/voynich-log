"""T740. Do paragraph-final lines get fewer doubtful marks per usable gap? Plan: results/t740/plan.md.

Usage: t740_final.py REPO BIBLES SCRIPTS DL OUTDIR fixture|gate|score|report [READING] [--mutate=NAME]
"""
import json
import sys
from pathlib import Path
from random import Random
from statistics import median

import numpy as np

ARGS = sys.argv[:]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.argv = ARGS[:5]
import t735_lines as L  # noqa: E402
sys.argv = ARGS

check, joins = L.check, L.joins
MUTATE = next((a.split("=")[1] for a in ARGS if a.startswith("--mutate=")), "")
SEED, DRAWS, BOOT, COPIES, THIN, NEED = 740, 10000, 2000, 20, .8, 16
READERS = ("ZL", "GC")
GROUPS = ("Final", "First", "Middle", "Final short", "Final long")
SAMPLES = ("All", "A", "B")


def role(flags):
    if "Final" in flags and "First" in flags:
        return "single"
    return "final" if "Final" in flags else "first" if "First" in flags else "middle"


def words_of(repo, dl):
    out = {}
    for name, path, mapping in [("ZL", repo / "voynich_20261028/data/ZL3b-n.txt", None),
                                ("GC", dl / "ivtff/GC2a-n.txt", joins.lines.gc.mapping.tables()["GC"])]:
        out[name] = joins.lines.read(path, mapping)[1]
    return out


def build(repo, dl):
    """pages[reader][page] = list of (gaps, marks, group labels) for every line with at least one usable gap."""
    headers, data, _ = L.read(repo, dl)
    words = words_of(repo, dl)
    pages = {}
    for reader, by_page in data.items():
        pages[reader] = {}
        for p, lines in by_page.items():
            wc = {k: len(words[reader][k]) for k in lines}
            mid = median(wc.values())
            rec = []
            for k, ln in lines.items():
                r = role(ln.flags)
                lab = {"Final": r == "final", "First": r == "first", "Middle": r == "middle",
                       "Final short": r == "final" and wc[k] < mid, "Final long": r == "final" and wc[k] >= mid}
                rec.append((ln.n, ln.marked, tuple(lab[g] for g in GROUPS)))
            pages[reader][p] = rec
    return headers, pages


def page_row(rec):
    """Per page: total gaps N, total marks M, and per group (gaps in group, marks in group)."""
    n, m = sum(r[0] for r in rec), sum(r[1] for r in rec)
    per = [(sum(r[0] for r in rec if r[2][g]), sum(r[1] for r in rec if r[2][g])) for g in range(len(GROUPS))]
    return n, m, per


def expected(n, m, ng):
    return m * ng / (n + 1 if MUTATE == "expect" else n)


def percentile(values, q):
    return float(np.percentile(values, q))


def interval(obs_exp, rng=None):
    """obs_exp: list of (observed, expected) per page. Returns ratio, low, high, empty draws."""
    values = np.array(obs_exp, dtype=float)
    n = len(values)
    rng = rng or Random(SEED)
    draws = np.array([rng.choices(range(n), k=n) for _ in range(BOOT)])
    sums = values[draws].sum(axis=1)
    with np.errstate(divide="ignore", invalid="ignore"):
        v = sums[:, 0] / sums[:, 1]
    keep = np.sort(v[~np.isnan(v)])
    a, b = values.sum(axis=0)
    if not len(keep) or b == 0:
        return float("nan"), float("nan"), float("nan"), BOOT - len(keep)
    return a / b, percentile(keep, 2.5), percentile(keep, 97.5), BOOT - len(keep)


def decision(zl, gc):
    if all(v[2] < 1 or (MUTATE == "edge" and v[2] <= 1) for v in (zl, gc)):
        return "room"
    if all(v[1] <= 1 <= v[2] for v in (zl, gc)):
        return "gap count"
    return "mixed"


def copy_ratio(rows, rng, keep):
    """One exchanged copy of a reading's marks, final-line marks thinned to keep; returns the final-line interval."""
    keep = 1.0 if MUTATE == "nothin" else keep
    obs_exp = []
    for n, m, per in rows:
        nf = per[0][0]
        slots = rng.sample(range(n), m) if m else []
        final = sum(s < nf for s in slots)
        kept = sum(rng.random() < keep for _ in range(final))
        m2 = m - (final - kept)
        obs_exp.append((kept, expected(n, m2, nf)))
    return interval(obs_exp, Random(SEED))


def gate_reading(rows, thin=THIN):
    rng = Random(SEED)
    hits = fp = 0
    for _ in range(COPIES):
        hits += copy_ratio(rows, rng, thin)[2] < 1
    for _ in range(COPIES):
        fp += copy_ratio(rows, rng, 1.0)[2] < 1
    return hits, fp


def fixture():
    check(role({"Final", "First"}) == "single" and role({"Final"}) == "final" and role({"First"}) == "first"
          and role({"Middle"}) == "middle", "roles")
    from itertools import combinations
    from math import isclose
    n, m, nf = 7, 3, 3
    avg = sum(sum(s < nf for s in c) for c in combinations(range(n), m)) / sum(1 for _ in combinations(range(n), m))
    check(isclose(avg, expected(n, m, nf)), "expectation by enumeration")
    check(np.allclose(interval([(0, 2), (6, 1)])[:3], (2, 0, 6)), "page weights")
    low, high = (1.0, .8, .9, 0), (1.0, .7, 1.1, 0)
    check([decision(low, low), decision(high, high), decision(low, high)] == ["room", "gap count", "mixed"], "decision")
    edge = (1.0, 1.0, 1.0, 0)
    check(decision(edge, edge) == "gap count", "edge: interval ending at one is not below one")
    rows = [(20, 4, [(4, 0)] + [(0, 0)] * 4) for _ in range(300)]
    h, f = gate_reading(rows)
    check(h >= NEED and f <= 3, f"gate separates thinning from none: {h}, {f}")
    h2, _ = gate_reading(rows, 1.0)
    check(h2 <= 3, "no thinning is not detected")
    print("fixture ok")


def exchange_page_counts(rows, rng):
    """Simulated marks on each group per draw, pooled over pages: array (DRAWS, groups), plus exact means."""
    null = np.zeros((DRAWS, len(GROUPS)), dtype=np.int64)
    exact = np.zeros(len(GROUPS))
    pagenull = []
    for n, m, per in rows:
        gaps = np.array([g for g, _ in per])
        if m:
            idx = np.array([rng.sample(range(n), m) for _ in range(DRAWS)])
            c = np.stack([(idx < g).sum(axis=1) for g in gaps], axis=1)
        else:
            c = np.zeros((DRAWS, len(GROUPS)), dtype=np.int64)
        null += c
        pagenull.append(c.mean(axis=0))
        exact += np.array([expected(n, m, g) for g in gaps])
    return null, exact, np.array(pagenull)


def score_reading(reader, headers, pages):
    names = sorted(pages)
    rows = {p: page_row(pages[p]) for p in names}
    rng = Random(SEED)
    out = {}
    ordered = [rows[p] for p in names]
    null, exact, pagenull = exchange_page_counts(ordered, rng)
    mean_sim = null.mean(axis=0)
    check(np.all(np.abs(mean_sim - exact) <= 6 * null.std(axis=0) / DRAWS ** .5 + 1e-9), "exchange mean")
    for sample in SAMPLES:
        keep = [i for i, p in enumerate(names) if L.subset(headers, p, sample)]
        for g, gname in enumerate(GROUPS):
            obs_exp = [(rows[names[i]][2][g][1], expected(rows[names[i]][0], rows[names[i]][1], rows[names[i]][2][g][0])) for i in keep]
            obs = sum(a for a, _ in obs_exp)
            r, lo, hi, empty = interval(obs_exp)
            out[f"{sample}|{gname}"] = dict(reading=reader, sample=sample, group=gname, pages=len(keep), marks=obs,
                                           gaps=sum(rows[names[i]][2][g][0] for i in keep), expected=sum(e for _, e in obs_exp),
                                           ratio=r, low=lo, high=hi, empty=empty)
            if sample == "All":
                out[f"{sample}|{gname}"].update(sim_mean=float(mean_sim[g]), sim_sd=float(null[:, g].std()),
                                               p_low=float((1 + np.count_nonzero(null[:, g] <= obs)) / (DRAWS + 1)))
    return out


def run_gate(repo, dl, out, reader):
    headers, pages = build(repo, dl)
    rows = [page_row(pages[reader][p]) for p in sorted(pages[reader])]
    hits, fp = gate_reading(rows)
    res = dict(reading=reader, thin=THIN, copies=COPIES, detected=hits, unthinned_detected=fp, need=NEED, testable=hits >= NEED,
               pages=len(rows), gaps=sum(r[0] for r in rows))
    (out / f"gate_{reader}.json").write_text(json.dumps(res, indent=1))
    print(res)


def run_score(repo, dl, out, reader):
    gates = [json.loads((out / f"gate_{r}.json").read_text()) for r in READERS]
    if not all(g["testable"] for g in gates):
        print("untestable at the gate: no observed ratio computed")
        (out / f"score_{reader}.json").write_text(json.dumps(dict(untestable=True)))
        return
    headers, pages = build(repo, dl)
    res = score_reading(reader, headers, pages[reader])
    (out / f"score_{reader}.json").write_text(json.dumps(res, indent=1))
    print(json.dumps({k: (round(v["ratio"], 3), round(v["low"], 3), round(v["high"], 3)) for k, v in res.items() if k.startswith("All")}))


def fmt(x, d=3):
    return "—" if x != x else f"{x:.{d}f}"


def run_report(out):
    s = {r: json.loads((out / f"score_{r}.json").read_text()) for r in READERS}
    gates = [json.loads((out / f"gate_{r}.json").read_text()) for r in READERS]
    md = ["# T740: do paragraph-final lines get fewer doubtful marks per usable gap?\n",
          "## Gate (thinning to .8 of the per-gap rate, 20 exchanged copies)\n",
          "| Reading | Detected of 20 | Unthinned copies detected | Need | Testable |", "|---|---|---|---|---|"]
    md += [f"| {g['reading']} | {g['detected']} | {g['unthinned_detected']} | {g['need']} | {'yes' if g['testable'] else 'no'} |" for g in gates]
    if any(v.get("untestable") for v in s.values()):
        md += ["", "**Untestable at the gate. No observed ratio was computed.**"]
    else:
        pooled = {r: (s[r]["All|Final"]["ratio"], s[r]["All|Final"]["low"], s[r]["All|Final"]["high"]) for r in READERS}
        md += ["", f"**Decision: {decision(*[(*v, 0) for v in pooled.values()])}.** Room effect if both intervals lie below 1; gap count only if both include 1.\n",
               "## Marks per gap against the page exchange\n",
               "| Sample | Group | Reading | Pages | Gaps | Marks | Expected | Ratio | Low | High | Empty |", "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
        for sample in SAMPLES:
            for g in GROUPS:
                for r in READERS:
                    v = s[r][f"{sample}|{g}"]
                    md.append(f"| {sample} | {g} | {r} | {v['pages']} | {v['gaps']} | {v['marks']} | {v['expected']:.2f} | {fmt(v['ratio'])} | {fmt(v['low'])} | {fmt(v['high'])} | {v['empty']} |")
        md += ["", "## Exchange check, all pages (10,000 exchanges, Random(740))\n", "| Group | Reading | Exact mean | Simulated mean | Null SD | Lower tail p |", "|---|---|---:|---:|---:|---:|"]
        for g in GROUPS:
            for r in READERS:
                v = s[r][f"All|{g}"]
                md.append(f"| {g} | {r} | {v['expected']:.2f} | {v['sim_mean']:.2f} | {v['sim_sd']:.2f} | {v['p_low']:.4f} |")
    (out / "tables.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    repo, dl, out = Path(ARGS[1]), Path(ARGS[4]), Path(ARGS[5])
    out.mkdir(parents=True, exist_ok=True)
    phase = ARGS[6]
    if phase == "fixture":
        fixture()
    elif phase == "gate":
        run_gate(repo, dl, out, ARGS[7])
    elif phase == "score":
        run_score(repo, dl, out, ARGS[7])
    else:
        run_report(out)
