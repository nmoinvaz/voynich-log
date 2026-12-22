"""T490: T484's Currier B cipher with an uneven card deck. Plan: results/t490/plan.md.
Usage: t490_table_mix.py REPO BIBLES WORK DL OUTDIR"""
import collections, json, math, multiprocessing, random, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t466_unfitted as U  # noqa: E402

N, T448, SC = U.N, U.T448, U.SC
CHART, M, Q, SEEDS = "r2", .25, {"A": .5, "B": .7}, range(1, 6)
BASE = {"alpha": 20, "beta1": 8, "beta2": 8, "beta3": 8, "gamma1": 4, "gamma2": 4}
ORDERS = {"fixed": list(BASE)}
for i in (1, 2, 3):
    o = list(BASE); random.Random(4900 + i).shuffle(o); ORDERS[f"rand{i}"] = o
SS = [.25, .5, .75, 1, 1.5, 2, 3]
DECKS = [("fixed", 0)] + [(o, s) for o in ORDERS for s in SS]


def deck(order, s):
    w = {t: BASE[t] * (ORDERS[order].index(t) + 1) ** -s for t in BASE}; tot = sum(w.values())
    q = {t: 52 * w[t] / tot for t in BASE}; c = {t: max(1, math.floor(q[t] + 1e-9)) for t in BASE}
    while sum(c.values()) < 52: c[max(BASE, key=lambda t: q[t] - c[t])] += 1
    while sum(c.values()) > 52: c[min((t for t in BASE if c[t] > 1), key=lambda t: q[t] - c[t])] -= 1
    return c


def setting(L, order, s): return f"{CHART}_q{round(Q[L] * 100):03d}_m025_{order}_s{round(s * 100):03d}"


def text(L, order, s, seed=None):
    N.cipher.CARD_WEIGHTS[False] = deck(order, s)
    return U.run("Latin", L, CHART, Q[L], M, seed=seed)


def dump(T): return "".join(json.dumps([list(w) for w in ln], separators=(",", ":")) + "\n" for ln in N.flat(T))


def cover(T):
    """Share of tokens whose type is used five or more times."""
    c = collections.Counter(SC.words(T)); return sum(v for v in c.values() if v >= 5) / sum(c.values())


def grid(job):
    T = text(*job)
    return job, {**N.gate(T), "cover": cover(T), "types": len(set(SC.words(T))), "recovered": U.read(T, U.UNITS["Latin"])}


def seeded(job):
    L, order, s, seed = job; T = text(L, order, s, seed)
    (U.OUT / f"{setting(L, order, s)}_{L}_seed{seed}.lines.jsonl").write_text(dump(T))
    V = T448.measures(U.V[L], T448.SEED); r = T448.measures(T, T448.SEED)
    return job, {"gate": N.gate(T), "cover": cover(T), "recovered": U.read(T, U.UNITS["Latin"]), "t448": r, "missed": T448.misses(r, V)}


