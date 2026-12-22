"""T524: one cipher scribe for both sections, only q differs. Plan: results/t524/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t524_one_cipher.py REPO BIBLES WORK DL OUTDIR"""
import json, multiprocessing, random, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gates  # noqa: E402
import t504_deck_fusion as R  # noqa: E402
from t252_joins import joins  # noqa: E402

F, U, N, T448, SC = R.F, R.U, R.N, R.T448, R.SC
S, FRAC, SEEDS = 2, .15, range(550, 555)
KEYS = ("split", "single", "h2c", "h2g", "edge", "h1c", "h1g", "reset")


def split(T): return joins(SC.words(T))[1]


def measure(T):
    lines = N.flat(T); ch = N.chars(lines)
    return {"tokens": sum(map(len, lines)), "split": split(T), "single": gates.singleton_share(lines), "edge": gates.edge_excess(lines),
            "h1c": gates.h1(ch), "h1g": gates.h1(lines), "h2c": gates.h2(ch), "h2g": gates.h2(lines),
            "reset": SC.reset(T, random.Random(1)), "t448": T448.measures(T, T448.SEED)}


def control(job): L, seed = job; return job, R.recovery(L, S, FRAC, seed)
def score(job): L, seed = job; return job, measure(R.text(L, S, FRAC, seed)[0])


def checks(m, t):
    rel = lambda k: abs(m[k] - t[k]) / t[k]
    return {"split share within 25%": rel("split") <= .25, "singletons within 10%": rel("single") <= .10,
            "h2 within .15 bit": all(abs(m[k] - t[k]) <= .15 for k in ("h2c", "h2g")), "edge excess within 25%": rel("edge") <= .25,
            "T448 misses at most 4": m["misses"] <= 4}


def median_trait(xs, k):
    return tuple(statistics.median(x[n] for x in xs) for n in (0, 1)) if k == "drift" else statistics.median(xs)


