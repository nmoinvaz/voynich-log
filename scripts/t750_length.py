"""T750. Is the long final-line excess of doubtful marks beyond line length? Plan: results/t750/plan.md.

Usage: t750_length.py REPO BIBLES SCRIPTS DL OUTDIR fixture|gate|score|report [READING] [--mutate=NAME]
"""
import json
import sys
from itertools import combinations
from math import isclose
from pathlib import Path
from random import Random
from statistics import fmean

import numpy as np

ARGS = sys.argv[:]
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.argv = ARGS[:5]
import t746_long as T  # noqa: E402
sys.argv = ARGS

F, L, check = T.F, T.L, T.check
MUTATE = next((a.split("=")[1] for a in ARGS if a.startswith("--mutate=")), "")
SEED, DRAWS, COPIES, RAISE, NEED = 750, 10000, 20, 1.3, 16
READERS, GROUPS, SAMPLES = T.READERS, T.GROUPS, T.SAMPLES
BANDS = ("1-4", "5-7", "8-10", "11+")
PAGE_EXCHANGE = {"ZL": 1.447, "GC": 1.434}


def band(n):
    return sum(n > cut for cut in ((4, 6, 10) if MUTATE == "bands" else (4, 7, 10)))


def strata(rec):
    """One page's strata: band to [gaps, marks, per group [gaps, marks]]."""
    out = {}
    for trial, role, long in rec:
        s = out.setdefault(band(len(trial)), [0, 0, [[0, 0] for _ in GROUPS]])
        s[0] += len(trial)
        s[1] += sum(trial)
        g = T.group_of(role, long)
        if g is not None:
            s[2][g][0] += len(trial)
            s[2][g][1] += sum(trial)
    return out


def expected(n, m, ng):
    return m * ng / (n + 1 if MUTATE == "expect" else n)


def terms(page, g, only=None, movable=False):
    """(observed, expected) marks of group g on one page."""
    obs = exp = 0
    for b, (n, m, per) in page.items():
        ng, mg = per[g]
        if (only is not None and b != only) or (movable and ng == n):
            continue
        obs += mg
        exp += expected(n, m, ng)
    return obs, exp


def ratio(pages, g, only=None, movable=False):
    values = [terms(p, g, only, movable) for p in pages]
    r, low, high, empty = F.interval(values, Random(SEED))
    gaps = sum(per[g][0] for p in pages for b, (n, _, per) in p.items()
               if (only is None or b == only) and not (movable and per[g][0] == n))
    return dict(gaps=gaps, marks=sum(o for o, _ in values), expected=sum(e for _, e in values), ratio=float(r),
                low=float(low), high=float(high), empty=int(empty))


def exchange(pages, rng):
    """10,000 exchanges of each stratum's marks among its gaps. Pooled null per group and the exact means."""
    null = np.zeros((DRAWS, len(GROUPS)), dtype=np.int64)
    exact = np.zeros(len(GROUPS))
    for page in pages:
        if MUTATE == "pooled":
            page = {0: [sum(s[0] for s in page.values()), sum(s[1] for s in page.values()),
                        [[sum(s[2][g][k] for s in page.values()) for k in (0, 1)] for g in range(len(GROUPS))]]}
        for b in sorted(page):
            n, m, per = page[b]
            if m:
                edges = np.cumsum([0] + [ng for ng, _ in per])
                idx = np.array([rng.sample(range(n), m) for _ in range(DRAWS)])
                null += np.stack([((idx >= edges[g]) & (idx < edges[g + 1])).sum(axis=1) for g in range(len(GROUPS))],
                                 axis=1)
            exact += [expected(n, m, ng) for ng, _ in per]
    return null, exact


