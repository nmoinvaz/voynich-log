"""T558: does B's preferred split boundary (slot 3|5, T540) show on IT2a? Plan and rule: results/t558/plan.md.
Usage: t558_it2a_split.py REPO BIBLES WORK DL OUTDIR SLOTDL
Runs T540 main() on ZL3b (reproduction control), then T540's functions on IT2a with the T540 control code path."""
import json, random, re, sys, tempfile
from collections import Counter
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t540_split_slots as M  # noqa: E402
import nulls_hapax_confirm as N  # noqa: E402

R, T, S, X, SC, U = M.R, M.T, M.S, M.X, M.SC, M.U
DL = Path(sys.argv[4]).resolve()
IT, ZL = DL / "ivtff/IT2a-n.txt", DL / "ivtff/ZL3b-n.txt"
RES = HERE.parent / "results"
TARGET = (2, 4)  # slot 3 | slot 5, zero-based
md = []


def P(s=""): md.append(s); print(s, flush=True)


def lab(b): return M.lab(b)


def structure_from(path):
    """scorecard.structure(L) with the transcription file as a parameter."""
    rows = N.lines_from(path)
    out = {}
    for L in "AB":
        pages, last = [], None
        for lang, pg, ws, st, _ in rows:
            if lang != L: continue
            if pg != last: pages.append([]); last = pg
            if st or not pages[-1]: pages[-1].append([])
            pages[-1][-1].append([tuple(w) for w in ws])
        out[L] = pages
    return out


def voy(path):
    st = structure_from(path)
    return {L: SC.words(st[L]) for L in "AB"}


def planted_controls(VOY, a):
    """T540 controls 4 and 5, same seeds and code path."""
    ok4 = ok5 = True; rj = {}
    for L in "AB":
        rnd = random.Random(5400 + ord(L))
        rj[L] = M.random_joins(a[L], rnd)
        ranked = sorted(rj[L].items(), key=lambda kv: -len(kv[1]))
        pair, avail = ranked[M.PLANT_RANK - 1][0], ranked[M.PLANT_RANK - 1][1]
        n = min(M.PLANT_N, len(avail)); plant = rnd.sample(avail, n)
        ap = M.analyze(VOY[L] + plant)
        np_ = len(ap["spl"]); t = M.top(ap["dist"], np_, 2)
        nt = M.null_test(ap, [pair], draws=2000)
        cap = n / (n + len(a[L]["spl"])); o4 = t[0][0] == pair and t[0][1] >= .85 * cap and nt["p_t"][pair] < .01 and n >= 200
        allp = [w for ws in rj[L].values() for w in ws]
        plant2 = rnd.sample(allp, M.PLANT_N)
        an = M.analyze(VOY[L] + plant2); tn = M.top(an["dist"], len(an["spl"]), 2)
        o5 = tn[0][1] < .5
        ok4 &= o4; ok5 &= o5
        P(f"4{L}. Planted boundary {lab(pair)} ({n} of {len(avail)} available joins): top {lab(t[0][0])} share {t[0][1]:.1%} "
          f"(cap {cap:.1%}; next {lab(t[1][0])} {t[1][1]:.1%}), p {nt['p_t'][pair]:.4f} ({'pass' if o4 else 'FAIL'})")
        P(f"5{L}. Planted random joins ({M.PLANT_N}): top boundary {lab(tn[0][0])} share {tn[0][1]:.1%}, next {lab(tn[1][0])} "
          f"{tn[1][1]:.1%} ({'pass' if o5 else 'FAIL'})")
    return ok4 and ok5, rj


def score_text(VOY, a, name):
    """Boundary tables and the T558 statistic for one transcription."""
    res = {}
    for L in "AB":
        n = len(a[L]["spl"])
        tg = sorted({TARGET} | {b for b, _ in M.top(a[L]["dist"], n, 12)})
        res[L] = M.null_test(a[L], tg)
    for L in "AB":
        n = len(a[L]["spl"]); nt = res[L]
        P(f"### {name} section {L}: {n} split hapax of {a[L]['reg']} regular ({100 * n / a[L]['reg']:.1f}%)\n")
        t0, s0 = M.top(a[L]["dist"], n)[0]
        P(f"Max boundary share {s0:.1%} at {lab(t0)}; null max share median {nt['null_max_median']:.1%}, 99th pct "
          f"{nt['null_max_p99']:.1%}; p(max) {nt['p_max']:.4f}.\n")
        P("| Boundary | Splits (weighted) | Share | Null expected share | p (share >= observed) |\n|---|---:|---:|---:|---:|")
        for b, s in M.top(a[L]["dist"], n, 12):
            P(f"| {lab(b)} | {a[L]['dist'][b]:.1f} | {s:.1%} | {nt['exp'].get(b, 0):.1%} | {nt['p_t'][b]:.4f} |")
        P("")
    return res


