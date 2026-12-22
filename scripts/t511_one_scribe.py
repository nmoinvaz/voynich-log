"""T511: deck and fusion fitted on Currier A, applied to B with only q refitted. Plan: results/t511/plan.md.
Usage: t511_one_scribe.py REPO BIBLES WORK DL OUTDIR"""
import json, multiprocessing, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gates  # noqa: E402
import t504_deck_fusion as R  # noqa: E402

F, U, N, T448, SC = R.F, R.U, R.N, R.T448, R.SC
FIT_SEED, SEEDS, Q_A = 489, range(490, 495), .5
S_GRID, FS = R.S_GRID, F.FS
QS = [round(.5 + .05 * i, 2) for i in range(11)]
KEYS = ("edge", "single", "h2c", "h2g", "reset", "split", "cover", "cv", "near")


def text(L, q, s, f, seed):
    F.Q[L] = q; return R.text(L, s, f, seed)[0]


def name(q, s, f): return f"r2_q{round(q * 100):03d}_m025_fixed_s{round(s * 1000):04d}_f{round(f * 100):03d}"


def gate(job): return job, N.gate(text(*job))
def score(job): return job, R.measure(text(*job))


def control(job):
    L, q, s, f, seed = job; F.Q[L] = q; return job, R.recovery(L, s, f, seed)


def gate_measures(lines):
    ch = N.chars(lines)
    return {"tokens": sum(map(len, lines)), "edge": gates.edge_excess(lines), "single": gates.singleton_share(lines),
            "h1c": gates.h1(ch), "h1g": gates.h1(lines), "h2c": gates.h2(ch), "h2g": gates.h2(lines)}


