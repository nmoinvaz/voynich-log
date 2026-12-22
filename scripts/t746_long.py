"""T746. Do all long lines carry extra doubtful marks per gap, or only full paragraph-final ones? Plan: results/t746/plan.md.

Usage: t746_long.py REPO BIBLES SCRIPTS DL OUTDIR fixture|gate|score|report [READING] [--mutate=NAME]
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
import t740_final as F  # noqa: E402
sys.argv = ARGS

L, check = F.L, F.check
MUTATE = next((a.split("=")[1] for a in ARGS if a.startswith("--mutate=")), "")
SEED, DRAWS, BOOT, COPIES, RAISE, NEED = 746, 10000, 2000, 20, 1.3, 16
READERS = ("ZL", "GC")
GROUPS = ("Long final", "Long middle", "Long first")
SAMPLES = ("All", "A", "B")
KNOWN = {"ZL": (752, 90), "GC": (1216, 133)}


def position(i, n):
    return .5 if n == 1 else i / (n - 1)


def build(repo, dl):
    """pages[reader][page] = list of (trial, role, long) for every line with a usable gap, trial being its tuple of marks."""
    seen, made = [], []
    real, plain = L.gaps, L.Line

    def spy(words, seps):
        seen.append(real(words, seps))
        return seen[-1]

    def line(k, n, marked, flags):
        check(len(seen[-1]) == n and sum(seen[-1]) == marked, "recorded gaps")
        made.append((k, tuple(seen[-1])))
        return plain(k, n, marked, flags)

    L.gaps, L.Line = spy, line
    try:
        headers, data, counts = L.read(repo, dl)
    finally:
        L.gaps, L.Line = real, plain
    check(len(made) == counts[0][4] + counts[1][4], "recorded lines")
    trials = {"ZL": dict(made[:counts[0][4]]), "GC": dict(made[counts[0][4]:])}
    words = F.words_of(repo, dl)
    pages = {}
    for reader, by_page in data.items():
        pages[reader] = {}
        for p, lines in by_page.items():
            wc = {k: len(words[reader][k]) for k in lines}
            mid = median(wc.values())
            pages[reader][p] = [(trials[reader][k], F.role(ln.flags), wc[k] >= mid) for k, ln in lines.items()]
    return headers, pages


def group_of(role, long):
    if not long:
        return None
    return {"final": 0, "middle": 1, "first": 2}.get(role)


def page_row(rec):
    """N gaps, M marks, then per group (gaps, marks, sum of mark positions, sum of gap positions)."""
    n = sum(len(t) for t, _, _ in rec)
    m = sum(sum(t) for t, _, _ in rec)
    per = []
    for g in range(len(GROUPS)):
        ng = mg = sp = sg = 0
        for t, r, lg in rec:
            if group_of(r, lg) == g:
                ng += len(t)
                mg += sum(t)
                pos = [position(i, len(t)) for i in range(len(t))]
                sp += sum(x for x, v in zip(pos, t) if v)
                sg += sum(pos)
        per.append((ng, mg, sp, sg))
    return n, m, per


def expected(n, m, ng):
    return m * ng / (n + 1 if MUTATE == "expect" else n)


def boot(values, stat, rng, paired=True):
    """values (pages, k) of additive per-page terms; stat maps sums (B, k) to (B, s). Returns (point, low, high) arrays and empty draws."""
    values = np.asarray(values, dtype=float)
    n = len(values)
    if MUTATE == "unpaired" and paired:
        d1 = np.array([rng.choices(range(n), k=n) for _ in range(BOOT)])
        d2 = np.array([rng.choices(range(n), k=n) for _ in range(BOOT)])
        sums = values[d1].sum(axis=1)
        other = values[d2].sum(axis=1)
        sums[:, 2:4] = other[:, 2:4]
    else:
        draws = np.array([rng.choices(range(n), k=n) for _ in range(BOOT)])
        sums = values[draws].sum(axis=1)
    with np.errstate(divide="ignore", invalid="ignore"):
        s = stat(sums)
        point = stat(values.sum(axis=0)[None, :])[0]
    bad = np.isnan(s).any(axis=1)
    keep = s[~bad]
    if not len(keep):
        nan = np.full(s.shape[1], np.nan)
        return point, nan, nan, int(bad.sum())
    return point, np.percentile(keep, 2.5, axis=0), np.percentile(keep, 97.5, axis=0), int(bad.sum())


def ratio_stat(s):
    """s columns: of, ef, om, em, o1, e1."""
    rf, rm, r1 = s[:, 0] / s[:, 1], s[:, 2] / s[:, 3], s[:, 4] / s[:, 5]
    return np.stack([rf, rm, r1, rf - rm, rf - r1], axis=1)


def decision(diffs, middles):
    if all(d[0] > 0 or (MUTATE == "edge" and d[0] >= 0) for d in diffs):
        return "final-specific"
    if all(d[0] <= 0 <= d[1] for d in diffs) and all(m[0] > 1 for m in middles):
        return "length-general"
    return "mixed"


def raised_copy(rows, rng, factor):
    """An exchanged copy of a reading's marks with long final lines' per-gap rate raised; returns the paired interval of final minus middle."""
    factor = 1.0 if MUTATE == "noraise" else factor
    vals = []
    for n, m, per in rows:
        nf, nm = per[0][0], per[1][0]
        slots = rng.sample(range(n), m) if m else []
        fin = sum(s < nf for s in slots)
        mid = sum(nf <= s < nf + nm for s in slots)
        r = m / n if n else 0
        q = min(1.0, (factor - 1) * r / (1 - r)) if r < 1 else 0.0
        add = sum(rng.random() < q for _ in range(nf - fin))
        m2 = m + add
        vals.append((fin + add, expected(n, m2, nf), mid, expected(n, m2, nm), 0, 1))
    point, low, high, _ = boot(vals, ratio_stat, Random(SEED))
    return low[3], high[3]


def gate_reading(rows, factor=RAISE):
    rng = Random(SEED)
    hits = int(sum(raised_copy(rows, rng, factor)[0] > 0 for _ in range(COPIES)))
    fp = int(sum(raised_copy(rows, rng, 1.0)[0] > 0 for _ in range(COPIES)))
    return hits, fp


def fixture():
    from itertools import combinations
    from math import isclose
    check(group_of("final", True) == 0 and group_of("middle", True) == 1 and group_of("first", True) == 2
          and group_of("single", True) is None and group_of("final", False) is None, "groups")
    check(position(0, 1) == .5 and position(0, 4) == 0 and isclose(position(1, 4), 1 / 3) and position(3, 4) == 1, "positions")
    n, m, nf = 7, 3, 3
    avg = sum(sum(s < nf for s in c) for c in combinations(range(n), m)) / sum(1 for _ in combinations(range(n), m))
    check(isclose(avg, expected(n, m, nf)), "expectation by enumeration")
    rec = [((True, False, True, False), "final", True), ((False, True), "middle", True), ((True,), "first", False)]
    row = page_row(rec)
    check(row[0] == 7 and row[1] == 4 and row[2][0][:2] == (4, 2) and isclose(row[2][0][2], 2 / 3) and row[2][0][3] == 2.0 and row[2][1][:2] == (2, 1) and row[2][2][0] == 0, "page row")
    point, low, high, _ = boot([(2, 1, 0, 1, 0, 1), (0, 1, 2, 1, 0, 1)], ratio_stat, Random(1))
    check(np.allclose([point[3], low[3], high[3]], [0, -2, 2]), "paired weights")
    point, low, high, _ = boot([(1, 1, 1, 1, 0, 1), (3, 1, 3, 1, 0, 1)], ratio_stat, Random(1))
    check(low[3] == 0 and high[3] == 0, "pairing keeps pages together")
    up = ((.1, .5), (.2, .6))
    flat = ((-.1, .5), (0.0, .6))
    check([decision(up, ((1.1, 2), (1.2, 2))), decision(flat, ((1.1, 2), (1.2, 2))), decision(flat, ((.9, 2), (1.2, 2))),
           decision(((0.0, .5), (.2, .6)), ((.9, 2), (.9, 2)))] == ["final-specific", "length-general", "mixed", "mixed"], "decision")
    rows = [(20, 4, [(4, 0, 0, 0), (4, 0, 0, 0), (0, 0, 0, 0)]) for _ in range(300)]
    h, f = gate_reading(rows)
    check(h >= NEED and f <= 3, f"gate separates a raise from none: {h}, {f}")
    print("fixture ok")


def exchange(rows, rng):
    """10,000 exchanges of each page's marks among its usable gaps. Pooled null per group and the exact means."""
    null = np.zeros((DRAWS, len(GROUPS)), dtype=np.int64)
    exact = np.zeros(len(GROUPS))
    for n, m, per in rows:
        gaps = [g[0] for g in per]
        edges = np.cumsum([0] + gaps)
        if m:
            idx = np.array([rng.sample(range(n), m) for _ in range(DRAWS)])
            null += np.stack([((idx >= edges[g]) & (idx < edges[g + 1])).sum(axis=1) for g in range(len(GROUPS))], axis=1)
        exact += [expected(n, m, g) for g in gaps]
    return null, exact


