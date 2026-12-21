"""T466: junction-keyed Naibbe with an unfitted chart and a final-glyph modifier. Plan: results/t466/plan.md.
Usage: t466_unfitted.py REPO BIBLES WORK DL OUTDIR"""
import json, multiprocessing, random, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mx, vx  # noqa: E402
import scorecard as SC  # noqa: E402
import t448_abbreviated_latin as T448  # noqa: E402
import t461_naibbe_state as N  # noqa: E402

F = ["y", "n", "r", "l", "s"]
QS, MS = (.5, .8, 1.0), (0, .25, .5, 1.0)
CHARTS = {"abc": dict(zip(["l", "n", "r", "y", "other"], N.TABLES))}
for i in range(1, 6):
    rnd = random.Random(4660 + i); CHARTS[f"r{i}"] = {k: rnd.choice(N.TABLES) for k in N.CLASSES}
GRID = [(c, q, m) for c in CHARTS for q in QS for m in MS]
name = lambda c, q, m: f"{c}_q{int(q * 100):03d}_m{int(m * 100):03d}"
PARSE, UNDO = {}, {}


def parse(word):
    """The reading of a word from the tables, None if it has none."""
    if word not in PARSE:
        r = N.decoder.decrypt_naibbe_token(word, *N.MAPS, basic=True, compound=False)
        PARSE[word] = None if r == "[?]" else r
    return PARSE[word]


def restorations(w):
    return [r for r in (parse("".join(w[:-1]) + f) for f in F) if r is not None]


def undoable(w):
    """Glyphs of F that can replace the last glyph of w and still be undone by the reader."""
    if w not in UNDO:
        UNDO[w] = [h for h in F if h != w[-1] and parse("".join(w[:-1]) + h) is None
                   and restorations(w[:-1] + (h,)) == [parse("".join(w))]] if w[-1] in F else []
    return UNDO[w]


class Modifying(N.Scribe):
    m, last_made = 0, None

    def __init__(self, chart, q, seed=None):
        super().__init__(chart, q, N.SEED if seed is None else seed)
        self.alter = random.Random(f"alter {N.SEED if seed is None else seed}")
        Modifying.last_made = self

    def word(self, unit, last):
        s = super().word(unit, last)
        if not self.m or self.alter.random() >= self.m: return s
        w = N.glyphs(s); c = undoable(w)
        return "".join(w[:-1]) + self.alter.choice(c) if c else s


def read(T, units, knows_modifier=True):
    good = tot = 0
    for w, u in zip(SC.words(T), units):
        r = parse("".join(w))
        if r is None and knows_modifier and w[-1] in F:
            c = restorations(w); r = c[0] if len(c) == 1 else None
        good += sum(a == b for a, b in zip(r, u)) if r is not None and len(r) == len(u) else 0; tot += len(u)
    return good / tot


def changed(T, units):
    ws = SC.words(T); return sum(parse("".join(w)) is None for w in ws) / len(ws)


def run(lang, L, chart, q, m, seed=None):
    u = UNITS[lang]; N.TAB = CHARTS.get(chart, FITTED); Modifying.m = m
    N.Scribe.__init__ = INIT if seed is None else (lambda self, c, q_, s=seed: INIT(self, c, q_, s))
    s = N.stream(u, "tab", q); scale = SC.mean_len(s[:20000]) / VM[L]
    return N.place(u, "tab", q, "fresh", SK[L], scale)


def save(T, nm): N.OUT = OUT; N.save(T, nm)


def control(job):
    T = {L: run("Latin", L, *job) for L in "AB"}
    save(T["A"], f"{name(*job)}_latin_A")
    return job, {L: (read(T[L], UNITS["Latin"]), read(T[L], UNITS["Latin"], False), changed(T[L], UNITS["Latin"])) for L in "AB"}


def score(job): return job, N.gate(run("Latin", "A", *job))


def setup():
    global OUT, V, SK, VM, FITTED, UNITS, INIT
    repo, dl, OUT = Path(sys.argv[1]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5]).resolve()
    mx.setup(repo, dl); OUT.mkdir(parents=True, exist_ok=True)
    N.cipher, N.decoder = N.load_archive(repo)
    N.G = N.cipher.placeholder_to_glyph; N.LET = sorted({k.split("_")[-1] for k in N.G}); N.MAPS = N.decoder.build_reverse_mappings(N.cipher.glyph_df)
    V = {L: SC.structure(L) for L in "AB"}; SK = {L: SC.skeleton(V[L]) for L in "AB"}; VM = {L: SC.mean_len(SC.words(V[L])) for L in "AB"}
    N.OE, FITTED = N.charts(V["A"])
    UNITS = {lang: N.units_of(lang) for lang in ("Latin", "Italian")}
    INIT = Modifying.__init__; N.Scribe = Modifying