def raised_copy(pages, rng, factor):
    """An exchanged copy with long final lines' per-gap rate raised; returns the ratio and its interval's low end."""
    factor = 1.0 if MUTATE == "noraise" else factor
    values = []
    for page in pages:
        obs = exp = 0
        for b in sorted(page):
            n, m, per = page[b]
            nf = per[0][0]
            slots = rng.sample(range(n), m) if m else []
            fin = sum(s < nf for s in slots)
            r = m / n
            q = min(1.0, (factor - 1) * r / (1 - r)) if r < 1 else 0.0
            add = sum(rng.random() < q for _ in range(nf - fin))
            obs += fin + add
            exp += expected(n, m + add, nf)
        values.append((obs, exp))
    r, low, _, _ = F.interval(values, Random(SEED))
    return float(r), float(low)


def gate_sample(pages):
    rng = Random(SEED)
    raised = [raised_copy(pages, rng, RAISE) for _ in range(COPIES)]
    plain = [raised_copy(pages, rng, 1.0) for _ in range(COPIES)]
    held = [(per[0][0], 0 < m < n and per[0][0] < n) for p in pages for n, m, per in p.values()]
    return dict(detected=sum(low > 1 for _, low in raised), unraised_detected=sum(low > 1 for _, low in plain),
                planted=fmean(r for r, _ in raised), unraised_ratio=fmean(r for r, _ in plain),
                long_final_gaps=sum(n for n, _ in held), movable_gaps=sum(n for n, free in held if free))


def decision(pairs):
    """pairs of (low, high), one per reading."""
    if all(low > 1 or (MUTATE == "edge" and low >= 1) for low, _ in pairs):
        return "beyond length"
    if all(low <= 1 <= high for low, high in pairs):
        return "length only"
    return "mixed"


def matching(records):
    """Per band, long final lines' gap counts against the mean of the other lines in their stratum."""
    out = {b: [] for b in range(len(BANDS))}
    alone = [0]*len(BANDS)
    for rec in records:
        for b in range(len(BANDS)):
            lines = [(len(t), T.group_of(role, long) == 0) for t, role, long in rec if band(len(t)) == b]
            rest = [n for n, final in lines if not final]
            for n, final in lines:
                if final and rest:
                    out[b].append((n, fmean(rest)))
                elif final:
                    alone[b] += 1
    return {name: dict(lines=len(out[b])+alone[b], alone=alone[b], final=fmean(n for n, _ in out[b]) if out[b] else None,
                       others=fmean(o for _, o in out[b]) if out[b] else None) for b, name in enumerate(BANDS)}


def fixture():
    check([band(n) for n in (1, 4, 5, 7, 8, 10, 11, 30)] == [0, 0, 1, 1, 2, 2, 3, 3], "bands")
    rec = [((True, False), "final", True), ((False,) * 5, "middle", True), ((True, True) + (False,) * 5, "final", True),
           ((True, False, False, False), "first", False)]
    check(strata(rec) == {0: [6, 2, [[2, 1], [0, 0], [0, 0]]], 1: [12, 2, [[7, 2], [5, 0], [0, 0]]]}, "strata")
    two = {0: [4, 2, [[4, 2], [0, 0], [0, 0]]], 1: [8, 2, [[4, 2], [0, 0], [0, 0]]]}
    check(terms(two, 0) == (4, 3) and terms(two, 0, movable=True) == (2, 1) and terms(two, 0, only=0) == (2, 2), "terms")
    page = {0: [3, 1, [[1, 0], [0, 0], [0, 0]]], 1: [7, 3, [[3, 0], [0, 0], [0, 0]]]}
    brute = 0
    for n, m, per in page.values():
        all_slots = list(combinations(range(n), m))
        brute += sum(sum(s < per[0][0] for s in c) for c in all_slots) / len(all_slots)
    check(isclose(terms(page, 0)[1], brute), "expectation by enumeration")
    null, exact = exchange([page], Random(1))
    check(isclose(exact[0], brute) and abs(null[:, 0].mean() - brute) < .05, "exchange mean")
    apart = {0: [2, 2, [[0, 0], [0, 0], [0, 0]]], 1: [3, 0, [[3, 0], [0, 0], [0, 0]]]}
    check(not exchange([apart], Random(1))[0][:, 0].any(), "marks stay in their stratum")
    check([decision(((1.1, 2), (1.2, 2))), decision(((.9, 1.1), (1.0, 1.2))), decision(((1.1, 2), (.9, 1.2))),
           decision(((1.0, 2), (1.2, 2)))] == ["beyond length", "length only", "mixed", "mixed"], "decision")
    mixed = [{1: [20, 4, [[5, 0], [0, 0], [0, 0]]]} for _ in range(300)]
    g = gate_sample(mixed)
    check(g["detected"] >= NEED and g["unraised_detected"] <= 3, f"gate separates a raise from none: {g}")
    g = gate_sample([{1: [5, 1, [[5, 0], [0, 0], [0, 0]]]} for _ in range(300)])
    check(g["detected"] == 0 and g["movable_gaps"] == 0, "a line alone in its band cannot show a raise")
    got = matching([rec])
    check(got["5-7"] == dict(lines=1, alone=0, final=7, others=5) and got["1-4"]["final"] == 2, "matching")
    print("fixture ok")


