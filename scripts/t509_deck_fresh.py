"""T509: T497's B setting on fresh seeds with T504's reader. Plan: results/t509/plan.md.
Usage: t509_deck_fresh.py REPO BIBLES WORK DL OUTDIR"""
import json, multiprocessing, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gates  # noqa: E402
import t504_deck_fusion as R  # noqa: E402

F, U, N, T448, SC = R.F, R.U, R.N, R.T448, R.SC
S, FRAC, SEEDS = 2, .06, range(480, 485)
NAME = "r2_q070_m025_fixed_s200_f006_B"


def control(seed): return seed, R.recovery("B", S, FRAC, seed)


def gate_measures(lines):
    ch = N.chars(lines)
    return {"tokens": sum(map(len, lines)), "edge": gates.edge_excess(lines), "single": gates.singleton_share(lines),
            "h1c": gates.h1(ch), "h1g": gates.h1(lines), "h2c": gates.h2(ch), "h2g": gates.h2(lines)}


def score(seed):
    T = R.text("B", S, FRAC, seed)[0]; return seed, (R.measure(T), gate_measures(N.flat(T)))


if __name__ == "__main__":
    R.setup()
    OUT = U.OUT; RES = OUT.parent
    pool = multiprocessing.get_context("fork").Pool(2)

    md = ["## T509 controls", "", "Plaintext: Latin Bible, the first 56,000 letters of `vx.bible` (Genesis on).", "",
          "### 1. T497's B f = .06 texts reproduced", ""]
    same = sum(F.dump(R.text("B", S, FRAC, i)[0]) == (RES / f"t497/{NAME}_seed{i}.lines.jsonl").read_text() for i in range(1, 6))
    md.append(f"Seeds 1 to 5 byte-identical: {same}/5")
    print("\n".join(md), flush=True)

    for seed in SEEDS:
        T = R.text("B", S, FRAC, seed)[0]
        (OUT / f"{NAME}_seed{seed}.lines.jsonl").write_text(F.dump(T))
        layout = [[[len(ln) for ln in para] for para in page] for page in T]
        (OUT / f"{NAME}_seed{seed}.layout.json").write_text(json.dumps(layout, separators=(",", ":")) + "\n")

    ctl = dict(pool.map(control, SEEDS, 1))
    ok = same == 5 and all(v >= .99 for v in ctl.values())
    md += ["", "### 2. Plaintext letters recovered, every seed (bar 99%)", "", "| Seed | Recovered |", "|---:|---:|"]
    md += [f"| {s} | {v:.2%} |" for s, v in ctl.items()]
    md += ["", f"Controls pass: {ok}"]
    (OUT / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(md), flush=True)
    if not ok:
        (OUT / "t509.json").write_text(json.dumps({"control": ctl, "reproduced": same, "verdict": "control-failed"}, indent=1) + "\n")
        sys.exit("control-failed: nothing scored against the Voynich")

    scored = dict(pool.map(score, SEEDS, 1))
    M = {s: r for s, (r, _) in scored.items()}; G = {s: g for s, (_, g) in scored.items()}
    V = R.measure(U.V["B"]); VG = gate_measures(N.flat(U.V["B"]))
    misses = {s: T448.misses(r["t448"], V["t448"]) for s, r in M.items()}
    med = lambda rows, k: statistics.median(r[k] for r in rows.values())
    KEYS = ("edge", "single", "h2c", "h2g", "reset", "split", "cover", "cv", "near")
    MED = {**{k: med(M, k) for k in KEYS}, "misses": statistics.median(map(len, misses.values()))}
    rel = lambda k: abs(MED[k] - V[k]) / V[k]
    checks = {"singletons within 10%": rel("single") <= .10, "split share within 25%": rel("split") <= .25,
              "T448 misses at most 4": MED["misses"] <= 4}
    verdict = "favored" if all(checks.values()) else "refuted" if MED["split"] < .5 * V["split"] else "undecided"

    def row(r, miss):
        return (f"{r['tokens']:,} | {r['edge']:+.3f} | {r['single']:.1%} | {r['split']:.1%} | {r['cover']:.1%} | "
                f"{r['h2c']:.3f} / {r['h2g']:.3f} | {r['reset']:.2f} | {r['cv']:.3f} | {r['near']:+.1%} | {miss}")

    md = ["## T509: T497's B setting on fresh seeds with T504's reader", "",
          "Plaintext: Latin Bible, the first 56,000 letters of `vx.bible` (the first 60,000 words, Genesis on). "
          "r2, q .70, m .25, fixed card order, s 2, f .06. 5+ = share of tokens in types used five or more times.", "",
          "### Measures", "",
          "| Text | Tokens | Edge MI excess | Singletons | Split share | 5+ | h2 chars / glyphs | Line reset | Length CV | Near-repeat | T448 missed |",
          "|---" + "|---:" * 10 + "|", f"| Voynich B | {row(V, '-')} |"]
    md += [f"| Seed {s} | {row(r, len(misses[s]))} |" for s, r in M.items()]
    md += [f"| Median | {row({**MED, 'tokens': M[SEEDS[0]]['tokens']}, MED['misses'])} |"]
    md += ["", "### gates.py", "", "| Text | Tokens | Edge MI excess | Singletons | H1 chars / glyphs | h2 chars / glyphs |", "|---" + "|---:" * 5 + "|"]
    grow = lambda r: f"{r['tokens']:,} | {r['edge']:+.3f} | {r['single']:.1%} | {r['h1c']:.3f} / {r['h1g']:.3f} | {r['h2c']:.3f} / {r['h2g']:.3f}"
    GMED = {k: med(G, k) for k in VG}; GMED["tokens"] = int(GMED["tokens"])
    md += [f"| Voynich B | {grow(VG)} |"] + [f"| Seed {s} | {grow(r)} |" for s, r in G.items()] + [f"| Median | {grow(GMED)} |"]
    md += ["", "### T448 traits", "", "| Trait | Voynich B | Cipher, median | Seeds matching |", "|---|---:|---:|---:|"]
    for k in T448.KEYS:
        xs = [r["t448"][k] for r in M.values()]
        m = tuple(statistics.median(x[n] for x in xs) for n in (0, 1)) if k == "drift" else statistics.median(xs)
        md.append(f"| {SC.LABEL[k]} | {T448.fmt(k, V['t448'][k])} | {T448.fmt(k, m)} | {sum(SC.match(k, x, V['t448'][k]) for x in xs)}/5 |")
    md += ["", "Traits missed: " + "; ".join(f"seed {s}: {', '.join(m) or 'none'}" for s, m in misses.items())]
    md += ["", "## Verdict", "", "- " + "; ".join(f"{k}: {'yes' if v else 'no'}" for k, v in checks.items()),
           f"- median split share {MED['split']:.1%}; half of Voynich B's: {.5 * V['split']:.1%}",
           f"- lowest recovery over the five seeds: {min(ctl.values()):.2%}",
           f"- Verdict: {verdict}"]
    (OUT / "t509.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
    drop = lambda r: {k: v for k, v in r.items() if k != "t448"}
    json.dump({"voynich": drop(V), "voynich_gates": VG, "median": MED, "seeds": {s: {**drop(r), "misses": misses[s]} for s, r in M.items()},
               "gates": G, "control": ctl, "reproduced": same, "checks": checks, "verdict": verdict}, open(OUT / "t509.json", "w"), indent=1)
