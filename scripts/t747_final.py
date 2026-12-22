"""T747. Do full paragraph-final lines end like crowded lines? Plan: results/t747/plan.md.

Usage: t747_final.py REPO BIBLES SCRIPTS DL OUTDIR repro|fixture|gate|score|report [READING SAMPLE]
"""
import hashlib
import json
import re
import sys
from collections import defaultdict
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

check, iv = L.check, L.iv
glyphs = L.joins.lines.glyphs
SEED, BOOT, COPIES, NEED, PLANT = 747, 2000, 20, 16, 1.5
READERS = ("ZL", "IT")
SAMPLES = ("B", "A", "All")
OUTCOMES = ("either", "m", "one")
WORD = re.compile(r"[a-z]+")
PATHS = {"ZL": "voynich_20261028/data/ZL3b-n.txt", "IT": "voynich_20261028/data/IT2a-n.txt"}


class Rec:
    __slots__ = ("page", "num", "n", "role", "last", "words", "full", "marked")

    def __init__(self, page, num, words, role):
        self.page, self.num, self.n, self.role, self.words = page, num, len(words), role, words
        self.last = words[-1] if words and WORD.fullmatch(words[-1]) else None
        self.full = None
        self.marked = None

    def outcome(self, kind):
        w = self.last
        m, one = w.endswith("m"), len(glyphs(w)) == 1
        return int({"either": m or one, "m": m, "one": one}[kind])


def role(flags):
    if "Final" in flags and "First" in flags:
        return "single"
    return "final" if "Final" in flags else "first" if "First" in flags else "middle"


def read_reader(repo, name, legacy=False):
    meta, loci = iv.read(repo / PATHS[name])
    loci = [r for r in loci if r["ltype"].startswith("P")]
    recs = []
    for i, r in enumerate(loci):
        toks = iv.tokens(r["raw"].replace("<~>", ""))[0] if legacy else r["toks"]
        words = ["".join(t) for t in toks]
        if words:
            recs.append(Rec(r["page"], r["num"], words, role(L.positions(loci, i))))
    by_page = defaultdict(list)
    for r in recs:
        by_page[r.page].append(r)
    for rows in by_page.values():
        mid = median(r.n for r in rows)
        for r in rows:
            r.full = r.n >= mid
    return meta, by_page


def build(repo, legacy=False):
    zl_meta, zl = read_reader(repo, "ZL", legacy)
    _, it = read_reader(repo, "IT", legacy)
    return zl_meta, {"ZL": zl, "IT": it}


def pages_of(headers, by_page, sample):
    return [p for p in sorted(by_page) if p in headers and L.subset(headers, p, sample)]


def group_of(r, which):
    if r.last is None:
        return None
    if which == "full":
        return "exp" if r.role == "final" and r.full else "ref" if r.role == "middle" else None
    if which == "short":
        return "exp" if r.role == "final" and not r.full else "ref" if r.role == "middle" else None
    return None


def strata_for(by_page, pages, which, kind):
    """{page: {word count: ([exposed outcomes], [reference outcomes])}}"""
    out = {}
    for p in pages:
        s = defaultdict(lambda: ([], []))
        for r in by_page[p]:
            g = group_of(r, which)
            if g:
                s[r.n][0 if g == "exp" else 1].append(r.outcome(kind))
        out[p] = dict(s)
    return out


def page_value(strata):
    num = den = 0.
    for e, m in strata.values():
        a, c = sum(e), sum(m)
        b, d = len(e) - a, len(m) - c
        n = a + b + c + d
        if len(e) and len(m):
            num += a * d / n
            den += b * c / n
    return num, den


_DRAWS = {}


def draws_for(n):
    if n not in _DRAWS:
        rng = Random(SEED)
        _DRAWS[n] = np.array([rng.choices(range(n), k=n) for _ in range(BOOT)])
    return _DRAWS[n]


def interval(values):
    """values: per page (num, den). Returns OR, low, high, empty draws."""
    v = np.array(values, dtype=float)
    a, b = v.sum(axis=0)
    sums = v[draws_for(len(v))].sum(axis=1)
    with np.errstate(divide="ignore", invalid="ignore"):
        r = sums[:, 0] / sums[:, 1]
    keep = np.sort(r[np.isfinite(r)])
    if not len(keep) or b == 0:
        return float("nan"), float("nan"), float("nan"), BOOT - len(keep)
    return a / b, float(np.percentile(keep, 2.5)), float(np.percentile(keep, 97.5)), BOOT - len(keep)


