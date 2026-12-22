"""T513: T510's ending-to-core chart, also followed by words that start at the core. Plan: results/t513/plan.md.
Usage: t513_core_chart.py REPO BIBLES WORK DL OUTDIR"""
import collections, json, multiprocessing, random, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mx  # noqa: E402
import scorecard as SC  # noqa: E402
import gates as G  # noqa: E402
import t448_abbreviated_latin as T4  # noqa: E402
import t455_table_walk as TW  # noqa: E402
import t461_naibbe_state as N  # noqa: E402
import t467_walk_junction as W  # noqa: E402
import t486_walk_unfitted as U  # noqa: E402
import t510_suffix_chart as F  # noqa: E402

SEEDS = {"A": list(TW.SEEDS), "B": list(range(5130, 5135))}
CHART, S, MOVE, J, KS = F.CHART, F.S, F.MOVE, F.J, F.KS
PREFIXED, BARE = {}, {}  # id(sheet) -> {ending: core row}
K, BARE_ON, COUNT = [0], [True], collections.Counter()


def bare_chart(tabs):
    """Junction column (last glyph -> core glyph) and each ending's core starting with that glyph, both off sheet A."""
    cores = tabs["A"][1]; heads = [c[0] for c in cores if c]
    ends = sorted({e for t in tabs.values() for e in t[2] if e})
    glyph = {g: random.Random("t513-junction-" + g).choice(heads) for g in sorted({e[-1] for e in ends})}
    named = {e: cores[random.Random("t513-" + ".".join(e)).choice([r for r, c in enumerate(cores) if c and c[0] == glyph[e[-1]]])]
             for e in ends}
    return glyph, named


def compose(tab, n, s, move, seed, j=0, link=None, skel=None, scale=None, one=False):
    """F.compose with a second chart for words whose prefix finger is on no part."""
    rnd = random.Random(seed); side = random.Random(f"t467-{seed}"); habit = random.Random(f"t510-{seed}")
    row = [rnd.randrange(TW.ROWS) for _ in tab]; out, starts = [], []
    widths = iter([(cnt, w * scale) for sk in skel for cnt, w in sk]) if skel else None
    left, width, cl, last = 0, 0, 0, None
    COUNT.clear()

    def word():
        return sum((c[r] for c, r in zip(tab, row)), ())

    def fresh():
        while True:
            row[0] = side.randrange(TW.ROWS)
            if word(): return word()

    while len(out) < n:
        for i in range(len(tab)):
            if rnd.random() < s: continue
            row[i] = rnd.randrange(TW.ROWS)
        new_para = skel is not None and left == 0
        if j and out and not new_para and side.random() < j and out[-1][-1] in link:
            row[0] = side.choice(link[out[-1][-1]])
        kind = "prefixed" if tab[0][row[0]] else "bare"
        chart = PREFIXED[id(tab)] if kind == "prefixed" else BARE[id(tab)] if BARE_ON[0] else {}
        linked = bool(K[0]) and last in chart and not new_para and habit.random() < K[0]
        if linked: row[1] = chart[last]
        w = word()
        if j and new_para: w = fresh()
        if not w: continue
        if skel is not None:
            if new_para: (left, width), cl = next(widths), 0
            over = not new_para and cl + len(w) > width
            if over and linked: row[1] = habit.randrange(TW.ROWS); w = word()
            if j and over: w = fresh()
            if new_para or over: starts.append(len(out)); cl = 0; linked = False
            cl += len(w); left -= 1
        COUNT["words " + kind] += 1; COUNT["linked " + kind] += linked
        out.append(w); last = tab[2][row[2]]
    return out, starts


W.compose = compose


def run(job):
    """job: (section, k, seed, follow on prefix-less words)."""
    L, k, seed, bare = job
    K[0], BARE_ON[0] = k, bare
    x = W.run((L, S, MOVE, J[L], False, seed))
    x["gate"] = N.gate(x["T"]); x["count"] = dict(COUNT)
    return x


def stem(k):
    return f"k{int(round(k * 100)):03d}"


def filename(k, L, seed):
    return f"{stem(k)}_{L}" + ("" if seed == SEEDS[L][0] else f"_seed{seed}")


def show(c):
    return "".join(c) or "(none)"


def med(xs):
    return statistics.median(xs)


def off(x, v):
    return (x - v) / v