if __name__ == "__main__":
    setup()
    pool = multiprocessing.get_context("fork").Pool(2)

    # controls
    out = ["## T466 controls", "", "Charts (class of last glyph -> table):", ""]
    out += [f"- {c}: " + ", ".join(f"{k} -> {t[k]}" for k in N.CLASSES) for c, t in CHARTS.items()]
    out += ["", "### 1. Decryption with the key, Latin (share of plaintext letters recovered)", "",
            "| Setting | A | B | A, modifier unknown | B, modifier unknown | Words changed A | Words changed B |", "|---|" + "---:|" * 6]
    ctl = dict(pool.map(control, GRID, 1)); ok = True
    for job in GRID:
        a, b = ctl[job]["A"], ctl[job]["B"]; ok &= min(a[0], b[0]) >= .99
        out.append(f"| {name(*job)} | {a[0]:.2%} | {b[0]:.2%} | {a[1]:.1%} | {b[1]:.1%} | {a[2]:.1%} | {b[2]:.1%} |")
    old = json.load(open(OUT.parent / "t461/t461.json"))["settings"]
    out += ["", "### 2. m = 0 with T461's fitted chart, q .5, against T461 tab_q050_fresh", "",
            "| Layout | Run | Tokens | Edge MI excess | Singletons | h2 chars | h2 glyphs | Line reset |", "|---|---|" + "---:|" * 6]
    for L in "AB":
        T = run("Latin", L, "fitted", .5, 0); save(T, f"fitted_q050_m000_latin_{L}")
        r, o = N.gate(T), old[f"tab_q050_fresh|Latin|{L}"]; good = all(abs(r[k] - o[k]) < 1e-9 for k in o); ok &= good
        for n, x in (("T461", o), ("T466", r)):
            out.append(f"| {L} | {n} | {x['tokens']:,} | {x['edge']:+.4f} | {x['single']:.2%} | {x['h2c']:.4f} | {x['h2g']:.4f} | {x['reset']:.3f} |")
        out.append(f"| {L} | {'pass' if good else 'FAIL'} | | | | | | |")
    out += ["", f"Controls pass: {ok}"]
    (OUT / "controls.md").write_text("\n".join(out) + "\n"); print("\n".join(out), flush=True)
    if not ok: sys.exit("control-failed: nothing scored against the Voynich")

    # A grid
    VG = {L: N.gate(V[L]) for L in "AB"}; t = VG["A"]
    res = dict(pool.map(score, GRID, 1))
    dist = lambda r: abs(r["edge"] - t["edge"]) / t["edge"] + abs(r["single"] - t["single"]) / t["single"]
    best = min(GRID, key=lambda j: (-sum(N.passes(res[j], t).values()), dist(res[j])))
    allp = [j for j in GRID if all(N.passes(res[j], t).values())]
    B = {}
    for job in [best] + [j for j in allp if j != best]:
        T = run("Latin", "B", *job); save(T, f"{name(*job)}_latin_B"); B[job] = N.gate(T)
    out = ["## T466 gate measures", "", "✓ / ✗ = passes the gate against the Voynich of that layout.",
           "", "### Latin, layout A, all 72 settings", "", f"| Setting | {N.HEAD} | Passed |", "|---|" + "---:|" * 6, f"| Voynich A | {N.row(t)} | - |"]
    out += [f"| {name(*j)} | {N.row(res[j], t)} | {sum(N.passes(res[j], t).values())} |" for j in GRID]
    out += ["", f"Chosen on A: {name(*best)}", "", "### Latin, layout B (held out): chosen setting, then other A settings passing all four", "",
            f"| Setting | {N.HEAD} | Passed |", "|---|" + "---:|" * 6, f"| Voynich B | {N.row(VG['B'])} | - |"]
    out += [f"| {name(*j)} | {N.row(B[j], VG['B'])} | {sum(N.passes(B[j], VG['B']).values())} |" for j in B]

    # Italian on the chosen setting
    out += ["", "### Italian, chosen setting", "", f"| Layout | Recovered | {N.HEAD} | Passed |", "|---|" + "---:|" * 7]
    TEXT, italian = {}, {}
    for L in "AB":
        for lang in UNITS:
            TEXT[lang, L] = T = run(lang, L, *best); save(T, f"{name(*best)}_{lang.lower()}_{L}")
        rec = read(TEXT["Italian", L], UNITS["Italian"])
        if rec < .99: out.append(f"| {L} | {rec:.2%} control failed, not scored | | | | | | |"); continue
        r = italian[L] = N.gate(TEXT["Italian", L])
        out.append(f"| {L} | {rec:.2%} | {N.row(r, VG[L])} | {sum(N.passes(r, VG[L]).values())} |")

    # T448 12-trait harness on the chosen setting
    m = {}; out += ["", f"## T448 harness, chosen setting {name(*best)}"]
    for L in "AB":
        cols = {f"Voynich {L}": V[L], "Latin": TEXT["Latin", L]}
        if L in italian: cols["Italian"] = TEXT["Italian", L]
        M = {n: T448.measures(T, T448.SEED) for n, T in cols.items()}; tv = M[f"Voynich {L}"]
        out += ["", f"### Layout {L}", "", "| Trait | " + " | ".join(M) + " |", "|---|" + "---:|" * len(M)]
        for k in T448.KEYS:
            out.append(f"| {SC.LABEL[k]} | " + " | ".join(T448.fmt(k, r[k]) + ("" if r is tv else (" ✓" if SC.match(k, r[k], tv[k]) else " ✗")) for r in M.values()) + " |")
        out.append("| Traits missed (of 12) | " + " | ".join("-" if r is tv else str(len(T448.misses(r, tv))) for r in M.values()) + " |")
        m[L] = {n: {"missed": T448.misses(r, tv), **r} for n, r in M.items()}

    gates_B = N.passes(B[best], VG["B"]); missed = len(m["B"]["Latin"]["missed"])
    edge_any = [j for j in GRID if N.passes(res[j], t)["edge"]]
    single10 = [j for j in GRID if j[2] and abs(res[j]["single"] - t["single"]) <= .10 * t["single"] and N.passes(res[j], t)["h2"]]
    verdict = "favored" if all(gates_B.values()) and missed <= 4 else "refuted" if not edge_any else "undecided"
    top = max(GRID, key=lambda j: res[j]["single"])
    out += ["", "## Verdict", "", f"- A settings passing all four gates: {[name(*j) for j in allp] or 'none'}",
            f"- A settings with edge MI excess within 25%: {len(edge_any)} of {len(GRID)}",
            f"- Chosen: {name(*best)}; gates on B {gates_B}; T448 traits missed on B: {missed}",
            f"- m > 0 settings with singletons within 10% on A and h2 passing: {[name(*j) for j in single10] or 'none'}",
            f"- Highest singleton share on A: {res[top]['single']:.1%} ({name(*top)}) against Voynich {t['single']:.1%}",
            f"- Verdict: {verdict}"]
    (OUT / "t466.md").write_text("\n".join(out) + "\n")
    json.dump({"voynich": VG, "A": {name(*j): {**res[j], "changed": ctl[j]["A"][2]} for j in GRID}, "B": {name(*j): B[j] for j in B},
               "italian": italian, "t448": m, "best": name(*best), "verdict": verdict, "charts": CHARTS}, open(OUT / "t466.json", "w"), indent=1)
    print("\n".join(out), flush=True)

    # ten further seeds of the chosen setting
    md = [f"## T466: {name(*best)}, Latin, ten further seeds", "",
          "| Layout | Edge MI excess (min to max) | Singletons (min to max) | Passes edge | singletons | h2 | reset | all four |", "|---|" + "---:|" * 7]
    for L in "AB":
        R = []
        for seed in range(1, 11):
            T = run("Latin", L, *best, seed=seed); save(T, f"{name(*best)}_seed{seed:02d}_latin_{L}"); R.append(N.gate(T))
        ps = [N.passes(r, VG[L]) for r in R]
        rng = lambda k, f: f"{f.format(min(r[k] for r in R))} to {f.format(max(r[k] for r in R))}"
        md.append(f"| {L} | {rng('edge', '{:+.3f}')} | {rng('single', '{:.1%}')} | " + " | ".join(f"{sum(p[k] for p in ps)}/10" for k in ps[0])
                  + f" | {sum(all(p.values()) for p in ps)}/10 |")
    (OUT / "seeds.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
