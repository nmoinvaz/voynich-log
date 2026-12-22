"""T529: do slot-irregular hapax types split into two common words? Plan and rule: results/t529/plan.md.
Usage: t529_irregular_splits.py REPO BIBLES WORK DL OUTDIR UNUSED"""
import json, random, sys
from collections import Counter
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t504_deck_fusion as R  # noqa: E402
import t518_slot_target as T  # noqa: E402
import t463_slots as S  # noqa: E402
from t252_joins import joins  # noqa: E402

SC, U = R.SC, R.U
RES = HERE.parent / "results"
MIN_GROUP = 30
md = []


def P(s=""): md.append(s); print(s, flush=True)


def splits(w, common): return any(w[:i] in common and w[i:] in common for i in range(1, len(w)))


def measure(words):
    """Per class (R, S, U, I = S+U): hapax types and how many split. Also by length band."""
    c = Counter(words); common = {w for w, n in c.items() if n >= 5}
    rows = []
    for w, n in c.items():
        if n != 1: continue
        s = S.eva_to_slot("".join(w))
        if not s: continue
        rows.append((S.classify_word(s)[0], len(w), splits(w, common)))
    out = {"hap_all": sum(1 for n in c.values() if n == 1), "split_all": 100 * joins(words)[1]}
    for name, ks in (("R", "R"), ("S", "S"), ("U", "U"), ("I", "SU")):
        g = [r for r in rows if r[0] in ks]
        out[name] = (len(g), sum(r[2] for r in g))
    for lo, hi in ((1, 5), (6, 7), (8, 99)):
        for name, ks in (("R", "R"), ("I", "SU")):
            g = [r for r in rows if r[0] in ks and lo <= r[1] <= hi]
            out[f"{name}{lo}"] = (len(g), sum(r[2] for r in g))
    out["rows"] = rows
    return out


def share(x): return 100 * x[1] / x[0] if x[0] >= MIN_GROUP else None
def ratio(m, a="I", b="R"):
    sa, sb = share(m[a]), share(m[b])
    return sa / sb if sa is not None and sb else None
def f1(x): return "-" if x is None else f"{x:.1f}"
def f2(x): return "abstain" if x is None else f"{x:.2f}"