if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); out = Path(sys.argv[5]).resolve(); out.mkdir(parents=True, exist_ok=True)
    for L in "AB":
        W.V[L] = SC.structure(L); W.TV[L] = T4.measures(W.V[L], T4.SEED); W.TAB[L] = TW.table(SC.words(W.V[L]))
    rows_a, shown = U.unfitted(W.TAB["A"], CHART)
    on_b = {g: [r for r, p in enumerate(W.TAB["B"][0]) if (p[0] if p else "empty") == h] for g, (h, _) in shown.items()}
    W.LINK["A"] = rows_a, shown
    W.LINK["B"] = {g: r for g, r in on_b.items() if r}, None
    E = {L: G.edge_excess(TW.flat(W.V[L])) for L in "AB"}
    TARGET = {L: dict(wordmi=W.TV[L]["wordmi"], near=W.TV[L]["near"], edge=E[L]) for L in "AB"}
    VG = {L: N.gate(W.V[L]) for L in "AB"}
    NAMED = F.core_chart(W.TAB); GLYPH, NAMED_BARE = bare_chart(W.TAB)
    for L in "AB":
        for dest, chart in ((PREFIXED, NAMED), (BARE, NAMED_BARE)):
            dest[id(W.TAB[L])] = {e: W.TAB[L][1].index(c) for e, c in chart.items() if c in W.TAB[L][1]}
    pool = multiprocessing.get_context("fork").Pool(2)
    md = ["## T513: the ending chart also acts on words that start at the core", ""]

    def emit(*lines):
        md.extend(lines); print("\n".join(lines), flush=True)

    def write():
        (out / "t513.md").write_text("\n".join(md) + "\n")

    def five(L, k, seeds=None, bare=True):
        runs = pool.map(run, [(L, k, seed, bare) for seed in seeds or SEEDS[L]], chunksize=1)
        print(L, k, bare, [len(x["miss"]) for x in runs], [round(x["r"]["wordmi"], 3) for x in runs],
              [round(x["edge"], 3) for x in runs], file=sys.stderr, flush=True)
        return runs

    def identical(runs, ref, name, L):
        return sum(U.dumps(x["T"]).encode() == (ref / (name + ("" if seed == TW.SEEDS[0] else f"_seed{seed}")
                   + ".lines.jsonl")).read_bytes() for seed, x in zip(TW.SEEDS, runs))

    print(md[0])
    heads = sorted({c[0] for c in W.TAB["A"][1] if c})
    emit("", "### The chart", "",
         "Junction column (last glyph -> core glyph): " + ", ".join(f"{g} -> {h}" for g, h in GLYPH.items()) + ".", "",
         f"Core glyphs on sheet A: {', '.join(heads)}. " + "; ".join(
             f"Sheet {L}: {sum(e in BARE[id(W.TAB[L])] for e in W.TAB[L][2])} of {sum(map(bool, W.TAB[L][2]))} rows with an ending "
             f"have a usable prefix-less entry, {sum(e in PREFIXED[id(W.TAB[L])] for e in W.TAB[L][2])} a prefixed one" for L in "AB")
         + ".")

    emit("", "### Controls", "")
    c1 = c2 = True; legal = []
    for L in "AB":
        runs = five(L, 0, TW.SEEDS); legal += runs
        n = identical(runs, out.parent / "t501", f"indep_s05_{L}", L); c1 &= n == 5
        emit(f"1{L}. k 0, layout {L}: {n} of 5 texts byte-identical to T501's (and so to T510's k 0): {'pass' if n == 5 else 'FAIL'}")
    for L in "AB":
        runs = five(L, 1, TW.SEEDS, bare=False); legal += runs
        n = identical(runs, out.parent / "t510", f"k100_{L}", L); c2 &= n == 5
        emit(f"2{L}. k 1 with the prefix-less link off, layout {L}: {n} of 5 texts byte-identical to T510's: {'pass' if n == 5 else 'FAIL'}")
    c3 = all(x["legal"] for x in legal)
    emit(f"3. Legality, 20 control runs: {'pass' if c3 else 'FAIL'}")
    if not (c1 and c2 and c3):
        emit("", "Verdict: control-failed"); write(); sys.exit()

    def stats(runs, L):
        r = dict(seeds=[len(x["miss"]) for x in runs], misses=med(len(x["miss"]) for x in runs),
                 gate={k: med(x["gate"][k] for x in runs) for k in runs[0]["gate"]},
                 missed={k: sum(k in x["miss"] for x in runs) for k in T4.KEYS}, traits=[x["r"] for x in runs])
        for t, v in TARGET[L].items():
            xs = [x["edge"] if t == "edge" else x["r"][t] for x in runs]
            r.update({t: med(xs), t + "s": xs, t + "_ok": abs(off(med(xs), v)) <= .25})
        for kind in ("prefixed", "bare"):
            r["share_" + kind] = med(x["count"]["words " + kind] / sum(x["count"]["words " + p] for p in ("prefixed", "bare")) for x in runs)
            r["followed_" + kind] = med(x["count"]["linked " + kind] / x["count"]["words " + kind] for x in runs)
        return r

    grid = {"A": {k: five("A", k) for k in KS}}
    if not all(x["legal"] for r in grid["A"].values() for x in r):
        emit("", "Legality, grid on A: FAIL", "", "Verdict: control-failed"); write(); sys.exit()
    res = {"A": {k: stats(r, "A") for k, r in grid["A"].items()}}
    A = res["A"]
    best = min(KS, key=lambda k: (abs(off(A[k]["wordmi"], TARGET["A"]["wordmi"])), A[k]["misses"]))
    print("chosen", best, file=sys.stderr, flush=True)
    grid["B"] = {best: five("B", best)}
    grid["B"].update({k: five("B", k) for k in KS if k != best})
    if not all(x["legal"] for r in grid["B"].values() for x in r):
        emit("", "Legality, grid on B: FAIL", "", "Verdict: control-failed"); write(); sys.exit()
    res["B"] = {k: stats(grid["B"][k], "B") for k in KS}
    emit("", "Legality, all grid runs on A and B: pass.")

    for L in "AB":
        for seed, x in zip(SEEDS[L], grid[L][best]):
            (out / (filename(best, L, seed) + ".lines.jsonl")).write_text(U.dumps(x["T"]))
            (out / (filename(best, L, seed) + ".layout.json")).write_text(
                json.dumps([[[len(ln) for ln in p] for p in pg] for pg in x["T"]], separators=(",", ":")) + "\n")

    both = [k for k in KS if A[k]["wordmi_ok"] and A[k]["edge_ok"]]
    a, b = A[best], res["B"][best]
    favored = (a["wordmi_ok"] and a["edge_ok"] and a["near_ok"] and a["misses"] <= 2 and b["misses"] <= 3)
    verdict = "refuted" if not both else "favored" if favored else "undecided"

    COLS = "Word-pair MI excess | Off Voynich | Near-repeat excess | Off Voynich | Edge excess | Off Voynich | Singletons"

    def cells(r, L):
        return " | ".join(f"{r[t]:{f}}{' ✓' if r[t + '_ok'] else ' ✗'} | {off(r[t], TARGET[L][t]):+.1%}"
                          for t, f in (("wordmi", "+.3f"), ("near", "+.1%"), ("edge", "+.3f"))) + f" | {r['gate']['single']:.1%}"

    for L in "AB":
        emit("", f"### Layout {L}{' (held out)' if L == 'B' else ''}, medians of seeds {SEEDS[L][0]}-{SEEDS[L][-1]}", "",
             f"Voynich {L}: word-pair MI excess {TARGET[L]['wordmi']:+.3f}, near-repeat excess {TARGET[L]['near']:+.1%}, "
             f"edge excess {E[L]:+.3f}, singletons {VG[L]['single']:.1%}.", "",
             f"| k | Misses per seed | Median | {COLS} |", f"|---:|---|---:|" + "---:|" * 7)
        for k, r in res[L].items():
            emit(f"| {k}{' (chosen)' if k == best else ''} | {' '.join(map(str, r['seeds']))} | {r['misses']} | {cells(r, L)} |")
        emit("", f"Words and how many followed the chart, layout {L}:", "",
             "| k | Prefixed words | followed | Prefix-less words | followed |", "|---:|---:|---:|---:|---:|")
        for k, r in res[L].items():
            emit(f"| {k} | {r['share_prefixed']:.1%} | {r['followed_prefixed']:.1%} | {r['share_bare']:.1%} | {r['followed_bare']:.1%} |")
        emit("", f"Gates, layout {L} (pass marks of T461):", "", f"| Text | {N.HEAD} |", "|---|" + "---:|" * 5,
             f"| Voynich {L} | {N.row(VG[L])} |", *(f"| k = {k} | {N.row(r['gate'], VG[L])} |" for k, r in res[L].items()))
        emit("", f"T448 traits, layout {L} (median, seeds matching):", "",
             f"| Trait | Voynich {L} | " + " | ".join(f"k = {k}" for k in KS) + " |", "|---|---:|" + "---:|" * len(KS))
        for t in T4.KEYS:
            row = []
            for k in KS:
                xs = [x["r"][t] for x in grid[L][k]]
                v = tuple(med(y[i] for y in xs) for i in (0, 1)) if t == "drift" else med(xs)
                row.append(f"{T4.fmt(t, v)} ({5 - res[L][k]['missed'][t]}/5)")
            emit(f"| {SC.LABEL[t]} | {T4.fmt(t, W.TV[L][t])} | " + " | ".join(row) + " |")

    emit("", f"Chosen on A: k = {best}. k with A's word-pair MI and edge excess both within 25%: {both or 'none'}.", "",
         f"Verdict: {verdict}")
    write()
    json.dump(dict(voynich=TARGET, voynich_gates=VG, junction=GLYPH,
                   chart={show(e): dict(prefixed=show(c), bare=show(NAMED_BARE[e])) for e, c in NAMED.items()},
                   results={L: {stem(k): dict(k=k, **v) for k, v in res[L].items()} for L in "AB"},
                   chosen=best, seeds=SEEDS, verdict=verdict), open(out / "t513.json", "w"), indent=1)
