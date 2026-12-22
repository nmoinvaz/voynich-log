"""T497: T489's run-together words on T490's decks. Plan: results/t497/plan.md.
Usage: t497_fusion_deck.py REPO BIBLES WORK DL OUTDIR"""
import collections, json, multiprocessing, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t489_fusion as F  # noqa: E402
import t490_table_mix as D  # noqa: E402

U, N, T448, SC = F.U, F.N, F.T448, F.SC
DECK = {"A": ("fixed", 0), "B": ("fixed", 2)}
FS, SEEDS = F.FS, range(1, 6)
CACHE = {}


def use(L):
    """Put deck L on the desk, and give the reader its table priors."""
    w = N.cipher.CARD_WEIGHTS[False] = D.deck(*DECK[L])
    F.SHARE = {t: k / sum(w.values()) for t, k in w.items()}; F.READ = CACHE.setdefault(L, {})


def text(L, f, seed=None): use(L); return F.text(L, f, seed)


def cover(words):
    c = collections.Counter(tuple(w) for w in words); return sum(v for v in c.values() if v >= 5) / sum(c.values())


def load(path): return [w for line in path.read_text().splitlines() for w in json.loads(line)]


def control(job):
    T, truth = text(*job); latin, plain = F.recovery(T, truth, job[1])
    return job, {"latin": latin, "plain": plain}


def score(job):
    T = text(*job)[0]; return job, {**F.measures(T), "cover": cover(SC.words(T))}