def rule(a, res):
    n = len(a["B"]["spl"]); t0, s0 = M.top(a["B"]["dist"], n)[0]
    pm, pt = res["B"]["p_max"], res["B"]["p_t"][TARGET]
    if t0 == TARGET and pm < .01 and pt < .01: v = "replicated"
    elif t0 != TARGET or pm > .1: v = "not replicated"
    else: v = "undecided"
    return v, t0, s0, pm, pt


def run_zl():
    """T540 main() unchanged on ZL3b, then compare with the saved t540.json."""
    setup = R.setup
    def setup_then_redirect():
        setup(); U.OUT = OUT / "zl_t540"
    R.setup = setup_then_redirect
    try: M.main()
    finally: R.setup = setup
    new = json.loads((U.OUT / "t540.json").read_text()); old = json.loads((RES / "t540/t540.json").read_text())
    return new == old, new, old


def shares(VOY):
    v = {L: T.score(VOY[L]) for L in "AB"}
    return v


def agreement(a_it, a_zl, L):
    zi = {h["w"] for h in a_zl[L]["spl"]}; ii = {h["w"] for h in a_it[L]["spl"]}
    return len(ii & zi), len(ii), len(zi)


def main():
    global OUT
    OUT = Path(sys.argv[5]).resolve(); OUT.mkdir(parents=True, exist_ok=True)
    P("# T558 results: does B's preferred split boundary (3|5) show on IT2a?\n")
    P("Plan and rule: `plan.md`. Boundary `a|b` = (slot of part 1's last glyph | slot of part 2's first glyph), slots 1 to 12.\n")
    P("## Controls\n")
    ok1, new, old = run_zl()
    P(f"1. ZL3b through T540's own `main()`: `t540.json` identical to `results/t540/t540.json`: {ok1} ({'pass' if ok1 else 'FAIL'}); "
      f"T540's controls 1 to 5 are in `zl_t540/controls.md`. ZL top boundary A {max(new['dist']['A'], key=new['dist']['A'].get)} "
      f"B {max(new['dist']['B'], key=new['dist']['B'].get)}, p_max A {new['p_max']['A']:.4f} B {new['p_max']['B']:.4f}.")
    ZV, IV = voy(ZL), voy(IT)
    P("\n## Premise: slot classifier and word counts, IT2a beside ZL3b\n")
    sz, si = shares(ZV), shares(IV)
    P("| Section | Text | Tokens | Readable % | Regular tokens % | Regular types % |\n|---|---|---:|---:|---:|---:|")
    shift = False
    for L in "AB":
        for nm, s, V in (("ZL3b", sz, ZV), ("IT2a", si, IV)):
            P(f"| {L} | {nm} | {len(V[L]):,} | {s[L]['readable']:.1f} | {s[L]['tok_R']:.1f} | {s[L]['typ_R']:.1f} |")
        d = [abs(si[L][k] - sz[L][k]) for k in ("tok_R", "typ_R")]
        shift |= max(d) > 3
        P(f"| {L} | difference | | | {si[L]['tok_R'] - sz[L]['tok_R']:+.1f} | {si[L]['typ_R'] - sz[L]['typ_R']:+.1f} |")
    P(f"\nBar: each regular share within 3 points of ZL3b. Classifier shift: {shift}.\n")
    a_it = {L: M.analyze(IV[L]) for L in "AB"}; a_zl = {L: M.analyze(ZV[L]) for L in "AB"}
    mv = {L: X.measure(IV[L]) for L in "AB"}
    P("T529 numbers on IT2a (premise rows): " + "; ".join(
        f"{L}: hapax regular {mv[L]['R'][0]}, split {X.share(mv[L]['R']):.1f}%, split share of all hapax {mv[L]['split_all']:.1f}, "
        f"split hapax {len(a_it[L]['spl'])}" for L in "AB") + "\n")
    c3 = all(a_it[L]["mism"] == 0 and a_it[L]["reg"] == mv[L]["R"][0] and len(a_it[L]["spl"]) == mv[L]["R"][1] for L in "AB")
    P(f"2. IT2a slot map equals `eva_to_slot`, walk consumes every regular hapax: unmapped A {a_it['A']['mism']}, B {a_it['B']['mism']}; "
      f"split hapax here A {len(a_it['A']['spl'])}, B {len(a_it['B']['spl'])} vs T529 measure {mv['A']['R'][1]}, {mv['B']['R'][1]} "
      f"({'pass' if c3 else 'FAIL'})")
    ok45, rj = planted_controls(IV, a_it)
    P("")
    (OUT / "controls.md").write_text("\n".join(md) + "\n")
    if not (ok1 and c3 and ok45):
        P("Verdict: control-failed. IT2a not scored.")
        (OUT / "t558.md").write_text("\n".join(md) + "\n"); return

    P("## IT2a boundary distribution of regular hapax splits\n")
    res = score_text(IV, a_it, "IT2a")
    v, t0, s0, pm, pt = rule(a_it, res)
    if shift and v == "replicated": v = "undecided (classifier shift caps the verdict)"
    nz = len(a_zl["B"]["spl"]); zt0, zs0 = M.top(a_zl["B"]["dist"], nz)[0]
    P("## Verdict\n")
    P("| Measure (section B) | ZL3b (T540) | IT2a |\n|---|---:|---:|")
    P(f"| Split hapax | {nz} | {len(a_it['B']['spl'])} |")
    P(f"| Top boundary | {lab(zt0)} | {lab(t0)} |")
    P(f"| Top share | {zs0:.1%} | {s0:.1%} |")
    P(f"| Share at 3|5 | {a_zl['B']['dist'][TARGET] / nz:.1%} | {a_it['B']['dist'][TARGET] / len(a_it['B']['spl']):.1%} |")
    P(f"| p_max | {new['p_max']['B']:.4f} | {pm:.4f} |")
    P(f"| p_t (3\\|5) | {M.null_test(a_zl['B'], [TARGET])['p_t'][TARGET]:.4f} | {pt:.4f} |")
    P("")
    P(f"- Rule: replicated if 3|5 is top in IT2a B with p_max < .01 and p_t < .01; not replicated if p_max > .1 or another boundary is top.")
    P(f"- IT2a A (reported only): top {lab(M.top(a_it['A']['dist'], len(a_it['A']['spl']))[0][0])} "
      f"{M.top(a_it['A']['dist'], len(a_it['A']['spl']))[0][1]:.1%}, p_max {res['A']['p_max']:.4f}; share at 3|5 "
      f"{a_it['A']['dist'][TARGET] / len(a_it['A']['spl']):.1%}, p_t {res['A']['p_t'][TARGET]:.4f}.")
    P(f"- Verdict: **{v}**\n")

    P("## Exploratory (chosen after the rule was fixed; decides nothing)\n")
    P("### Same split hapax in both transcriptions\n")
    for L in "AB":
        both, ni, nzl = agreement(a_it, a_zl, L)
        P(f"- {L}: {both} split hapax words are split hapax in both texts (IT2a {ni}, ZL3b {nzl}).")
    P("\n### Top boundaries side by side, section B\n")
    P("| Boundary | ZL3b | IT2a |\n|---|---:|---:|")
    keys = [b for b, _ in M.top(a_zl["B"]["dist"], nz, 8)] + [b for b, _ in M.top(a_it["B"]["dist"], len(a_it["B"]["spl"]), 8)]
    for b in dict.fromkeys(keys):
        P(f"| {lab(b)} | {a_zl['B']['dist'][b] / nz:.1%} | {a_it['B']['dist'][b] / len(a_it['B']['spl']):.1%} |")
    P("\n### Random-join model on IT2a (boundary share of all regular joins of two common types that are new types)\n")
    tot = {L: sum(len(x) for x in rj[L].values()) for L in "AB"}
    P("| Boundary | A observed | A random joins | B observed | B random joins |\n|---|---:|---:|---:|---:|")
    for b in dict.fromkeys([b for L in "AB" for b, _ in M.top(a_it[L]["dist"], len(a_it[L]["spl"]), 4)] + [TARGET]):
        P(f"| {lab(b)} | " + " | ".join(f"{a_it[L]['dist'][b] / len(a_it[L]['spl']):.1%} | {len(rj[L].get(b, [])) / tot[L]:.1%}" for L in "AB") + " |")
    P("\n### ZL3b with its uncertain spaces (`,`) joined\n")
    txt = ZL.read_text(encoding="utf-8").splitlines()
    joined = Path(tempfile.gettempdir()) / "t558_ZL3b_commas_joined.txt"
    joined.write_text("\n".join(re.sub(r"^(<[^>]*>\s*)(.*)$", lambda m: m[1] + m[2].replace(",", ""), l) if re.match(r"<f\d+[rv]\d?\.\d+,", l) else l
                                for l in txt) + "\n")
    JV = voy(joined); aj = {L: M.analyze(JV[L]) for L in "AB"}
    resj = score_text(JV, aj, "ZL3b commas joined")
    vj = rule(aj, resj)
    P(f"Rule applied to this variant (exploratory): {vj[0]}; top {lab(vj[1])} {vj[2]:.1%}, p_max {vj[3]:.4f}, p_t(3|5) {vj[4]:.4f}.\n")
    (OUT / "t558.md").write_text("\n".join(md) + "\n")
    (OUT / "t558.json").write_text(json.dumps(dict(
        verdict=v, classifier_shift=shift, top_B=lab(t0), share_B=s0, p_max_B=pm, p_t_B=pt,
        n_split={L: len(a_it[L]["spl"]) for L in "AB"}, n_reg={L: a_it[L]["reg"] for L in "AB"},
        dist={L: {lab(b): w for b, w in a_it[L]["dist"].most_common()} for L in "AB"},
        p_max={L: res[L]["p_max"] for L in "AB"}), indent=1) + "\n")


if __name__ == "__main__":
    main()