if __name__ == "__main__":
    U.setup()
    RES = U.OUT.parent
    pool = multiprocessing.get_context("fork").Pool(2)

    # control 1: s = 0
    assert deck("fixed", 0) == BASE == dict(N.cipher.CARD_WEIGHTS[False])
    old = json.load(open(RES / "t484/t484.json"))["grid"]["B|0.70"]
    md = ["## T490 controls", "", "Plaintext: Latin Bible, the first 56,000 letters (Genesis on).", "",
          "### 1. s = 0 against T484 (B) and T466 (A)", "", "| Layout | Seed | Text byte-identical | Gate measures equal to 1e-9 |", "|---|---:|---|---|"]
    ok = True
    T = text("B", "fixed", 0); g = N.gate(T); eq = all(abs(g[k] - old[k]) < 1e-9 for k in g); ok &= eq
    md.append(f"| B | 461 | (none saved) | {eq} |")
    base = [("B", s, RES / f"t484/r2_q070_m025_seed{s:02d}_latin_B.lines.jsonl") for s in SEEDS]
    base += [("A", None, RES / "t466/r2_q050_m025_latin_A.lines.jsonl")]
    for L, seed, path in base:
        same = dump(text(L, "fixed", 0, seed)) == path.read_text(); ok &= same
        md.append(f"| {L} | {seed or 461} | {same} | - |")

    # control 2: decryption, with the grid
    res = dict(pool.map(grid, [(L, o, s) for L in "AB" for o, s in DECKS], 1))
    md += ["", "### 2. Decryption with the key, seed 461", "", "| Order | s | Cards " + " ".join(BASE) + " | A | B |", "|---|---:|---|---:|---:|"]
    md += [f"| {o} | {s} | {' '.join(str(deck(o, s)[t]) for t in BASE)} | {res['A', o, s]['recovered']:.2%} | {res['B', o, s]['recovered']:.2%} |" for o, s in DECKS]
    ok &= all(r["recovered"] >= .99 for r in res.values())
    md += ["", "Orders: " + "; ".join(f"{k}: {' '.join(v)}" for k, v in ORDERS.items()), "", f"Controls pass: {ok}"]
    (U.OUT / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(md), flush=True)
    if not ok: sys.exit("control-failed: nothing scored against the Voynich")

    # fit on h2 in characters alone
    VG = {L: N.gate(U.V[L]) for L in "AB"}; VC = {L: cover(U.V[L]) for L in "AB"}
    order_key = list(ORDERS)
    fit = {L: min(DECKS, key=lambda d: (abs(res[(L, *d)]["h2c"] - VG[L]["h2c"]), d[1], order_key.index(d[0]))) for L in "AB"}
    md = ["## T490: table mix", "", "✓ / ✗ = passes the gate against the Voynich of that layout. 5+ = share of tokens in types used five or more times."]
    for L in "AB":
        md += ["", f"### Layout {L}, q = {Q[L]:.2f}, seed 461", "", f"| Order, s | {N.HEAD} | Passed | Types | 5+ |", "|---|" + "---:|" * 8,
               f"| Voynich {L} | {N.row(VG[L])} | - | {len(set(SC.words(U.V[L]))):,} | {VC[L]:.1%} |"]
        md += [f"| {o} {s}{' (fit)' if (o, s) == fit[L] else ''} | {N.row(res[L, o, s], VG[L])} | {sum(N.passes(res[L, o, s], VG[L]).values())} | "
               f"{res[L, o, s]['types']:,} | {res[L, o, s]['cover']:.1%} |" for o, s in DECKS]

    # verdict seeds
    S = dict(pool.map(seeded, [(L, *fit[L], s) for L in "AB" for s in SEEDS], 1))
    out = {}
    for L in "AB":
        R = [S[(L, *fit[L], s)] for s in SEEDS]
        med = {k: statistics.median(x["gate"][k] for x in R) for k in R[0]["gate"]}
        out[L] = {"runs": R, "median": med, "gates": N.passes(med, VG[L]), "misses": statistics.median(len(x["missed"]) for x in R),
                  "cover": statistics.median(x["cover"] for x in R)}
        md += ["", f"## Layout {L}: {fit[L][0]} s = {fit[L][1]}, cards {deck(*fit[L])}, seeds 1 to 5", "",
               f"| Seed | {N.HEAD} | Passed | T448 missed | 5+ | Traits |", "|---|" + "---:|" * 8 + "---|",
               f"| Voynich {L} | {N.row(VG[L])} | - | - | {VC[L]:.1%} | |"]
        md += [f"| {s} | {N.row(x['gate'], VG[L])} | {sum(N.passes(x['gate'], VG[L]).values())} | {len(x['missed'])} | {x['cover']:.1%} | {', '.join(x['missed'])} |"
               for s, x in zip(SEEDS, R)]
        md += [f"| median | {N.row(med, VG[L])} | {sum(out[L]['gates'].values())} | {out[L]['misses']} | {out[L]['cover']:.1%} | |", "",
               f"| Trait | Voynich {L} | Cipher | Seeds matching |", "|---|---:|---:|---:|"]
        V = T448.measures(U.V[L], T448.SEED); traits = out[L]["traits"] = {}
        for k in T448.KEYS:
            xs = [x["t448"][k] for x in R]
            m = tuple(statistics.median(a[i] for a in xs) for i in (0, 1)) if k == "drift" else statistics.median(xs)
            hit = sum(k not in x["missed"] for x in R); traits[k] = {"voynich": V[k], "median": m, "matching": hit}
            md.append(f"| {SC.LABEL[k]} | {T448.fmt(k, V[k])} | {T448.fmt(k, m)} | {hit}/5 |")

    h2ok = lambda r, t: abs(r["h2c"] - t["h2c"]) <= .15 and abs(r["h2g"] - t["h2g"]) <= .15
    both = [d for d in DECKS if h2ok(res[("B", *d)], VG["B"]) and N.passes(res[("B", *d)], VG["B"])["edge"]]
    b = out["B"]
    ok = all(x["recovered"] >= .99 for x in S.values())
    if not ok: verdict = "control-failed"
    elif all(b["gates"].values()) and b["misses"] <= 4: verdict = "favored"
    elif not both: verdict = "refuted"
    else: verdict = "undecided"
    md += ["", "## Verdict", "", f"- B decks with h2 in band and edge MI within 25%: {len(both)} of {len(DECKS)}",
           f"- chosen B deck: {fit['B']}; median gates {b['gates']}; median traits missed {b['misses']}",
           f"- chosen A deck: {fit['A']}", f"- decryption at all verdict seeds >= 99%: {ok}", f"- Verdict: {verdict}"]
    (U.OUT / "t490.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
    json.dump({"voynich": {L: {**VG[L], "cover": VC[L]} for L in "AB"}, "decks": {f"{o}|{s}": deck(o, s) for o, s in DECKS},
               "grid": {f"{L}|{o}|{s}": r for (L, o, s), r in res.items()}, "fit": fit, "chosen": out, "verdict": verdict},
              open(U.OUT / "t490.json", "w"), indent=1)