def page_values(rows):
    """Per page additive terms for the ratio and position statistics, columns as in ratio_stat then position terms."""
    out = []
    for n, m, per in rows:
        v = []
        for g in (0, 1, 2):
            ng, mg, sp, sg = per[g]
            v += [mg, expected(n, m, ng)]
        for g in (0, 1):
            ng, mg, sp, sg = per[g]
            e = expected(n, m, ng)
            mu = sg / ng if ng else 0.0
            v += [sp, mg, e * mu, e]
        out.append(v)
    return out


def position_stat(s):
    """s columns after the six ratio terms: spf, mf, Emuf, Ef, spm, mm, Emum, Em."""
    s = s[:, 6:]
    of, ef = s[:, 0] / s[:, 1], s[:, 2] / s[:, 3]
    om, em = s[:, 4] / s[:, 5], s[:, 6] / s[:, 7]
    return np.stack([of, ef, om, em, of - ef, om - em, (of - ef) - (om - em)], axis=1)


def score_reading(reader, headers, pages):
    names = sorted(pages)
    rows = [page_row(pages[p]) for p in names]
    check((sum(r[2][0][0] for r in rows), sum(r[2][0][1] for r in rows)) == KNOWN[reader], "long final totals agree with T740")
    null, exact = exchange(rows, Random(SEED))
    mean = null.mean(axis=0)
    check(np.all(np.abs(mean - exact) <= 6 * null.std(axis=0) / DRAWS ** .5 + 1e-9), "exchange mean")
    values = np.array(page_values(rows))
    out = {}
    for sample in SAMPLES:
        keep = [i for i, p in enumerate(names) if L.subset(headers, p, sample)]
        v = values[keep]
        rp, rl, rh, rempty = boot(v, ratio_stat, Random(SEED))
        pp, pl, ph, pempty = boot(v, position_stat, Random(SEED))
        res = dict(reading=reader, sample=sample, pages=len(keep), empty=rempty, pos_empty=pempty)
        for g, gname in enumerate(GROUPS):
            res[gname] = dict(gaps=sum(rows[i][2][g][0] for i in keep), marks=sum(rows[i][2][g][1] for i in keep),
                              expected=float(v[:, 2 * g + 1].sum()), ratio=float(rp[g]), low=float(rl[g]), high=float(rh[g]))
        res["Final minus middle"] = [float(rp[3]), float(rl[3]), float(rh[3])]
        res["Final minus first"] = [float(rp[4]), float(rl[4]), float(rh[4])]
        res["position"] = {k: [float(pp[i]), float(pl[i]), float(ph[i])] for i, k in enumerate(
            ("obs final", "exp final", "obs middle", "exp middle", "excess final", "excess middle", "excess difference"))}
        if sample == "All":
            res["exchange"] = {gname: dict(exact=float(exact[g]), sim=float(mean[g]), sd=float(null[:, g].std()),
                                           p_up=float((1 + np.count_nonzero(null[:, g] >= res[gname]["marks"])) / (DRAWS + 1)))
                               for g, gname in enumerate(GROUPS)}
        out[sample] = res
    return out