def perm_p(rows, nrep=2000):
    rnd = random.Random(529)
    lab = [r[0] != "R" for r in rows]; sp = [r[2] for r in rows]
    def rat(lb):
        a = [s for l, s in zip(lb, sp) if l]; b = [s for l, s in zip(lb, sp) if not l]
        return (sum(a) / len(a)) / (sum(b) / len(b))
    obs = rat(lab); hits = 0; nulls = []
    for _ in range(nrep):
        rnd.shuffle(lab); r = rat(lab); nulls.append(r); hits += r >= obs
    return obs, (hits + 1) / (nrep + 1), sorted(nulls)[nrep // 2]


def lines_words(path, n): return [w for ln in T.lines_of(path.read_text()) for w in ln][:n]


def main():
    R.setup()
    OUT = U.OUT; OUT.mkdir(parents=True, exist_ok=True)
    VOY = {L: SC.words(SC.structure(L)) for L in "AB"}
    P("# T529 results: do slot-irregular hapax types split into two common words?\n")
    P("Plan and rule: `plan.md`. Measures: `t463_slots.classify_word`, `t252_joins.joins` cut rule.\n")
    ok = True
    P("## Controls\n")
    v = {L: T.score(VOY[L]) for L in "AB"}
    c1 = all((round(v[L]["tok_R"], 1), round(v[L]["typ_R"], 1)) == w for L, w in (("A", (80.8, 50.4)), ("B", (85.0, 49.6))))
    P("1. Voynich regular tokens / types: " + ", ".join(f"{L} {v[L]['tok_R']:.1f} / {v[L]['typ_R']:.1f}" for L in "AB") + f" ({'pass' if c1 else 'FAIL'})")
    mv = {L: measure(VOY[L]) for L in "AB"}
    c2 = (round(mv["A"]["split_all"], 1), round(mv["B"]["split_all"], 1)) == (33.2, 41.2)
    P(f"2. Voynich split share of hapax types: A {mv['A']['split_all']:.1f}, B {mv['B']['split_all']:.1f} ({'pass' if c2 else 'FAIL'})")
    j526 = json.loads((RES / "t526/t526.json").read_text())["seeds"]
    c3 = True; cip = {}
    for L in "AB":
        name = f"r2_q{'050' if L == 'A' else '070'}_m025_fixed_s200_f015_{L}_seed570"
        ws = lines_words(RES / f"t526/{name}.lines.jsonl", len(VOY[L]))
        m = measure(ws); sc = T.score(ws); ref = j526[f"{L}|2|0.15|570"]
        good = abs(m["split_all"] - ref["split"]) <= .01 and abs(sc["typ_R"] - ref["typ_R"]) <= .01
        c3 &= good; cip[f"T526 {L} f.15 s570"] = (L, m)
        P(f"3{L}. T526 {L} seed 570 saved text: split {m['split_all']:.2f} (saved {ref['split']:.2f}), regular types {sc['typ_R']:.2f} (saved {ref['typ_R']:.2f}) ({'pass' if good else 'FAIL'})")
    for L in "AB":
        for seed in range(550, 555):
            cip[f"T524 {L} s{seed}"] = (L, measure(lines_words(RES / f"t524/{L}_seed{seed}.lines.jsonl", len(VOY[L]))))
    pos = {L: [ratio(m) for k, (l, m) in cip.items() if l == L] for L in "AB"}
    c4 = all(r is not None and r >= 2 for L in "AB" for r in pos[L])
    P("4. Cipher f .15 ratios (irregular / regular split share), all 12 texts >= 2: "
      + "; ".join(f"{L} " + ", ".join(f2(r) for r in pos[L]) for L in "AB") + f" ({'pass' if c4 else 'FAIL'})")
    neg = {}
    for L in "AB":
        for seed in (570, 571, 572):
            Tx = R.text(L, 2, 0, seed)[0]
            neg[f"f0 {L} s{seed}"] = (L, measure(SC.words(Tx)[:len(VOY[L])]))
    P("5. Negative control, regenerated cipher at f 0, s 2 (seeds 570 to 572): ratios "
      + "; ".join(f"{L} " + ", ".join(f2(ratio(m)) for k, (l, m) in neg.items() if l == L) for L in "AB") + " (reported, not pass/fail)\n")
    ok = c1 and c2 and c3 and c4
    (OUT / "controls.md").write_text("\n".join(md) + "\n")
    if not ok:
        P("Verdict: control-failed. Voynich not scored.")
        (OUT / "t529.md").write_text("\n".join(md) + "\n"); return

    P("## Hapax types by slot class, percent that split into two types used 5+ times\n")
    P("| Text | Section | Hapax readable R | R split % | Irregular (S+U) hapax | Irregular split % | Ratio | S split % | U split % |")
    P("|---|---|---:|---:|---:|---:|---:|---:|---:|")
    def row(name, L, m):
        P(f"| {name} | {L} | {m['R'][0]} | {f1(share(m['R']))} | {m['I'][0]} | {f1(share(m['I']))} | {f2(ratio(m))} | "
          f"{f1(share(m['S']))} ({m['S'][0]}) | {f1(share(m['U']))} ({m['U'][0]}) |")
    for L in "AB":
        row("**Voynich**", L, mv[L])
        for grp, d in (("T526 f .15, seed 570", {k: x for k, x in cip.items() if "T526" in k}), ("T524 f .15, median of 5 seeds", {k: x for k, x in cip.items() if "T524" in k}),
                       ("cipher f 0, median of 3 seeds", neg)):
            ms = [m for k, (l, m) in d.items() if l == L]
            if len(ms) == 1: row(grp, L, ms[0])
            else:
                rs = sorted(ratio(m) for m in ms); mid = rs[len(rs) // 2]
                m = next(m for m in ms if ratio(m) == mid); row(grp + " (median-ratio seed)", L, m)
    P("\nCipher ratio ranges over seeds: " + "; ".join(
        f"{g} {L} {min(rs):.2f} to {max(rs):.2f}" for L in "AB" for g, d in (("T524", cip), ("f0", neg))
        for rs in [[ratio(m) for k, (l, m) in d.items() if l == L and (g != "T524" or "T524" in k)]]))
    P("\n## Shuffle null (Voynich): labels irregular/regular permuted over hapax types, 2,000 times\n")
    P("| Section | Observed ratio | Null median | One-sided p |\n|---|---:|---:|---:|")
    pv = {}
    for L in "AB":
        o, p, med = perm_p(mv[L]["rows"]); pv[L] = (o, p, med); P(f"| {L} | {o:.2f} | {med:.2f} | {p:.4f} |")

    rA, rB = ratio(mv["A"]), ratio(mv["B"])
    if rA is None or rB is None: verdict = "abstain"
    elif rA >= 2 and rB >= 2: verdict = "favored"
    elif rA < 1.25 and rB < 1.25: verdict = "refuted"
    else: verdict = "undecided"
    P("\n## Verdict\n")
    P(f"- Voynich ratio: A {f2(rA)}, B {f2(rB)}. Cipher f .15 ratios: A {min(pos['A']):.2f} to {max(pos['A']):.2f}, B {min(pos['B']):.2f} to {max(pos['B']):.2f}.")
    P(f"- Verdict: {verdict}")
    P("\n## Exploratory (chosen after the rule was fixed; decides nothing)\n")
    P("Ratio of irregular to regular split share inside length bands (glyph count; cells under 30 hapax types abstain).\n")
    P("| Text | Section | 1-5 glyphs | 6-7 | 8+ |\n|---|---|---:|---:|---:|")
    def band(m): return " | ".join(f"{f2(ratio(m, 'I' + str(lo), 'R' + str(lo)))} ({m['I' + str(lo)][0]}/{m['R' + str(lo)][0]})" for lo in (1, 6, 8))
    for L in "AB":
        P(f"| Voynich | {L} | {band(mv[L])} |")
        for g, d in (("T524 seed 550", {k: x for k, x in cip.items() if k.startswith(f"T524 {L} s550")}), ("cipher f 0 seed 570", {k: x for k, x in neg.items() if k == f"f0 {L} s570"})):
            for k, (l, m) in d.items(): P(f"| {g} | {L} | {band(m)} |")
    P("\n(n irregular / n regular hapax types per cell in brackets.)")
    (OUT / "t529.md").write_text("\n".join(md) + "\n")
    js = dict(verdict=verdict, voynich={L: {k: v for k, v in mv[L].items() if k != "rows"} for L in "AB"}, perm=pv,
              cipher={k: {kk: vv for kk, vv in m.items() if kk != "rows"} for k, (l, m) in cip.items()},
              f0={k: {kk: vv for kk, vv in m.items() if kk != "rows"} for k, (l, m) in neg.items()})
    (OUT / "t529.json").write_text(json.dumps(js, indent=1) + "\n")


if __name__ == "__main__":
    main()