def load(repo, dl, reader):
    headers, pages = T.build(repo, dl)
    names = sorted(pages[reader])
    records = [pages[reader][p] for p in names]
    rows = [T.page_row(r) for r in records]
    check((sum(r[2][0][0] for r in rows), sum(r[2][0][1] for r in rows)) == T.KNOWN[reader],
          "long final totals agree with T740")
    return headers, names, records, rows


def run_gate(repo, dl, out, reader):
    headers, names, records, _ = load(repo, dl, reader)
    pages = [strata(r) for r in records]
    res = dict(reading=reader, raise_by=RAISE, copies=COPIES, need=NEED, samples={})
    for sample in SAMPLES:
        chosen = [p for name, p in zip(names, pages) if L.subset(headers, name, sample)]
        res["samples"][sample] = dict(gate_sample(chosen), pages=len(chosen))
    res["testable"] = res["samples"]["All"]["detected"] >= NEED
    (out / f"gate_{reader}.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


def run_score(repo, dl, out, reader):
    if not all(json.loads((out / f"gate_{r}.json").read_text())["testable"] for r in READERS):
        print("untestable at the gate: no ratio computed")
        (out / f"score_{reader}.json").write_text(json.dumps(dict(untestable=True)))
        return
    headers, names, records, rows = load(repo, dl, reader)
    page_only = sum(r[2][0][1] for r in rows) / sum(T.expected(r[0], r[1], r[2][0][0]) for r in rows)
    check(round(page_only, 3) == PAGE_EXCHANGE[reader], "page exchange agrees with T746")
    pages = [strata(r) for r in records]
    null, exact = exchange(pages, Random(SEED))
    check(np.all(np.abs(null.mean(axis=0) - exact) <= 6 * null.std(axis=0) / DRAWS ** .5 + 1e-9), "exchange mean")
    res = dict(reading=reader, page_exchange=page_only, samples={})
    for sample in SAMPLES:
        chosen = [p for name, p in zip(names, pages) if L.subset(headers, name, sample)]
        res["samples"][sample] = dict(pages=len(chosen), groups={name: ratio(chosen, g) for g, name in enumerate(GROUPS)},
                                      movable=ratio(chosen, 0, movable=True))
    for g, name in enumerate(GROUPS):
        got = res["samples"]["All"]["groups"][name]
        check(isclose(got["expected"], exact[g]), "expectations agree")
        got.update(sim=float(null[:, g].mean()), sd=float(null[:, g].std()),
                   p_up=float((1 + np.count_nonzero(null[:, g] >= got["marks"])) / (DRAWS + 1)))
    res["bands"] = {name: ratio(pages, 0, only=b) for b, name in enumerate(BANDS)}
    res["matching"] = matching(records)
    (out / f"score_{reader}.json").write_text(json.dumps(res, indent=1))
    print("scored", reader)


def fmt(x, d=3):
    return "—" if x is None or x != x else f"{x:.{d}f}"


def run_report(out):
    gates = {r: json.loads((out / f"gate_{r}.json").read_text()) for r in READERS}
    md = ["# T750: is the long final-line excess of doubtful marks beyond line length?", "",
          "## Gate (long final lines' per-gap rate raised by 1.3, 20 exchanged copies)", "",
          "| Sample | Reading | Pages | Long final gaps | Movable gaps | Mean raised ratio | Detected | Unraised ratio |"
          " Unraised detected |", "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for sample in SAMPLES:
        for r in READERS:
            g = gates[r]["samples"][sample]
            md.append(f"| {sample} | {r} | {g['pages']} | {g['long_final_gaps']} | {g['movable_gaps']} |"
                      f" {g['planted']:.3f} | {g['detected']} | {g['unraised_ratio']:.3f} | {g['unraised_detected']} |")
    s = {r: json.loads((out / f"score_{r}.json").read_text()) for r in READERS}
    if any(v.get("untestable") for v in s.values()):
        md += ["", "**Untestable at the gate. No ratio was computed.**"]
    else:
        finals = [s[r]["samples"]["All"]["groups"]["Long final"] for r in READERS]
        md += ["", f"**Decision: {decision([(f['low'], f['high']) for f in finals])}.**", "",
               "## Marks per gap against the same-band exchange", "",
               "| Sample | Group | Reading | Pages | Gaps | Marks | Expected | Ratio | Low | High |",
               "|---|---|---|---:|---:|---:|---:|---:|---:|---:|"]

        def line(first, x):
            return (f"| {first} | {x['gaps']} | {x['marks']} | {x['expected']:.2f} | {fmt(x['ratio'])} |"
                    f" {fmt(x['low'])} | {fmt(x['high'])} |")

        for sample in SAMPLES:
            for g in GROUPS:
                for r in READERS:
                    v = s[r]["samples"][sample]
                    md.append(line(f"{sample} | {g} | {r} | {v['pages']}", v["groups"][g]))
        md += ["", "## Long final lines over movable strata only", "",
               "| Sample | Reading | Gaps | Marks | Expected | Ratio | Low | High |", "|---|---|---:|---:|---:|---:|---:|---:|"]
        md += [line(f"{sample} | {r}", s[r]["samples"][sample]["movable"]) for sample in SAMPLES for r in READERS]
        md += ["", "## Long final lines by band, all pages", "",
               "| Band | Reading | Gaps | Marks | Expected | Ratio | Low | High |", "|---|---|---:|---:|---:|---:|---:|---:|"]
        md += [line(f"{b} | {r}", s[r]["bands"][b]) for b in BANDS for r in READERS]
        md += ["", "## Band match: usable gaps per line", "",
               "| Band | Reading | Long final lines | Alone in stratum | Their mean gaps | Stratum-mates' mean gaps |",
               "|---|---|---:|---:|---:|---:|"]
        for b in BANDS:
            for r in READERS:
                m = s[r]["matching"][b]
                md.append(f"| {b} | {r} | {m['lines']} | {m['alone']} | {fmt(m['final'], 2)} | {fmt(m['others'], 2)} |")
        md += ["", "## Exchange check, all pages (10,000 exchanges, Random(750))", "",
               "| Group | Reading | Exact mean | Simulated mean | Null SD | Upper tail p |", "|---|---|---:|---:|---:|---:|"]
        for g in GROUPS:
            for r in READERS:
                x = s[r]["samples"]["All"]["groups"][g]
                md.append(f"| {g} | {r} | {x['expected']:.2f} | {x['sim']:.2f} | {x['sd']:.2f} | {x['p_up']:.4f} |")
    (out / "tables.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    phase = ARGS[6]
    if phase == "fixture":
        fixture()
    else:
        repo, dl, out = Path(ARGS[1]), Path(ARGS[4]), Path(ARGS[5])
        if phase == "gate":
            run_gate(repo, dl, out, ARGS[7])
        elif phase == "score":
            run_score(repo, dl, out, ARGS[7])
        else:
            run_report(out)