def run_gate(repo, dl, out, reader):
    headers, pages = build(repo, dl)
    rows = [page_row(pages[reader][p]) for p in sorted(pages[reader])]
    check((sum(r[2][0][0] for r in rows), sum(r[2][0][1] for r in rows)) == KNOWN[reader], "long final totals agree with T740")
    hits, fp = gate_reading(rows)
    res = dict(reading=reader, raise_by=RAISE, copies=COPIES, detected=hits, unraised_detected=fp, need=NEED, testable=hits >= NEED,
               pages=len(rows), long_final_gaps=sum(r[2][0][0] for r in rows))
    (out / f"gate_{reader}.json").write_text(json.dumps(res, indent=1))
    print(res)


def run_score(repo, dl, out, reader):
    gates = [json.loads((out / f"gate_{r}.json").read_text()) for r in READERS]
    if not all(g["testable"] for g in gates):
        print("untestable at the gate: no long-middle or long-first ratio computed")
        (out / f"score_{reader}.json").write_text(json.dumps(dict(untestable=True)))
        return
    headers, pages = build(repo, dl)
    res = score_reading(reader, headers, pages[reader])
    (out / f"score_{reader}.json").write_text(json.dumps(res, indent=1))
    print("scored", reader)


def fmt(x, d=3):
    return "—" if x != x else f"{x:.{d}f}"