if __name__ == "__main__":
    F.setup()
    OUT = U.OUT; RES = OUT.parent
    t490 = json.load(open(RES / "t490/t490.json"))
    assert {L: tuple(x) for L, x in t490["fit"].items()} == DECK
    saved = lambda L, s: RES / f"t490/{D.setting(L, *DECK[L])}_{L}_seed{s}.lines.jsonl"
    old = lambda L, s: RES / f"t489/r2_q{round(F.Q[L] * 100):03d}_m025_f006_{L}_seed{s}.lines.jsonl"

    # step 1
    md = ["## T497 step 1: share of tokens in types used five or more times", "", "| Text | A | B |", "|---|---:|---:|",
          "| Voynich | " + " | ".join(f"{cover(SC.words(U.V[L])):.1%}" for L in "AB") + " |"]
    for name, p in (("T489 cipher, Greshko deck, f = .06", old), ("T490 cipher, chosen deck, f = 0", saved)):
        md.append(f"| {name} | " + " | ".join(f"{statistics.median(cover(load(p(L, s))) for s in SEEDS):.1%}" for L in "AB") + " |")
    (OUT / "step1.md").write_text("\n".join(md) + "\n"); print("\n".join(md), flush=True)

    pool = multiprocessing.get_context("fork").Pool(2)

    # control 1
    md = ["## T497 controls", "", "Plaintext: Latin Bible, the first 56,000 letters (Genesis on).", "", "### 1. Saved texts reproduced", "",
          "| Layout | Against | Seeds byte-identical |", "|---|---|---:|"]
    ok = True
    for L, f, p, name in (("A", 0, saved, "T490, f = 0"), ("B", 0, saved, "T490, f = 0"), ("A", .06, old, "T489, f = .06")):
        same = sum(F.dump(text(L, f, s)[0]) == p(L, s).read_text() for s in SEEDS); ok &= same == 5
        md.append(f"| {L} | {name} | {same}/5 |")

    # control 2
    ctl = dict(pool.map(control, [(L, f, None) for L in "AB" for f in FS], 1))
    md += ["", "### 2. Plaintext letters recovered, seed 461", "", "| f | A | B | A, no Latin | B, no Latin |", "|---:|---:|---:|---:|---:|"]
    md += [f"| {f:.2f} | {ctl['A', f, None]['latin']:.2%} | {ctl['B', f, None]['latin']:.2%} | {ctl['A', f, None]['plain']:.2%} | {ctl['B', f, None]['plain']:.2%} |" for f in FS]
    passed = [f for f in FS if min(ctl[L, f, None]["latin"] for L in "AB") >= .99]
    ok &= any(f > 0 for f in passed)
    md += ["", f"Rates passing: {passed}", "", f"Controls pass: {ok}"]
    (OUT / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(md), flush=True)
    if not ok: sys.exit("control-failed: nothing scored against the Voynich")

    # grid, choice of f on A
    use("A"); V = {L: {**F.measures(U.V[L]), "cover": cover(SC.words(U.V[L]))} for L in "AB"}
    res = dict(pool.map(score, [(L, f, None) for L in "AB" for f in passed], 1))
    h2ok = lambda r, t: abs(r["h2c"] - t["h2c"]) <= .15 and abs(r["h2g"] - t["h2g"]) <= .15
    rel = lambda r, t, k: abs(r[k] - t[k]) / t[k]
    pool_f = [f for f in passed if h2ok(res["A", f, None], V["A"])] or passed
    best = min(pool_f, key=lambda f: (rel(res["A", f, None], V["A"], "single") + rel(res["A", f, None], V["A"], "split"), f))

    seeded = [(L, f, s) for L in "AB" for f in sorted({0, best}) for s in SEEDS]
    sctl = dict(pool.map(control, seeded, 1)); S = dict(pool.map(score, seeded, 1))
    seeds_ok = all(x["latin"] >= .99 for x in sctl.values())
    low_seeds = [f"{L} f = {f:.2f} seed {s}: {x['latin']:.2%}" for (L, f, s), x in sorted(sctl.items()) if x["latin"] < .99]
    extra = ["", "### 3. Verdict seeds (they must also pass, as T489)", "", "| Layout | f | Seed | Recovered |", "|---|---:|---:|---:|"]
    extra += [f"| {L} | {f:.2f} | {s} | {x['latin']:.2%} |" for (L, f, s), x in sorted(sctl.items())]
    with open(OUT / "controls.md", "a") as h: h.write("\n".join(extra + ["", f"Verdict seeds pass: {seeds_ok}"]) + "\n")
    for L in "AB":
        for s in SEEDS:
            (OUT / f"{D.setting(L, *DECK[L])}_f{round(best * 100):03d}_{L}_seed{s}.lines.jsonl").write_text(F.dump(text(L, best, s)[0]))

    def median(L, f):
        R = [S[L, f, s] for s in SEEDS]
        m = {k: statistics.median(r[k] for r in R) for k in ("edge", "single", "h2c", "h2g", "reset", "split", "cv", "near", "cover")}
        m["tokens"] = R[0]["tokens"]; m["misses"] = statistics.median(len(T448.misses(r["t448"], V[L]["t448"])) for r in R)
        return m

    MED = {(L, f): median(L, f) for L in "AB" for f in sorted({0, best})}
    head = "| Tokens | Edge MI excess | Singletons | Split share | 5+ | h2 chars / glyphs | Line reset | Length CV | Near-repeat | T448 missed |"
    bar = "|---:" * 10 + "|"
    def row(r, L, voynich=False):
        miss = "-" if voynich else r["misses"] if "misses" in r else len(T448.misses(r["t448"], V[L]["t448"]))
        return (f"{r['tokens']:,} | {r['edge']:+.3f} | {r['single']:.1%} | {r['split']:.1%} | {r['cover']:.1%} | {r['h2c']:.3f} / {r['h2g']:.3f} | "
                f"{r['reset']:.2f} | {r['cv']:.3f} | {r['near']:+.1%} | {miss}")
    md = ["## T497: run-together words on T490's decks", "", "Plaintext: Latin Bible, the first 56,000 letters (Genesis on). 5+ = share of tokens in types used five or more times."]
    for L in "AB":
        md += ["", f"### Grid, layout {L}, deck {DECK[L][0]} s = {DECK[L][1]}, seed 461", "", "| f " + head, "|---" + bar, f"| Voynich {L} | {row(V[L], L, True)} |"]
        md += [f"| {f:.2f} | {row(res[L, f, None], L)} |" for f in passed]
    md += ["", f"Chosen on A: f = {best:.2f}", "", "### Medians of seeds 1 to 5", "", "| Layout, f " + head, "|---" + bar]
    for L in "AB":
        md.append(f"| Voynich {L} | {row(V[L], L, True)} |")
        md += [f"| {L}, {f:.2f} | {row(MED[L, f], L)} |" for f in sorted({0, best})]
    md += ["", "Recovery at the chosen f, seeds 1 to 5: " + ", ".join(f"{L} {min(sctl[L, best, s]['latin'] for s in SEEDS):.2%} (min)" for L in "AB")]
    md += ["", f"### T448 traits at f = {best:.2f}, median of five seeds", "", "| Trait | Voynich A | Cipher A | Seeds A | Voynich B | Cipher B | Seeds B |", "|---|" + "---:|" * 6]
    for k in T448.KEYS:
        cells = []
        for L in "AB":
            xs = [S[L, best, s]["t448"][k] for s in SEEDS]
            m = tuple(statistics.median(x[i] for x in xs) for i in (0, 1)) if k == "drift" else statistics.median(xs)
            cells += [T448.fmt(k, V[L]["t448"][k]), T448.fmt(k, m), f"{sum(SC.match(k, x, V[L]['t448'][k]) for x in xs)}/5"]
        md.append(f"| {SC.LABEL[k]} | " + " | ".join(cells) + " |")
    b, t = MED["B", best], V["B"]
    checks = {"singletons within 10%": rel(b, t, "single") <= .10, "split share within 25%": rel(b, t, "split") <= .25, "h2 in band": h2ok(b, t)}
    low = all(res["B", f, None]["split"] < .5 * t["split"] for f in passed)
    verdict = "control-failed" if not seeds_ok else "favored" if all(checks.values()) else "refuted" if low else "undecided"
    top = max(passed, key=lambda f: res["B", f, None]["split"])
    md += ["", "## Verdict", "", f"- B at f = {best:.2f}: " + "; ".join(f"{k}: {'yes' if v else 'no'}" for k, v in checks.items()),
           f"- verdict seeds under 99% recovery: {low_seeds or 'none'}; if any, the measures above are reported but carry no verdict",
           f"- highest B split share: {res['B', top, None]['split']:.1%} at f = {top:.2f}; half of Voynich B's: {.5 * t['split']:.1%}", f"- Verdict: {verdict}"]
    (OUT / "t497.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
    drop = lambda r: {k: v for k, v in r.items() if k != "t448"}
    json.dump({"voynich": {L: drop(V[L]) for L in "AB"}, "decks": DECK, "grid": {f"{L}|{f}": drop(res[L, f, None]) for L in "AB" for f in passed},
               "median": {f"{L}|{f}": r for (L, f), r in MED.items()}, "seeds": {f"{L}|{f}|{s}": drop(r) for (L, f, s), r in S.items()},
               "control": {f"{L}|{f}|{s or 461}": r for (L, f, s), r in {**ctl, **sctl}.items()},
               "best": best, "checks": checks, "verdict": verdict}, open(OUT / "t497.json", "w"), indent=1)