def mh_cells(cells):
    """Plain Mantel-Haenszel from (a, b, c, d) cells, for fixtures."""
    return sum(a * d / sum(c) for c in cells for a, b, cc, d in [c]) / sum(b * cc / sum(c) for c in cells for a, b, cc, d in [c])


def decide(lo, hi):
    if lo > 1:
        return "crowded"
    if lo <= 1 <= hi and hi < PLANT:
        return "not crowded"
    return "mixed"


def exchange_plant(strata, rng, plant):
    """One copy: exchange outcome labels within each stratum, then lift full final odds by `plant` if >1."""
    out = {}
    for p, s in strata.items():
        t = {}
        for wc, (e, m) in s.items():
            if not e or not m:
                continue
            pool = e + m
            rng.shuffle(pool)
            e2, m2 = pool[:len(e)], pool[len(e):]
            p0 = sum(pool) / len(pool)
            if plant != 1 and 0 < p0 < 1:
                q = (plant * p0 / (1 + (plant - 1) * p0) - p0) / (1 - p0)
                e2 = [1 if x or rng.random() < q else 0 for x in e2]
            t[wc] = (e2, m2)
        out[p] = t
    return out


def gate_cell(strata, plant=PLANT):
    rng = Random(SEED)
    hit = fp = narrow = 0
    for _ in range(COPIES):
        _, lo, hi, _ = interval([page_value(s) for s in exchange_plant(strata, rng, plant).values()])
        hit += lo > 1
    for _ in range(COPIES):
        _, lo, hi, _ = interval([page_value(s) for s in exchange_plant(strata, rng, 1).values()])
        fp += lo > 1
        narrow += hi < PLANT
    return hit, fp, narrow


def cls(w):
    return "-m" if w.endswith("m") else "other"