if __name__ == "__main__":
    R.setup()
    OUT = U.OUT; RES = OUT.parent
    pool = multiprocessing.get_context("fork").Pool(2)
    say = lambda md: print("\n".join(md), flush=True)

    md = ["## T524 controls", "", "Plaintext: Latin Bible, the first 56,000 letters of `vx.bible` (the first 60,000 words, Genesis on).", "",
          "| Control | Result | Pass |", "|---|---|---|"]
    passed = []
    def add(name, got, ok): passed.append(ok); md.append(f"| {name} | {got} | {'yes' if ok else 'no'} |"); print(md[-1], flush=True)
    old = "t515/r2_q050_m025_fixed_s2000_f015_A_seed520.lines.jsonl"
    same = F.dump(R.text("A", S, FRAC, 520)[0]) == (RES / old).read_text()
    add("T515 A seed 520 reproduced", "byte-identical" if same else "differs", same)
    for L, want in (("A", .332), ("B", .412)):
        add(f"Split share of Voynich {L}", f"{split(U.V[L]):.1%}", abs(split(U.V[L]) - want) < .0005)
    ref = json.loads((RES / "t509/t509.json").read_text())
    r = measure(R.text("B", 2, .06, 480)[0]); was = {**ref["seeds"]["480"], **ref["gates"]["480"]}
    missed = T448.misses(r["t448"], T448.measures(U.V["B"], T448.SEED))
    worst = max(abs(r[k] - was[k]) for k in ("split", "single", "h2c", "h2g", "edge"))
    add("T509 B seed 480 rescored: largest gate difference, T448 misses", f"{worst:.1e}; {', '.join(missed)}",
        worst < 1e-9 and missed == was["misses"])
    jobs = [(L, i) for L in "AB" for i in SEEDS]
    ctl = dict(pool.map(control, jobs, 1))
    for L, i in jobs: add(f"Reader on {L} seed {i}", f"{ctl[L, i]:.2%}", ctl[L, i] >= .99)
    ok = all(passed)
    md += ["", f"Controls pass: {ok}"]
    (OUT / "controls.md").write_text("\n".join(md) + "\n")
    cj = {f"{L}|{i}": v for (L, i), v in ctl.items()}
    if not ok:
        (OUT / "t524.json").write_text(json.dumps({"control": cj, "verdict": "control-failed"}, indent=1) + "\n")
        sys.exit("control-failed: nothing scored against the Voynich")

    for L, i in jobs:
        T = R.text(L, S, FRAC, i)[0]
        (OUT / f"{L}_seed{i}.lines.jsonl").write_text(F.dump(T))
        (OUT / f"{L}_seed{i}.layout.json").write_text(json.dumps([[[len(ln) for ln in p] for p in pg] for pg in T], separators=(",", ":")) + "\n")

    scored = dict(pool.map(score, jobs, 1))
    V = {L: measure(U.V[L]) for L in "AB"}
    miss = {(L, i): T448.misses(scored[L, i]["t448"], V[L]["t448"]) for L, i in jobs}
    MED = {L: {**{k: statistics.median(scored[L, i][k] for i in SEEDS) for k in KEYS}, "tokens": scored[L, SEEDS[0]]["tokens"],
               "misses": statistics.median(len(miss[L, i]) for i in SEEDS)} for L in "AB"}
    C = {L: checks(MED[L], V[L]) for L in "AB"}
    per = {(L, i): checks({**scored[L, i], "misses": len(miss[L, i])}, V[L]) for L, i in jobs}
    refuted = any(MED[L]["misses"] >= 7 or MED[L]["split"] < .5 * V[L]["split"] for L in "AB")
    verdict = "favored" if all(v for L in "AB" for v in C[L].values()) else "refuted" if refuted else "undecided"

    def row(m, n):
        return (f"{m['tokens']:,} | {m['split']:.1%} | {m['single']:.1%} | {m['h2c']:.3f} / {m['h2g']:.3f} | {m['edge']:+.3f} | "
                f"{m['h1c']:.3f} / {m['h1g']:.3f} | {m['reset']:.2f} | {n}")

    md = ["## T524: one cipher scribe for both sections", "",
          "Plaintext: Latin Bible, the first 56,000 letters of `vx.bible` (the first 60,000 words, Genesis on). r2, m .25, fixed card "
          "order, s 2, f .15, q .50 (A) and .70 (B). Seeds 550 to 554. Plan: `plan.md`; controls: `controls.md`."]
    for L in "AB":
        md += ["", f"### Section {L}", "",
               "| Text | Tokens | Split share | Singletons | h2 chars / glyphs | Edge MI excess | H1 chars / glyphs | Line reset | T448 missed |",
               "|---" + "|---:" * 8 + "|", f"| Voynich {L} | {row(V[L], '-')} |"]
        md += [f"| Seed {i} | {row(scored[L, i], len(miss[L, i]))} |" for i in SEEDS]
        md += [f"| Median | {row(MED[L], MED[L]['misses'])} |"]
    md += ["", "### Criteria (median of five seeds; in brackets, seeds passing alone)", "", "| Criterion | A | B |", "|---|---|---|"]
    for k in C["A"]:
        md.append(f"| {k} | " + " | ".join(f"{'yes' if C[L][k] else 'no'} ({sum(per[L, i][k] for i in SEEDS)}/5)" for L in "AB") + " |")
    dev = lambda L, k: f"{(MED[L][k] - V[L][k]) / V[L][k]:+.1%}"
    md += ["", "| Median against Voynich | A | B |", "|---|---:|---:|"]
    md += [f"| {n} | {dev('A', k)} | {dev('B', k)} |" for k, n in (("split", "Split share"), ("single", "Singletons"), ("edge", "Edge MI excess"))]
    md += [f"| {n}, bit | " + " | ".join(f"{MED[L][k] - V[L][k]:+.3f}" for L in "AB") + " |" for k, n in (("h2c", "h2 characters"), ("h2g", "h2 glyphs"))]
    md += ["", "### T448 traits (cipher: median of five seeds)", "",
           "| Trait | Voynich A | Cipher A | Seeds A | Voynich B | Cipher B | Seeds B |", "|---|" + "---:|" * 6]
    for k in T448.KEYS:
        cells = []
        for L in "AB":
            xs = [scored[L, i]["t448"][k] for i in SEEDS]
            cells += [T448.fmt(k, V[L]["t448"][k]), T448.fmt(k, median_trait(xs, k)), f"{sum(k not in miss[L, i] for i in SEEDS)}/5"]
        md.append(f"| {SC.LABEL[k]} | " + " | ".join(cells) + " |")
    md += ["", "Traits missed:", ""] + [f"- {L} seed {i}: {', '.join(miss[L, i]) or 'none'}" for L, i in jobs]
    md += ["", "## Verdict", ""]
    md += [f"- {L}: median misses {MED[L]['misses']}; split share {MED[L]['split']:.1%} against half of Voynich's {.5 * V[L]['split']:.1%}" for L in "AB"]
    md += [f"- lowest recovery over the ten seeds: {min(ctl.values()):.2%}", f"- Verdict: {verdict}"]
    (OUT / "t524.md").write_text("\n".join(md) + "\n"); say(md)
    drop = lambda r: {k: v for k, v in r.items() if k != "t448"}
    (OUT / "t524.json").write_text(json.dumps({
        "voynich": V, "median": MED, "checks": C, "seeds": {f"{L}|{i}": {**scored[L, i], "misses": miss[L, i]} for L, i in jobs},
        "control": cj, "verdict": verdict}, indent=1) + "\n")
