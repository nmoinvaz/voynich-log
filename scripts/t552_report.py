"""T552 report from the caches written by t552_quire_jackknife.py. Rule: results/t552/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t552_report.py REPO BIBLES WORK DL OUT"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import scorecard as SC  # noqa: E402
import t448_abbreviated_latin as T4  # noqa: E402
import t552_quire_jackknife as J  # noqa: E402

J.setup(sys.argv); OUT = Path(sys.argv[5]); RES = OUT.parent
KEYS, EXTRA = J.KEYS, J.EXTRA
ALL = KEYS + EXTRA
LAB = {**SC.LABEL, **T4.SC.LABEL, "single": "Singleton share", "h2c": "h2 (characters)", "h2g": "h2 (glyphs)",
       "edge_bits": "Edge MI excess (bits)", "split": "Split share"}
md = []


def ld(name):
    p = OUT / "cache" / f"{name}.json"; return json.load(open(p)) if p.exists() else None


def fmt(k, v):
    if k == "drift": return f"{v[0]:+.3f}"
    if k in ("types",): return f"{v:,.0f}"
    if k in ("near", "single", "split", "oneedit"): return f"{v:+.1%}" if k == "near" else f"{v:.1%}"
    return f"{v:+.3f}" if k in ("edge", "wordmi", "halves", "edge_bits", "MF", "CV", "Rlast") else f"{v:.3f}"


def f1(k, x): return fmt(k, (x, 0) if k == "drift" else x)


def assemble(kind, L, half=0):
    pre = f"{kind}_{L}_{half}_"
    full = ld(pre + "None"); loo = {}
    for q in sorted(set(J.V[L][2])):
        m = ld(pre + q)
        if m is None: return None
        loo[q] = m
    return full, loo, J.intervals(full, loo)


def inside(ci, k, x): return ci[k]["lo"] <= x <= ci[k]["hi"]


def med(xs): return statistics.median(xs)


def median_text(ms):
    r = {k: med([m[k] for m in ms]) for k in ALL if k != "drift"}
    r["drift"] = (med([m["drift"][0] for m in ms]), med([m["drift"][1] for m in ms])); return r


def val(m, k): return J.val(m, k)


VO = {L: assemble("v", L) for L in "AB"}
md += ["## T552: trait bands from the manuscript's own quire-to-quire spread", "",
       "Rule, fixed in `plan.md` before scoring. Interval: full value +/- t(.975, n-1) x jackknife SE over the section's quires "
       "(A: 11 quires, t 2.228; B: 9 quires, t 2.306).", ""]
ctl_ok = True

# control 0: reproduction
md += ["### Control 0: the jackknife and the loaders reproduce stored values", ""]
s535 = json.load(open(RES / "t535/t535.json"))
c0 = True
for L in "AB":
    full = VO[L][0]; st = s535["voynich"][L]; bad = [k for k in KEYS if (full[k] != st["t448"][k] if k != "drift" else
                                                                         abs(full[k][0] - st["t448"][k][0]) > 1e-9)]
    bad = [k for k in KEYS if (abs(full[k] - st["t448"][k]) > 1e-9 if k != "drift" else abs(full[k][0] - st["t448"][k][0]) > 1e-9)]
    g = st["gates"]; badg = [k for k, kk in (("single", "single"), ("h2c", "h2c"), ("h2g", "h2g")) if abs(full[k] - g[kk]) > 1e-9]
    if abs(full["split"] - st["split"]) > 1e-9: badg.append("split")
    c0 &= not bad and not badg
    md.append(f"- Voynich {L}, nothing deleted vs T535's stored Voynich values: 12 traits differing {bad or 'none'}; "
              f"h2, singletons, split differing {badg or 'none'}")
STORE = {"T533": ("t533", lambda d, L, s: d["verdict_runs"][f"{L}|0.4|{s}"]), "T535": ("t535", lambda d, L, s: d["runs"][f"full|{L}|{s}"]),
         "T539": ("t539", lambda d, L, s: d["runs"][f"{L}|{s}"]),
         "T543 Italian": ("t543", lambda d, L, s: d["runs"][f"italian|{L}|{s}"]), "T543 Pliny": ("t543", lambda d, L, s: d["runs"][f"pliny20|{L}|{s}"]),
         "T544": ("t544", lambda d, L, s: d["runs"][f"verdict|{L}|0.85|0.1|{s}"]),
         "T546 half": ("t546", lambda d, L, s: d["runs"][f"verdict|half|{L}|0.95|0.1|{s}"]),
         "T546 cell": ("t546", lambda d, L, s: d["runs"][f"verdict|cell|{L}|0.85|0.3|{s}"])}
MODELS = J.models(); M = {}; scored = {}
for nm, d in MODELS.items():
    js = json.load(open(RES / STORE[nm][0] / f"{STORE[nm][0]}.json")); ok = True; n = 0; worst = 0.0
    for L in "AB":
        ms = []
        for s, _ in d[L]:
            m = ld(f"model_{nm.replace(' ', '_')}_{L}_{s}")
            if m is None: ok = False; continue
            ms.append(m); st = STORE[nm][1](js, L, s)["t448"]; n += 1
            for k in KEYS:
                a, b = (m[k][0], st[k][0]) if k == "drift" else (m[k], st[k]); worst = max(worst, abs(a - b))
        M[(nm, L)] = ms
    scored[nm] = ok and worst <= 1e-9
    md.append(f"- {nm}: {n} texts re-measured against the stored t448 values, largest difference {worst:.1e}: "
              f"{'reproduced' if scored[nm] else 'NOT reproduced, not scored'}")
c0 &= all(scored.values()); ctl_ok &= c0
md += ["", f"Control 0: {'pass' if c0 else 'FAIL'}", ""]

# control 1: seed noise
md += ["### Control 1 (descriptive): seed noise against the jackknife SE", "",
       "| Section | Trait | Jackknife SE | Sd over 5 other seeds | Flag |", "|---|---|---:|---:|---|"]
for L in "AB":
    sd = [ld(f"seed_{L}_{s}") for s in (1, 2, 3, 4, 5)]
    for k in KEYS:
        xs = [val(m, k) for m in sd if m]
        if len(xs) < 2: continue
        sdv = statistics.stdev(xs + [val(VO[L][0], k)]) if False else statistics.stdev(xs); se = VO[L][2][k]["se"]
        if sdv > 0: md.append(f"| {L} | {LAB[k]} | {se:.4g} | {sdv:.4g} | {'seed noise exceeds SE' if sdv > se else ''} |")
md.append("")

# control 2 and 3: Latin halves
md += ["### Control 2: two halves of the Latin Bible (`vx.bible`, the first 60,000 words; half 0 = words 0-29,999, half 1 = 30,000-59,999)", ""]
LA = {(h, L): assemble("l", L, h) for h in (0, 1) for L in "AB"}
c2 = True; c3 = True
for L in "AB":
    full0, _, ci0 = LA[(0, L)]; full1, _, ci1 = LA[(1, L)]
    md += [f"**Layout {L}** ({ld(f'l_{L}_0_None') and len(J.latin_text(0, L)[0])} pages; pseudo-quire of a page = the Voynich quire at that position)", "",
           "| Trait | Half 0 | Interval from half 0 | Half 1 | Half 1 inside | Half 0 inside half 1's interval |", "|---|---:|---|---:|---|---|"]
    n1 = n2 = 0
    for k in KEYS:
        a, b = ci0[k], ci1[k]; i1 = inside(ci0, k, val(full1, k)); i2 = inside(ci1, k, val(full0, k)); n1 += i1; n2 += i2
        md.append(f"| {LAB[k]} | {f1(k, a['full'])} | {f1(k, a['lo'])} to {f1(k, a['hi'])} | {f1(k, val(full1, k))} | {'yes' if i1 else 'NO'} | {'yes' if i2 else 'NO'} |")
    c2 &= n1 >= 11
    d = 2 * (1 + val(full1, "near")) - 1; din = inside(ci0, "near", d); c3 &= not din
    v = VO[L][2]["near"]; vd = 2 * (1 + v["full"]) - 1
    md += ["", f"Agree (half 1 in half 0's interval): {n1} of 12 (pass needs 11); reverse direction {n2} of 12.",
           f"Doubled near-repeat rate, Latin half 1: {val(full1, 'near'):+.1%} -> {d:+.1%}; half 0's interval {ci0['near']['lo']:+.1%} to {ci0['near']['hi']:+.1%}: "
           f"{'INSIDE (fail)' if din else 'outside (pass)'}. The Voynich {L} near-repeat {v['full']:+.1%} doubled is {vd:+.1%}; its interval {v['lo']:+.1%} to {v['hi']:+.1%}: "
           f"{'inside' if v['lo'] <= vd <= v['hi'] else 'outside'}.", ""]
ctl_ok &= c2 and c3
md += [f"Control 2: {'pass' if c2 else 'FAIL'}. Control 3: {'pass' if c3 else 'FAIL'}.", ""]

# control 4: discrimination
md += ["### Control 4 (descriptive): plain Latin half 0 against the Voynich's intervals and the old bands", "",
       "| Section | Misses, old 25% bands | Misses, new intervals | Traits missed by the interval |", "|---|---:|---:|---|"]
for L in "AB":
    f0 = LA[(0, L)][0]; ci = VO[L][2]; old = T4.misses(f0, VO[L][0]); new = [k for k in KEYS if not inside(ci, k, val(f0, k))]
    md.append(f"| {L} | {len(old)} | {len(new)} | {', '.join(new)} |")
md += ["", f"Controls pass: {ctl_ok}", ""]

# Voynich intervals
for L in "AB":
    full, loo, ci = VO[L]
    md += [f"### Voynich {L}: quire jackknife ({len(loo)} quires)", "",
           "| Trait | Value | SE | 95% interval | Old 25% band | Leave-one-out range |", "|---|---:|---:|---|---|---|"]
    for k in ALL:
        c = ci[k]; ob = ""
        if k in KEYS and k != "drift":
            h = max(.25 * abs(c["full"]), SC.FLOOR[k]); ob = f"{f1(k, c['full'] - h)} to {f1(k, c['full'] + h)}"
        if k == "drift": ob = "rho >= .1, p < .01"
        md.append(f"| {LAB[k]} | {f1(k, c['full'])} | {c['se']:.4g} | {f1(k, c['lo'])} to {f1(k, c['hi'])} | {ob} | {f1(k, c['loo_min'])} to {f1(k, c['loo_max'])} |")
    md.append("")
wq = lambda L: {q: sum(len(p) for p, qq in zip(SC.page_words(J.V[L][0]), J.V[L][2]) if qq == q) for q in sorted(set(J.V[L][2]))}
md += ["Words per quire: " + "; ".join(f"{L}: " + ", ".join(f"{q} {n:,}" for q, n in wq(L).items()) for L in "AB"), ""]

res = {"controls_pass": ctl_ok, "voynich": {L: VO[L][2] for L in "AB"}}
if not ctl_ok:
    md += ["## Control failure: what it shows (exploratory, decides nothing)", "",
           "Spread of the same trait, jackknife SE of the Voynich over the SE of plain Latin halves laid in the same layout "
           "(mean of the two halves). Above 1: the Voynich's quires vary more than Latin's pseudo-quires.", "",
           "| Trait | SE ratio A | SE ratio B | Latin half 1 minus half 0, in half-0 SEs, A | B |", "|---|---:|---:|---:|---:|"]
    for k in KEYS:
        row = []; zs = []
        for L in "AB":
            sl = (LA[(0, L)][2][k]["se"] + LA[(1, L)][2][k]["se"]) / 2
            row.append(f"{VO[L][2][k]['se'] / sl:.2f}" if sl else "-")
            z = (val(LA[(1, L)][0], k) - val(LA[(0, L)][0], k)) / LA[(0, L)][2][k]["se"] if LA[(0, L)][2][k]["se"] else float("nan"); zs.append(f"{z:+.1f}")
        md.append(f"| {LAB[k]} | {row[0]} | {row[1]} | {zs[0]} | {zs[1]} |")
    md += ["", "## Models under the old 25% bands only (reproduced values; no interval scoring)", "",
           "| Model | Sect | Seeds | Misses of the median text | Median of per-seed misses | Traits missed by the median text |", "|---|---|---:|---:|---:|---|"]
    res["old_bands"] = {}
    for nm in MODELS:
        if not scored[nm]: continue
        for L in "AB":
            ms = M[(nm, L)]; mt = median_text(ms); old = T4.misses(mt, VO[L][0]); po = [len(T4.misses(m, VO[L][0])) for m in ms]
            md.append(f"| {nm} | {L} | {len(ms)} | {len(old)} | {med(po):g} | {', '.join(old) or '-'} |")
            res["old_bands"][f"{nm}|{L}"] = {"median_text": old, "per_seed": po}
    md += ["", "Verdict: **control-failed**. Models are not scored against the intervals.", ""]
    res["verdict"] = "control-failed"
else:
    md += ["## Models against the intervals", "",
           "Old = `T4.misses` on the median text (drift: old rule). New = median value outside the jackknife interval. "
           "Per-seed = median over seeds of the per-seed miss count.", "",
           "| Model | Sect | Seeds | Old (median) | New (median) | Old per-seed | New per-seed | Old miss, new inside | New miss, old inside |",
           "|---|---|---:|---:|---:|---:|---:|---|---|"]
    res["models"] = {}
    for nm in MODELS:
        if not scored[nm]: md.append(f"| {nm} | - | - | not scored | | | | | |"); continue
        for L in "AB":
            ms = M[(nm, L)]; mt = median_text(ms); ci = VO[L][2]; tv = VO[L][0]
            old = T4.misses(mt, tv); new = [k for k in KEYS if not inside(ci, k, val(mt, k))]
            po = [len(T4.misses(m, tv)) for m in ms]; pn = [sum(not inside(ci, k, val(m, k)) for k in KEYS) for m in ms]
            fl = [k for k in old if k not in new]; fl2 = [k for k in new if k not in old]
            md.append(f"| {nm} | {L} | {len(ms)} | {len(old)} | {len(new)} | {med(po):g} | {med(pn):g} | {', '.join(fl) or '-'} | {', '.join(fl2) or '-'} |")
            res["models"][f"{nm}|{L}"] = {"old": old, "new": new, "per_seed_old": po, "per_seed_new": pn}
    md.append("")
    for nm in MODELS:
        if not scored[nm]: continue
        for L in "AB":
            ms = M[(nm, L)]; mt = median_text(ms); ci = VO[L][2]
            md += [f"#### {nm}, section {L}: median of {len(ms)} seed(s)", "", "| Trait | Voynich | Interval | Model median | Old band | New interval |", "|---|---:|---|---:|---|---|"]
            for k in ALL:
                x = val(mt, k); c = ci[k]
                o = ("ok" if SC.match(k, mt[k], VO[L][0][k]) else "miss") if k in KEYS else "-"
                md.append(f"| {LAB[k]} | {f1(k, c['full'])} | {f1(k, c['lo'])} to {f1(k, c['hi'])} | {f1(k, x)} | {o} | {'in' if inside(ci, k, x) else 'out'} |")
            md.append("")
    # verdict
    t5 = {L: median_text(M[("T535", L)]) for L in "AB"}
    cells = {"near, A": inside(VO["A"][2], "near", val(t5["A"], "near")), "types, B": inside(VO["B"][2], "types", val(t5["B"], "types")),
             "h2, B": inside(VO["B"][2], "h2c", t5["B"]["h2c"]) or inside(VO["B"][2], "h2g", t5["B"]["h2g"])}
    all_out = not any(cells.values()); fav = cells["near, A"] and (cells["types, B"] or cells["h2, B"])
    verdict = "favored" if fav else "refuted" if all_out else "undecided"
    md += ["## Verdict", "", "T535 gap cells (median of seeds 610-614 against the Voynich interval):", "",
           "| Cell | T535 median | Interval | Inside |", "|---|---:|---|---|"]
    for name, L, ks in (("near, A", "A", ["near"]), ("types, B", "B", ["types"]), ("h2, B", "B", ["h2c", "h2g"])):
        for k in ks:
            c = VO[L][2][k]; md.append(f"| {name}: {LAB[k]} | {f1(k, val(t5[L], k))} | {f1(k, c['lo'])} to {f1(k, c['hi'])} | {'yes' if inside(VO[L][2], k, val(t5[L], k)) else 'no'} |")
    md += ["", f"Verdict: **{verdict}** (favored: A near-repeat inside and one more gap cell inside; refuted: all three outside).", ""]
    res["verdict"] = verdict; res["cells"] = cells
(OUT / "t552.md").write_text("\n".join(md) + "\n"); (OUT / "t552.json").write_text(json.dumps(res, indent=1, default=list) + "\n")
print("\n".join(md))