def repro(repo, out):
    meta, data = build(repo, legacy=True)
    f = {"short": [0, 0], "long": [0, 0]}
    for p, rows in data["ZL"].items():
        if meta.get(p, {}).get("L") != "B":
            continue
        for r in rows:
            w = [x for x in r.words if WORD.fullmatch(x)]
            if len(w) < 3:
                continue
            k = "short" if len(w) <= 6 else "long" if len(w) >= 10 else None
            if k:
                f[k][0] += w[-1].endswith("m")
                f[k][1] += 1
    md = ["# T747 reproduction of F086 (T089)\n",
          "Line-final -m share in ZL B paragraph lines, readable words only, through this script's loader.\n",
          "| Source | Short 3-6: -m share | Short lines | Long 10+: -m share | Long lines |", "|---|---:|---:|---:|---:|"]
    md.append(f"| F086 / results/t089.md | 7.7% | 378 | 23.5% | 1,353 |")
    md.append(f"| t089_end_forms.py rerun, current archive | 7.9% | 381 | 23.6% | 1,341 |")
    md.append(f"| t747 loader, `<~>` joined as t089 does | {f['short'][0] / f['short'][1]:.1%} | {f['short'][1]} | {f['long'][0] / f['long'][1]:.1%} | {f['long'][1]:,} |")
    (out / "repro.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
    ok = (round(f["short"][0] / f["short"][1], 3), f["short"][1], round(f["long"][0] / f["long"][1], 3), f["long"][1]) == (.079, 381, .236, 1341)
    check(ok, "loader matches the rerun of t089")


def fixture():
    check(role({"Final", "First"}) == "single" and role({"Final"}) == "final" and role({"First"}) == "first"
          and role({"Middle"}) == "middle", "roles")
    cells = [(4, 2, 1, 3), (1, 1, 1, 2)]
    pv = [(a * d / sum(c), b * cc / sum(c)) for c in cells for a, b, cc, d in [c]]
    check(abs(sum(x for x, _ in pv) / sum(y for _, y in pv) - mh_cells(cells)) < 1e-12, "MH by hand")
    s = {"p": {5: ([1, 1, 1, 0], [1, 0, 0, 0])}}
    a, b, c, d = 3, 1, 1, 3
    check(abs(page_value(s["p"])[0] / page_value(s["p"])[1] - 9.0) < 1e-12 and a * d / (b * c) == 9, "odds 9 stratum")
    check(page_value({3: ([1, 1], [])}) == (0., 0.), "one-sided stratum adds nothing")
    check(decide(1.1, 3) == "crowded" and decide(.8, 1.3) == "not crowded" and decide(.8, 1.5) == "mixed"
          and decide(.5, .9) == "mixed" and decide(1.0, 1.2) == "not crowded", "decision boundaries")
    check(abs(np.array([interval([(0, 2), (6, 1)])[:3]]) - [2, 0, 6]).max() < 1e-9, "page weights")
    rng = Random(1)
    strata = {i: {k: ([0, 1, 0, 1, 0], [0, 1, 0, 0, 1, 0, 0, 1, 0, 0]) for k in range(6)} for i in range(120)}
    hit, fp, narrow = gate_cell(strata)
    check(hit >= NEED and fp <= 3, f"gate detects odds {PLANT} and not odds 1: {hit}, {fp}")
    hit1, _, _ = gate_cell(strata, 1.0)
    check(hit1 <= 3, f"unplanted copies not detected: {hit1}")
    ex = exchange_plant(strata, rng, 1)
    check(all(sorted(ex[0][k][0] + ex[0][k][1]) == sorted(strata[0][k][0] + strata[0][k][1]) for k in range(6)),
          "exchange keeps stratum margins")
    print("fixture ok")


def gate_run(repo, out, reading, sample):
    headers, data = build(repo)
    strata = strata_for(data[reading], pages_of(headers, data[reading], sample), "full", "either")
    inf = sum(1 for s in strata.values() for e, m in s.values() if e and m)
    hit, fp, narrow = gate_cell(strata)
    res = dict(reading=reading, sample=sample, plant=PLANT, copies=COPIES, detected=hit, false_alarms=fp,
               upper_under_1_5_without_plant=narrow, need=NEED, testable=hit >= NEED, pages=len(strata),
               informative_strata=inf)
    (out / f"gate_{reading}_{sample}.json").write_text(json.dumps(res, indent=1))
    print(res)


def gatex_run(repo, out, reading, sample):
    """Exploratory, added after the fixed gate failed: strata by page only. No observed odds."""
    headers, data = build(repo)
    strata = strata_for(data[reading], pages_of(headers, data[reading], sample), "full", "either")
    merged = {}
    for p, s in strata.items():
        e = [x for ee, _ in s.values() for x in ee]
        m = [x for _, mm in s.values() for x in mm]
        merged[p] = {0: (e, m)} if e and m else {}
    hit, fp, narrow = gate_cell(merged)
    res = dict(reading=reading, sample=sample, exploratory="strata by page only", detected=hit, false_alarms=fp,
               upper_under_1_5_without_plant=narrow, need=NEED, testable=hit >= NEED,
               exposed_lines=sum(len(e) for s in merged.values() for e, m in s.values()))
    (out / f"gatex_{reading}_{sample}.json").write_text(json.dumps(res, indent=1))
    print(res)


def counts(repo, out):
    headers, data = build(repo)
    md = ["| Reading | Sample | Pages | Full final | Short final | Middle | First | Full final in a stratum with middle lines |", "|---|---|---:|---:|---:|---:|---:|---:|"]
    for rd in READERS:
        for smp in SAMPLES:
            pages = pages_of(headers, data[rd], smp)
            rows = [r for p in pages for r in data[rd][p] if r.last]
            n = lambda t: sum(1 for r in rows if t(r))
            st = strata_for(data[rd], pages, "full", "either")
            inf = sum(len(e) for s in st.values() for e, m in s.values() if e and m)
            md.append(f"| {rd} | {smp} | {len(pages)} | {n(lambda r: r.role == 'final' and r.full)} | {n(lambda r: r.role == 'final' and not r.full)} | {n(lambda r: r.role == 'middle')} | {n(lambda r: r.role == 'first')} | {inf} |")
    (out / "counts.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def lock(out):
    lines = [f"{p}  {sha(p)}" for p in (out / "plan.md", HERE / "t747_final.py")]
    lines += [f"{p}  {sha(p)}" for p in sorted(out.glob("gate_*_*.json"))]
    (out / "gate_lock.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


def stats_row(strata):
    v = [page_value(s) for s in strata.values()]
    o, lo, hi, empty = interval(v)
    ne = sum(len(e) for s in strata.values() for e, m in s.values())
    nm = sum(len(m) for s in strata.values() for e, m in s.values())
    ae = sum(sum(e) for s in strata.values() for e, m in s.values())
    am = sum(sum(m) for s in strata.values() for e, m in s.values())
    return dict(odds=o, low=lo, high=hi, empty=empty, pages=len(v), lines_exp=ne, lines_ref=nm, hits_exp=ae, hits_ref=am,
                inform=sum(1 for s in strata.values() for e, m in s.values() if e and m))


def marked_strata(by_page, pages, marks, by_wc):
    out = {}
    for p in pages:
        s = defaultdict(lambda: ([], []))
        for r in by_page[p]:
            if r.role == "final" and r.full and r.last is not None and (r.page, r.num) in marks:
                s[r.n if by_wc else 0][0 if marks[(r.page, r.num)] else 1].append(r.outcome("either"))
        out[p] = dict(s)
    return out


def score(repo, out, reading):
    need = json.loads((out / "gate_ZL_B.json").read_text())
    if not need["testable"]:
        (out / f"score_{reading}.json").write_text(json.dumps(dict(untestable=True)))
        print("untestable at the gate: nothing computed")
        return
    check((out / "gate_lock.txt").exists(), "gate lock written before scoring")
    headers, data = build(repo)
    by_page = data[reading]
    res = {}
    for sample in SAMPLES:
        pages = pages_of(headers, by_page, sample)
        for which in ("full", "short"):
            for kind in OUTCOMES:
                res[f"{sample}|{which}|{kind}"] = stats_row(strata_for(by_page, pages, which, kind))
        shares = {}
        for g, test in (("First", lambda r: r.role == "first"), ("Middle", lambda r: r.role == "middle"),
                        ("Full final", lambda r: r.role == "final" and r.full),
                        ("Short final", lambda r: r.role == "final" and not r.full)):
            rows = [r for p in pages for r in by_page[p] if test(r) and r.last]
            shares[g] = dict(lines=len(rows), m=sum(r.outcome("m") for r in rows), one=sum(r.outcome("one") for r in rows),
                             either=sum(r.outcome("either") for r in rows))
        res[f"{sample}|shares"] = shares
    if reading == "ZL":
        _, rd = L.read(repo, Path(ARGS[4]))
        marks = {k: ln.marked > 0 for p, lines in rd["ZL"].items() for k, ln in lines.items()}
        for sample in SAMPLES:
            pages = pages_of(headers, by_page, sample)
            for tag, wc in (("wc", True), ("page", False)):
                res[f"{sample}|marked_{tag}"] = stats_row(marked_strata(by_page, pages, marks, wc))
    (out / f"score_{reading}.json").write_text(json.dumps(res, indent=1))
    print(json.dumps({k: (round(v["odds"], 3), round(v["low"], 3), round(v["high"], 3)) for k, v in res.items()
                      if k.endswith("|full|either")}))


def fmt(x, d=3):
    return "—" if x != x else f"{x:.{d}f}"


def report(out):
    s = {r: json.loads((out / f"score_{r}.json").read_text()) for r in READERS}
    gates = [json.loads(p.read_text()) for p in sorted(out.glob("gate_*_*.json"))]
    names = {"ZL": "ZL3b", "IT": "IT2a"}
    md = ["# T747: do full paragraph-final lines end like crowded lines?\n",
          "## Gate (planted odds 1.5, 20 exchanged copies; detected = interval lower end above 1)\n",
          "| Reading | Sample | Detected of 20 | Unplanted: lower end above 1 | Unplanted: upper end under 1.5 | Pages | Informative strata | Testable |",
          "|---|---|---:|---:|---:|---:|---:|---|"]
    md += [f"| {names[g['reading']]} | {g['sample']} | {g['detected']} | {g['false_alarms']} | {g['upper_under_1_5_without_plant']} | {g['pages']} | {g['informative_strata']} | {'yes' if g['testable'] else 'no'} |"
           for g in gates]
    if any(v.get("untestable") for v in s.values()):
        gx = [json.loads(p.read_text()) for p in sorted(out.glob("gatex_*_*.json"))]
        md += ["", "**Verdict: untestable. The gate for ZL B detected fewer than 16 of 20 planted copies, so no observed odds were computed.**",
               "", "## Lines available (counts, not odds; ZL and IT2a, lines with a readable last word)\n",
               (out / "counts.md").read_text() if (out / "counts.md").exists() else "",
               "", "## Exploratory gate, strata by page only (added after the fixed gate failed; same plant, 20 copies)\n",
               "| Reading | Sample | Full final lines | Detected of 20 | Unplanted: lower end above 1 | Unplanted: upper end under 1.5 | Testable |",
               "|---|---|---:|---:|---:|---:|---|"]
        md += [f"| {names[g['reading']]} | {g['sample']} | {g['exposed_lines']} | {g['detected']} | {g['false_alarms']} | {g['upper_under_1_5_without_plant']} | {'yes' if g['testable'] else 'no'} |" for g in gx]
        md += ["", "![Gate detection](t747.svg)"]
    else:
        main = s["ZL"]["B|full|either"]
        md += ["", f"**Decision (ZL, B, full final against middle, ends in m or one glyph): {decide(main['low'], main['high'])}.** "
               f"Odds {fmt(main['odds'])} [{fmt(main['low'])}, {fmt(main['high'])}].\n",
               "## Mantel-Haenszel odds, stratified by page and word count (2,000 page draws, Random(747))\n",
               "| Contrast | Outcome | Sample | Reading | Pages | Informative strata | Lines (exposed / middle) | Hits (exposed / middle) | Odds | Low | High | Empty |",
               "|---|---|---|---|---:|---:|---|---|---:|---:|---:|---:|"]
        for which, label in (("full", "Full final v middle"), ("short", "Short final v middle")):
            for kind in OUTCOMES:
                for sample in SAMPLES:
                    for r in READERS:
                        v = s[r][f"{sample}|{which}|{kind}"]
                        md.append(f"| {label} | {kind} | {sample} | {names[r]} | {v['pages']} | {v['inform']} | {v['lines_exp']} / {v['lines_ref']} | {v['hits_exp']} / {v['hits_ref']} | {fmt(v['odds'])} | {fmt(v['low'])} | {fmt(v['high'])} | {v['empty']} |")
        md += ["", "## Marked against unmarked full final lines (ZL, doubtful comma gaps via T735; ends in m or one glyph; not gated)\n",
               "| Strata | Sample | Pages | Informative strata | Lines (marked / unmarked) | Hits (marked / unmarked) | Odds | Low | High | Empty |",
               "|---|---|---:|---:|---|---|---:|---:|---:|---:|"]
        for tag, label in (("wc", "page and word count"), ("page", "page only")):
            for sample in SAMPLES:
                v = s["ZL"][f"{sample}|marked_{tag}"]
                md.append(f"| {label} | {sample} | {v['pages']} | {v['inform']} | {v['lines_exp']} / {v['lines_ref']} | {v['hits_exp']} / {v['hits_ref']} | {fmt(v['odds'])} | {fmt(v['low'])} | {fmt(v['high'])} | {v['empty']} |")
        md += ["", "## Outcome shares by group (lines with a readable last word)\n",
               "| Reading | Sample | Group | Lines | Ends in m | One glyph | Either |", "|---|---|---|---:|---:|---:|---:|"]
        for r in READERS:
            for sample in SAMPLES:
                for g, v in s[r][f"{sample}|shares"].items():
                    n = v["lines"]
                    md.append(f"| {names[r]} | {sample} | {g} | {n} | {v['m']} ({v['m'] / n:.1%}) | {v['one']} ({v['one'] / n:.1%}) | {v['either']} ({v['either'] / n:.1%}) |")
    (out / "tables.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    repo, out = Path(ARGS[1]), Path(ARGS[5])
    out.mkdir(parents=True, exist_ok=True)
    phase = ARGS[6]
    if phase == "repro":
        repro(repo, out)
    elif phase == "fixture":
        fixture()
    elif phase == "gate":
        gate_run(repo, out, ARGS[7], ARGS[8])
    elif phase == "counts":
        counts(repo, out)
    elif phase == "gatex":
        gatex_run(repo, out, ARGS[7], ARGS[8])
    elif phase == "lock":
        lock(out)
    elif phase == "score":
        score(repo, out, ARGS[7])
    else:
        report(out)