def main():
    R.setup()
    OUT = U.OUT; RES = OUT.parent
    pool = multiprocessing.get_context("fork").Pool(2)
    say = lambda *a: print(*a, flush=True)

    # control 1
    md = ["## T511 controls", "", "Plaintext: Latin Bible, the first 56,000 letters of `vx.bible` (the first 60,000 words, Genesis on).",
          "", "### 1. Saved texts reproduced", "", "| Saved text | Byte-identical |", "|---|---|"]
    ok = True
    for L, q, s, f, task, seed in (("A", .5, .625, .12, "t504", 470), ("B", .7, .625, .12, "t504", 470), ("B", .7, 2, .06, "t509", 480)):
        stem = name(q, s, f) if task == "t504" else "r2_q070_m025_fixed_s200_f006"  # T509 writes s times 100
        path = f"{task}/{stem}_{L}_seed{seed}.lines.jsonl"
        same = F.dump(text(L, q, s, f, seed)) == (RES / path).read_text(); ok &= same
        md.append(f"| {path} | {same} |")
    say("\n".join(md))
    if not ok: (OUT / "controls.md").write_text("\n".join(md) + "\n"); sys.exit("control-failed: saved texts not reproduced")

    # fit on A alone
    VG = {L: N.gate(U.V[L]) for L in "AB"}
    loss = lambda r, t: abs(r["single"] - t["single"]) / t["single"] / .10 + max(abs(r["h2c"] - t["h2c"]), abs(r["h2g"] - t["h2g"])) / .15
    A = {(j[2], j[3]): r for j, r in pool.map(gate, [("A", Q_A, s, f, FIT_SEED) for s in S_GRID for f in FS], 1)}
    ranked = sorted(A, key=lambda d: (loss(A[d], VG["A"]), d))
    skipped = []
    for s, f in ranked:
        read_a = control(("A", Q_A, s, f, FIT_SEED))[1]
        if read_a >= .99: break
        skipped.append((s, f, read_a))
    else: sys.exit("control-failed: no A setting is readable")
    say("A fit", s, f, read_a, "skipped", skipped)

    # fit q on B's edge excess alone
    B = {j[1]: r for j, r in pool.map(gate, [("B", q, s, f, FIT_SEED) for q in QS], 1)}
    q_b = min(QS, key=lambda q: (abs(B[q]["edge"] - VG["B"]["edge"]), q))
    Q = {"A": Q_A, "B": q_b}
    say("B q", q_b)

    # verdict texts, then control 2
    for L in "AB":
        for i in SEEDS:
            T = text(L, Q[L], s, f, i); stem = f"{name(Q[L], s, f)}_{L}_seed{i}"
            (OUT / f"{stem}.lines.jsonl").write_text(F.dump(T))
            (OUT / f"{stem}.layout.json").write_text(json.dumps([[[len(ln) for ln in p] for p in pg] for pg in T], separators=(",", ":")) + "\n")
    jobs = [(L, Q[L], s, f, i) for L in "AB" for i in SEEDS]
    ctl = {(j[0], j[4]): v for j, v in pool.map(control, jobs, 1)}
    passed = all(v >= .99 for v in ctl.values())
    md += ["", f"### 2. Plaintext letters recovered, every verdict seed (bar 99%), s {s}, f {f}, q A {Q_A}, q B {q_b}", "",
           "| Layout | Seed | Recovered |", "|---|---:|---:|"] + [f"| {L} | {i} | {v:.2%} |" for (L, i), v in ctl.items()]
    md += ["", f"Controls pass: {passed}"]
    (OUT / "controls.md").write_text("\n".join(md) + "\n"); say("\n".join(md))
    fit = {"s": s, "f": f, "q": Q, "cards": R.D.deck("fixed", s), "read_A_fit_seed": read_a,
           "skipped": skipped, "A_grid": {f"{a}|{b}": {**r, "loss": loss(r, VG["A"])} for (a, b), r in A.items()},
           "B_q": {f"{q:.2f}": r for q, r in B.items()}}
    control_json = {f"{L}|{i}": v for (L, i), v in ctl.items()}
    if not passed:
        (OUT / "t511.json").write_text(json.dumps({"fit": fit, "control": control_json, "verdict": "control-failed"}, indent=1) + "\n")
        sys.exit("control-failed: verdict seeds not scored")

    M = {(j[0], j[4]): r for j, r in pool.map(score, jobs, 1)}
    G = {(L, i): gate_measures(N.flat(text(L, Q[L], s, f, i))) for L in "AB" for i in SEEDS}
    V = {L: R.measure(U.V[L]) for L in "AB"}; VX = {L: gate_measures(N.flat(U.V[L])) for L in "AB"}
    misses = {k: T448.misses(r["t448"], V[k[0]]["t448"]) for k, r in M.items()}
    MED = {L: {**{k: statistics.median(M[L, i][k] for i in SEEDS) for k in KEYS}, "tokens": M[L, SEEDS[0]]["tokens"],
               "misses": statistics.median(len(misses[L, i]) for i in SEEDS)} for L in "AB"}
    rel = lambda L, k: abs(MED[L][k] - V[L][k]) / V[L][k]
    h2ok = lambda L: all(abs(MED[L][k] - V[L][k]) <= .15 for k in ("h2c", "h2g"))
    checks = {L: {"singletons within 10%": rel(L, "single") <= .10, "split share within 25%": rel(L, "split") <= .25,
                  "h2 in band": h2ok(L), "T448 misses at most 4": MED[L]["misses"] <= 4} for L in "AB"}
    refuted = MED["B"]["misses"] >= 7 or MED["B"]["single"] < .55
    verdict = "favored" if all(checks["B"].values()) else "refuted" if refuted else "undecided"

    def row(r, miss):
        return (f"{r['tokens']:,} | {r['edge']:+.3f} | {r['single']:.1%} | {r['split']:.1%} | {r['cover']:.1%} | "
                f"{r['h2c']:.3f} / {r['h2g']:.3f} | {r['reset']:.2f} | {r['cv']:.3f} | {r['near']:+.1%} | {miss}")

    head = "Tokens | Edge MI excess | Singletons | Split share | 5+ | h2 chars / glyphs | Line reset | Length CV | Near-repeat | T448 missed |"
    md = ["## T511: one cipher scribe, fitted on A, applied to B", "",
          "Plaintext: Latin Bible, the first 56,000 letters of `vx.bible` (the first 60,000 words, Genesis on). "
          "r2, m .25, fixed card order. 5+ = share of tokens in types used five or more times.", "",
          "### Fit", "", f"- A, seed {FIT_SEED}: s {s}, f {f} (cards {' '.join(map(str, R.D.deck('fixed', s).values()))}); "
          f"reader {read_a:.2%}; skipped as unreadable: {len(skipped)}", f"- B, seed {FIT_SEED}: q {q_b:.2f} on edge MI excess alone", "",
          "Ten best A settings by the loss:", "", "| s | f | Loss | Singletons | h2 chars / glyphs |", "|---:|---:|---:|---:|---:|",
          f"| Voynich A | | | {VG['A']['single']:.1%} | {VG['A']['h2c']:.3f} / {VG['A']['h2g']:.3f} |"]
    md += [f"| {a} | {b} | {loss(A[a, b], VG['A']):.2f} | {A[a, b]['single']:.1%} | {A[a, b]['h2c']:.3f} / {A[a, b]['h2g']:.3f} |" for a, b in ranked[:10]]
    md += ["", "| q | B edge MI excess |", "|---:|---:|", f"| Voynich B | {VG['B']['edge']:+.3f} |"]
    md += [f"| {q:.2f} | {B[q]['edge']:+.3f} |" for q in QS]
    for L in "AB":
        md += ["", f"### Layout {L}, q {Q[L]:.2f}", "", "| Text | " + head, "|---" + "|---:" * 10 + "|", f"| Voynich {L} | {row(V[L], '-')} |"]
        md += [f"| Seed {i} | {row(M[L, i], len(misses[L, i]))} |" for i in SEEDS]
        md += [f"| Median | {row(MED[L], MED[L]['misses'])} |"]
        md += ["", "`gates.py`:", "", "| Text | Edge MI excess | Singletons | H1 chars / glyphs | h2 chars / glyphs |", "|---" + "|---:" * 4 + "|"]
        grow = lambda r: f"{r['edge']:+.3f} | {r['single']:.1%} | {r['h1c']:.3f} / {r['h1g']:.3f} | {r['h2c']:.3f} / {r['h2g']:.3f}"
        md += [f"| Voynich {L} | {grow(VX[L])} |"] + [f"| Seed {i} | {grow(G[L, i])} |" for i in SEEDS]
        md += [f"| Median | {grow({k: statistics.median(G[L, i][k] for i in SEEDS) for k in VX[L]})} |"]
    md += ["", "### T448 traits, median of five seeds", "",
           "| Trait | Voynich A | Cipher A | Seeds A | Voynich B | Cipher B | Seeds B |", "|---|" + "---:|" * 6]
    for k in T448.KEYS:
        cells = []
        for L in "AB":
            xs = [M[L, i]["t448"][k] for i in SEEDS]
            m = tuple(statistics.median(x[n] for x in xs) for n in (0, 1)) if k == "drift" else statistics.median(xs)
            cells += [T448.fmt(k, V[L]["t448"][k]), T448.fmt(k, m), f"{sum(SC.match(k, x, V[L]['t448'][k]) for x in xs)}/5"]
        md.append(f"| {SC.LABEL[k]} | " + " | ".join(cells) + " |")
    md += ["", "Traits missed:", ""] + [f"- {L} seed {i}: {', '.join(misses[L, i]) or 'none'}" for L in "AB" for i in SEEDS]
    md += ["", "## Verdict", ""] + [f"- {L}{' (decides nothing)' if L == 'A' else ''}: " +
                                     "; ".join(f"{k}: {'yes' if v else 'no'}" for k, v in checks[L].items()) for L in "AB"]
    gates_ok = {L: N.passes(MED[L], V[L]) for L in "AB"}
    md += [f"- gates on the medians (edge and singletons within 25%), {L}: " + "; ".join(f"{k}: {'yes' if v else 'no'}" for k, v in gates_ok[L].items()) for L in "AB"]
    md += [f"- B median misses {MED['B']['misses']} (refuted at 7), singletons {MED['B']['single']:.1%} (refuted under 55%)",
           f"- lowest recovery over the ten verdict texts: {min(ctl.values()):.2%}", f"- Verdict: {verdict}"]
    (OUT / "t511.md").write_text("\n".join(md) + "\n"); say("\n".join(md))
    drop = lambda r: {k: v for k, v in r.items() if k != "t448"}
    json.dump({"fit": fit, "control": control_json, "voynich": {L: drop(V[L]) for L in "AB"}, "voynich_gates": VX, "median": MED,
               "seeds": {f"{L}|{i}": {**drop(r), "misses": misses[L, i]} for (L, i), r in M.items()},
               "gates": {f"{L}|{i}": r for (L, i), r in G.items()}, "checks": checks, "gates_ok": gates_ok, "verdict": verdict},
              open(OUT / "t511.json", "w"), indent=1)


if __name__ == "__main__":
    main()