def run_report(out):
    gates = [json.loads((out / f"gate_{r}.json").read_text()) for r in READERS]
    md = ["# T746: do all long lines carry extra doubtful marks per gap, or only paragraph-final ones?\n",
          "## Gate (long final lines' per-gap rate raised by 1.3, 20 exchanged copies)\n",
          "| Reading | Detected of 20 | Unraised copies detected | Need | Testable |", "|---|---|---|---|---|"]
    md += [f"| {g['reading']} | {g['detected']} | {g['unraised_detected']} | {g['need']} | {'yes' if g['testable'] else 'no'} |" for g in gates]
    s = {r: json.loads((out / f"score_{r}.json").read_text()) for r in READERS}
    if any(v.get("untestable") for v in s.values()):
        md += ["", "**Untestable at the gate. No long-middle or long-first ratio was computed.**"]
        (out / "tables.md").write_text("\n".join(md) + "\n")
        print("\n".join(md))
        return
    d = [s[r]["All"]["Final minus middle"][1:] for r in READERS]
    mids = [(s[r]["All"]["Long middle"]["low"], s[r]["All"]["Long middle"]["high"]) for r in READERS]
    md += ["", f"**Decision: {decision(d, mids)}.** Final-specific if both difference intervals lie above 0; length-general if both include 0 and both long-middle intervals lie above 1.\n",
           "## Marks per gap against the page exchange\n",
           "| Sample | Group | Reading | Pages | Gaps | Marks | Expected | Ratio | Low | High |", "|---|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for sample in SAMPLES:
        for g in GROUPS:
            for r in READERS:
                v = s[r][sample]
                x = v[g]
                md.append(f"| {sample} | {g} | {r} | {v['pages']} | {x['gaps']} | {x['marks']} | {x['expected']:.2f} | {fmt(x['ratio'])} | {fmt(x['low'])} | {fmt(x['high'])} |")
    md += ["", "## Paired difference of ratios (paired page bootstrap, 2,000 draws, Random(746))\n",
           "| Sample | Reading | Final minus middle | Low | High | Final minus first | Low | High | Empty draws |", "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for sample in SAMPLES:
        for r in READERS:
            v = s[r][sample]
            a, b = v["Final minus middle"], v["Final minus first"]
            md.append(f"| {sample} | {r} | {fmt(a[0])} | {fmt(a[1])} | {fmt(a[2])} | {fmt(b[0])} | {fmt(b[1])} | {fmt(b[2])} | {v['empty']} |")
    md += ["", "## Mean relative gap position of the marks (0 first gap, 1 last gap) against the exchange expectation\n",
           "| Sample | Reading | Final obs | Final exp | Final excess (low, high) | Middle obs | Middle exp | Middle excess (low, high) | Difference (low, high) |",
           "|---|---|---:|---:|---|---:|---:|---|---|"]
    for sample in SAMPLES:
        for r in READERS:
            p = s[r][sample]["position"]
            md.append(f"| {sample} | {r} | {fmt(p['obs final'][0])} | {fmt(p['exp final'][0])} | {fmt(p['excess final'][0])} ({fmt(p['excess final'][1])}, {fmt(p['excess final'][2])}) "
                      f"| {fmt(p['obs middle'][0])} | {fmt(p['exp middle'][0])} | {fmt(p['excess middle'][0])} ({fmt(p['excess middle'][1])}, {fmt(p['excess middle'][2])}) "
                      f"| {fmt(p['excess difference'][0])} ({fmt(p['excess difference'][1])}, {fmt(p['excess difference'][2])}) |")
    md += ["", "## Exchange check, all pages (10,000 exchanges, Random(746))\n", "| Group | Reading | Exact mean | Simulated mean | Null SD | Upper tail p |", "|---|---|---:|---:|---:|---:|"]
    for g in GROUPS:
        for r in READERS:
            x = s[r]["All"]["exchange"][g]
            md.append(f"| {g} | {r} | {x['exact']:.2f} | {x['sim']:.2f} | {x['sd']:.2f} | {x['p_up']:.4f} |")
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
