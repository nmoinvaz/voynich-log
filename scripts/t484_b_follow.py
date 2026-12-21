"""T484: Currier B as T466's chosen cipher with the chart followed more strictly. Plan: results/t484/plan.md.
Usage: t484_b_follow.py REPO BIBLES WORK DL OUTDIR"""
import json, multiprocessing, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t466_unfitted as U  # noqa: E402

CHART, M, SEEDS = "r2", .25, range(1, 6)
QS = [round(.5 + .05 * i, 2) for i in range(11)]
N, T448, SC = U.N, U.T448, U.SC


def text(L, q, seed=None): return U.run("Latin", L, CHART, q, M, seed=seed)


def dump(T): return "".join(json.dumps([list(w) for w in ln], separators=(",", ":")) + "\n" for ln in N.flat(T))


def grid(job):
    L, q = job; T = text(L, q)
    return job, {**N.gate(T), "recovered": U.read(T, U.UNITS["Latin"])}


def seeded(job):
    L, q, seed = job; T = text(L, q, seed)
    (U.OUT / f"{U.name(CHART, q, M)}_seed{seed:02d}_latin_{L}.lines.jsonl").write_text(dump(T))
    V = T448.measures(U.V[L], T448.SEED); r = T448.measures(T, T448.SEED)
    return job, {"gate": N.gate(T), "recovered": U.read(T, U.UNITS["Latin"]), "t448": r, "missed": T448.misses(r, V)}


if __name__ == "__main__":
    U.setup()
    old = json.load(open(U.OUT.parent / "t466/t466.json"))
    pool = multiprocessing.get_context("fork").Pool(2)

    # controls
    T = text("B", .5); g = N.gate(T); o = old["B"]["r2_q050_m025"]
    same_gate = all(abs(g[k] - o[k]) < 1e-9 for k in o)
    same_text = dump(T) == (U.OUT.parent / "t466/r2_q050_m025_latin_B.lines.jsonl").read_text()
    r, v = (T448.measures(x, T448.SEED) for x in (T, U.V["B"]))
    missed, was = T448.misses(r, v), old["t448"]["B"]["Latin"]["missed"]
    res = dict(pool.map(grid, [(L, q) for L in "AB" for q in QS], 1))
    ok = same_gate and same_text and missed == was and all(x["recovered"] >= .99 for x in res.values())
    md = ["## T484 controls", "", "### 1. q = .5, seed 461, B, against T466 r2_q050_m025", "",
          "| Check | Result |", "|---|---|", f"| gate measures equal to 1e-9 | {same_gate} |", f"| text byte-identical | {same_text} |",
          f"| T448 traits missed | {len(missed)} ({', '.join(missed)}); T466: {len(was)}; same: {missed == was} |",
          "", "### 2. Decryption with the key", "", "| q | A | B |", "|---:|---:|---:|"]
    md += [f"| {q:.2f} | {res['A', q]['recovered']:.2%} | {res['B', q]['recovered']:.2%} |" for q in QS]
    md += ["", f"Controls pass: {ok}"]
    (U.OUT / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(md), flush=True)
    if not ok: sys.exit("control-failed: nothing further scored")

    # fit q on edge MI alone
    VG = {L: N.gate(U.V[L]) for L in "AB"}
    fit = {L: min(QS, key=lambda q: (abs(res[L, q]["edge"] - VG[L]["edge"]), q)) for L in "AB"}
    q = fit["B"]
    md = ["## T484: q on the grid, seed 461", "", "✓ / ✗ = passes the gate against the Voynich of that layout."]
    for L in "AB":
        md += ["", f"### Layout {L}", "", f"| q | {N.HEAD} | Passed |", "|---:|" + "---:|" * 6, f"| Voynich {L} | {N.row(VG[L])} | - |"]
        md += [f"| {x:.2f}{' (fit)' if x == fit[L] else ''} | {N.row(res[L, x], VG[L])} | {sum(N.passes(res[L, x], VG[L]).values())} |" for x in QS]

    # five further seeds of the fitted q
    S = dict(pool.map(seeded, [("B", q, s) for s in SEEDS], 1))
    R = [S["B", q, s] for s in SEEDS]
    med = {k: statistics.median(x["gate"][k] for x in R) for k in R[0]["gate"]}
    gates = N.passes(med, VG["B"]); misses = statistics.median(len(x["missed"]) for x in R)
    ok = all(x["recovered"] >= .99 for x in R)
    md += ["", f"## Verdict runs: B, q = {q:.2f}, seeds 1 to 5", "", f"| Seed | {N.HEAD} | Passed | T448 missed | Traits |", "|---|" + "---:|" * 7 + "---|",
           f"| Voynich B | {N.row(VG['B'])} | - | - | |"]
    md += [f"| {s} | {N.row(x['gate'], VG['B'])} | {sum(N.passes(x['gate'], VG['B']).values())} | {len(x['missed'])} | {', '.join(x['missed'])} |"
           for s, x in zip(SEEDS, R)]
    md += [f"| median | {N.row(med, VG['B'])} | {sum(gates.values())} | {misses} | |", "", "### T448 traits, B, median of five seeds", "",
           "| Trait | Voynich B | Cipher | Seeds matching |", "|---|---:|---:|---:|"]
    V = T448.measures(U.V["B"], T448.SEED); traits = {}
    for k in T448.KEYS:
        xs = [x["t448"][k] for x in R]
        m = tuple(statistics.median(a[i] for a in xs) for i in (0, 1)) if k == "drift" else statistics.median(xs)
        hit = sum(k not in x["missed"] for x in R); traits[k] = {"voynich": V[k], "median": m, "matching": hit}
        md.append(f"| {SC.LABEL[k]} | {T448.fmt(k, V[k])} | {T448.fmt(k, m)} | {hit}/5 |")
    if not ok: verdict = "control-failed"
    elif all(gates.values()) and misses <= 4: verdict = "favored"
    elif not gates["h2"] or not gates["reset"] or misses >= 7: verdict = "refuted"
    else: verdict = "undecided"
    md += ["", "## Verdict", "", f"- q: A {fit['A']:.2f} (descriptive), B {q:.2f}", f"- median gates on B: {gates}; median traits missed: {misses}",
           f"- decryption at all five seeds >= 99%: {ok}", f"- Verdict: {verdict}"]
    (U.OUT / "t484.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
    json.dump({"voynich": VG, "fit": fit, "grid": {f"{L}|{x:.2f}": res[L, x] for L in "AB" for x in QS},
               "seeds": [{"seed": s, **x} for s, x in zip(SEEDS, R)], "median": med, "misses": misses, "gates": gates, "traits": traits,
               "verdict": verdict}, open(U.OUT / "t484.json", "w"), indent=1)
