"""T461: Naibbe tables chosen by the glyph just written. Plan and fixed rule: results/t461/plan.md.
Usage: t461_naibbe_state.py REPO BIBLES WORK DL OUTDIR"""
import collections, csv, json, math, os, random, sys, types
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mx, vx, gates  # noqa: E402
import scorecard as SC  # noqa: E402
import t448_abbreviated_latin as T448  # noqa: E402

SEED, LETTERS, TABLES = 461, 56000, ["alpha", "beta1", "beta2", "beta3", "gamma1", "gamma2"]
SETTINGS = [(c, q, s) for c in ("tab", "hom") for q in (.5, .8, 1.0) for s in ("carry", "fresh")]
CLASSES = ["y", "n", "l", "r", "other"]


def load_archive(repo):
    """Import Greshko's code from the archive; a small stand-in covers the two pandas calls it makes."""
    class Frame(dict):
        def iterrows(self): return ((i, {"code": c, "glyphs": g}) for i, (c, g) in enumerate(zip(self["code"], self["glyphs"])))

    def read_csv(path):
        rows = list(csv.DictReader(open(path, encoding="utf-8-sig")))
        return Frame(code=[r["code"] for r in rows], glyphs=[r["glyphs"] for r in rows])

    sys.modules["pandas"] = types.SimpleNamespace(read_csv=read_csv)
    here = os.getcwd(); ctl = repo / "voynich_20261028/controls"
    os.chdir(ctl); sys.path.append(str(ctl))
    import naibbe_cv_vc_reuse as cipher
    import decrypt_naibbe as decoder
    os.chdir(here)
    cipher.RESPACING_MODE = "random"; cipher.ENABLE_SHORT_RANGE_REUSE = cipher.ENABLE_LONG_RANGE_REUSE = False
    return cipher, decoder


def units_of(lang):
    s = cipher.clean_line(" ".join(vx.bible(lang)))[:LETTERS]
    assert len(s) == LETTERS
    random.seed(SEED); return cipher.respace_plaintext(s)


def glyphs(s): return tuple(vx.glyphs(s))
def cls(g): return g if g in ("y", "n", "l", "r") else "other"


def charts(V):
    """O/E of the next word's first glyph given the class of the last one, from Voynich A lines."""
    p = [(cls(a[-1]), b[0]) for pg in V for para in pg for ln in para for a, b in zip(ln, ln[1:])]
    n = len(p); c = collections.Counter(x for x, _ in p); f = collections.Counter(y for _, y in p); cf = collections.Counter(p)
    oe = {(k, g): (cf[k, g] + .5) / (c[k] * f[g] / n + .5) for k in CLASSES for g in set(f) | {glyphs(e)[0] for e in G.values()}}
    tab = {k: max(TABLES, key=lambda t: sum(math.log(oe[k, glyphs(G[f"{st}_{t}_{x}"])[0]]) for st in ("unigram", "prefix") for x in LET))
           for k in CLASSES}
    return oe, tab


class Scribe:
    def __init__(self, chart, q, seed=SEED):
        self.chart, self.q, self.rnd, self.deck = chart, q, random.Random(seed), []

    def card(self):
        if not self.deck:
            self.deck = [t for t, k in cipher.CARD_WEIGHTS[False].items() for _ in range(k)]; self.rnd.shuffle(self.deck)
        return self.deck.pop()

    def table(self, c, state, letter):
        """The table the chart gives after a glyph of class c."""
        if self.chart == "tab": return TAB[c]
        w = cipher.CARD_WEIGHTS[False]
        return max(TABLES, key=lambda t: (OE[c, glyphs(G[f"{state}_{t}_{letter}"])[0]], w[t] * self.rnd.random()))

    def word(self, unit, last):
        """unit: one or two plaintext letters; last: the glyph just written, None if nothing is to the left."""
        state = "unigram" if len(unit) == 1 else "prefix"
        rule = None
        if last is not None and self.q and self.rnd.random() < self.q: rule = self.table(cls(last), state, unit[0])
        if len(unit) == 1: return G[f"unigram_{rule or self.card()}_{unit}"]
        for i in range(cipher.MAX_BIGRAM_RETRIES):
            if i == 20: rule = None
            p = f"prefix_{rule or self.card()}_{unit[0]}"; s = f"suffix_{self.card()}_{unit[1]}"
            w = G[p] + G[s]
            if w not in cipher.unigram_glyphs and not any(x != (p, s) for x in cipher.bigram_catalog.get(w, ())): return w
        raise RuntimeError(f"no unambiguous spelling for {unit}")


def stream(units, chart, q):
    sc, out, last = Scribe(chart, q), [], None
    for u in units:
        out.append(glyphs(sc.word(u, last))); last = out[-1][-1]
    return out


def place(units, chart, q, start, skel, scale):
    """Encipher while wrapping as scorecard.wrap_into does."""
    sc, T, i, last = Scribe(chart, q), [], 0, None
    for sk in skel:
        if i + sum(n for n, _ in sk) > len(units): break
        pg = []
        for n, w in sk:
            lines, cur, cl = [], [], 0
            for u in units[i:i + n]:
                if start == "fresh" and not cur: last = None
                x = glyphs(sc.word(u, last))
                if cur and cl + len(x) > w * scale:
                    lines.append(cur); cur, cl = [], 0
                    if start == "fresh": x = glyphs(sc.word(u, None))
                cur.append(x); cl += len(x); last = x[-1]
            lines.append(cur); pg.append(lines); i += n
        T.append(pg)
    return T


def flat(T): return [ln for pg in T for para in pg for ln in para]
def tokens(T): return len(SC.words(T))


def recovered(T, units):
    ws = SC.words(T); good = tot = 0
    for w, u in zip(ws, units):
        r = decoder.decrypt_naibbe_token("".join(w), *MAPS, basic=True, compound=False)
        good += sum(a == b for a, b in zip(r, u)) if len(r) == len(u) else 0; tot += len(u)
    return good / tot


def chars(lines): return [[tuple("".join(w)) for w in ln] for ln in lines]


def gate(T):
    L = flat(T)
    return {"tokens": tokens(T), "edge": gates.edge_excess(L), "single": gates.singleton_share(L),
            "h2c": gates.h2(chars(L)), "h2g": gates.h2(L), "reset": SC.reset(T, random.Random(1))}


def passes(r, t):
    return {"edge": abs(r["edge"] - t["edge"]) <= .25 * t["edge"], "single": abs(r["single"] - t["single"]) <= .25 * t["single"],
            "h2": abs(r["h2c"] - t["h2c"]) <= .15 and abs(r["h2g"] - t["h2g"]) <= .15,
            "reset": SC.match("reset", r["reset"], t["reset"])}


def save(T, name):
    (OUT / f"{name}.lines.jsonl").write_text("".join(json.dumps([list(w) for w in ln], separators=(",", ":")) + "\n" for ln in flat(T)))


def run(lang, L, chart, q, start):
    u = UNITS[lang]; s = stream(u, chart, q); scale = SC.mean_len(s[:20000]) / VM[L]
    T = place(u, chart, q, start, SK[L], scale)
    if start == "carry": assert T == SC.wrap_into(s, SK[L], scale)
    return T


def row(r, t=None):
    m = passes(r, t) if t else {}
    mark = lambda k: (" ✓" if m[k] else " ✗") if t else ""
    return (f"{r['tokens']:,} | {r['edge']:+.3f}{mark('edge')} | {r['single']:.1%}{mark('single')} | {r['h2c']:.3f} / {r['h2g']:.3f}{mark('h2')} | "
            f"{r['reset']:.2f}{mark('reset')}")


HEAD = "Tokens | Edge MI excess | Singletons | h2 chars / glyphs | Line reset"
name = lambda c, q, s: f"{c}_q{int(q * 100):03d}_{s}"

if __name__ == "__main__":
    repo, dl, OUT = Path(sys.argv[1]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5]).resolve()
    mx.setup(repo, dl); OUT.mkdir(parents=True, exist_ok=True)
    cipher, decoder = load_archive(repo)
    G = cipher.placeholder_to_glyph; LET = sorted({k.split("_")[-1] for k in G}); MAPS = decoder.build_reverse_mappings(cipher.glyph_df)
    V = {L: SC.structure(L) for L in "AB"}; SK = {L: SC.skeleton(V[L]) for L in "AB"}; VM = {L: SC.mean_len(SC.words(V[L])) for L in "AB"}
    OE, TAB = charts(V["A"])
    UNITS = {lang: units_of(lang) for lang in ("Latin", "Italian")}
    arch = [glyphs(w) for l in open(repo / "voynich_20261028/controls/generated/naibbe_ciphertext.txt") for w in l.split()]

    # controls
    ok = True; out = ["## T461 controls", "", "Table chart (class of last glyph -> table): " + ", ".join(f"{k} -> {TAB[k]}" for k in CLASSES), "",
                      "### 1. Decryption with the key (share of plaintext letters recovered)", "", "| Setting | Latin A | Latin B | Italian A | Italian B |", "|---|---:|---:|---:|---:|"]
    TEXT = {}
    for c, q, s in [("tab", 0.0, "carry")] + SETTINGS:
        nm = name(c, q, s) if q else "q000"; cells = []
        for lang in UNITS:
            for L in "AB":
                T = TEXT[nm, lang, L] = run(lang, L, c, q, s); save(T, f"{nm}_{lang.lower()}_{L}")
                v = recovered(T, UNITS[lang]); ok &= v >= .99; cells.append(f"{v:.2%}")
        out.append(f"| {nm} | " + " | ".join(cells) + " |")
    out += ["", "### 2. q = 0 against the archive ciphertext at the same token count", "", "| Layout | Text | Tokens | Edge MI excess | Edge MI raw | Singletons |", "|---|---|---:|---:|---:|---:|"]
    for L in "AB":
        a = SC.wrap_into(arch, SK[L], SC.mean_len(arch[:20000]) / VM[L]); save(a, f"archive_naibbe_{L}")
        r = {n: (tokens(T), gates.edge_excess(flat(T)), gates.edge_mi(flat(T)), gates.singleton_share(flat(T))) for n, T in
             (("archive (Pliny)", a), ("q = 0 (Latin Bible)", TEXT["q000", "Latin", L]))}
        for n, v in r.items(): out.append(f"| {L} | {n} | {v[0]:,} | {v[1]:+.4f} | {v[2]:.4f} | {v[3]:.1%} |")
        x, y = r.values(); good = abs(x[1] - y[1]) <= .01 and abs(x[3] - y[3]) <= .05; ok &= good
        out.append(f"| {L} | difference ({'pass' if good else 'FAIL'}) | | {y[1] - x[1]:+.4f} | | {100 * (y[3] - x[3]):+.1f} points |")
    out += ["", f"Controls pass: {ok}"]
    (OUT / "controls.md").write_text("\n".join(out) + "\n"); print("\n".join(out), flush=True)
    if not ok: sys.exit("control-failed: nothing scored against the Voynich")

    # scoring
    VG = {L: gate(V[L]) for L in "AB"}
    res = {f"{nm}|{lang}|{L}": gate(T) for (nm, lang, L), T in TEXT.items()}
    refs = {}
    for L in "AB":
        for n, s in (("Timm", [tuple(vx.glyphs(w)) for w in vx.timm()]), ("Naibbe (archive)", arch)):
            refs[f"{n}|{L}"] = gate(SC.wrap_into(s, SK[L], SC.mean_len(s[:20000]) / VM[L]))
    out = ["## T461 gate measures", "", "✓ / ✗ = passes the plan's criterion against the Voynich of that layout."]
    for lang in UNITS:
        for L in "AB":
            out += ["", f"### {lang}, layout {L}", "", f"| Setting | {HEAD} | Passed |", "|---|" + "---:|" * 6, f"| Voynich {L} | {row(VG[L])} | - |"]
            for nm in ["q000"] + [name(*x) for x in SETTINGS]:
                r = res[f"{nm}|{lang}|{L}"]; out.append(f"| {nm} | {row(r, VG[L])} | {sum(passes(r, VG[L]).values())} |")
            for n in ("Timm", "Naibbe (archive)"):
                r = refs[f"{n}|{L}"]; out.append(f"| {n} | {row(r, VG[L])} | {sum(passes(r, VG[L]).values())} |")

    def key(nm):
        r, t = res[f"{nm}|Latin|A"], VG["A"]
        return (-sum(passes(r, t).values()), abs(r["edge"] - t["edge"]) / t["edge"] + abs(r["single"] - t["single"]) / t["single"])

    grid = [name(*x) for x in SETTINGS]; best = min(grid, key=key)
    allp = [n for n in grid if all(passes(res[f"{n}|Latin|A"], VG["A"]).values())]
    both = [n for n in grid if all(passes(res[f"{n}|Latin|A"], VG["A"])[k] for k in ("edge", "single"))]
    if allp and all(passes(res[f"{best}|Latin|B"], VG["B"]).values()): verdict = "favored"
    elif not both: verdict = "refuted"
    else: verdict = "undecided"

    # T448 12-trait harness on the best setting
    m = {}; out += ["", f"## T448 harness, best setting on Latin A: {best}"]
    for L in "AB":
        arch_T = SC.wrap_into(arch, SK[L], SC.mean_len(arch[:20000]) / VM[L])
        tm = [tuple(vx.glyphs(w)) for w in vx.timm()]
        cols = {f"Voynich {L}": V[L], f"{best} Latin": TEXT[best, "Latin", L], f"{best} Italian": TEXT[best, "Italian", L],
                "q000 Latin": TEXT["q000", "Latin", L], "Timm": SC.wrap_into(tm, SK[L], SC.mean_len(tm[:20000]) / VM[L]), "Naibbe (archive)": arch_T}
        M = {n: T448.measures(T, T448.SEED) for n, T in cols.items()}; t = M[f"Voynich {L}"]
        out += ["", f"### Layout {L}", "", "| Trait | " + " | ".join(M) + " |", "|---|" + "---:|" * len(M)]
        for k in T448.KEYS:
            out.append(f"| {SC.LABEL[k]} | " + " | ".join(T448.fmt(k, r[k]) + ("" if r is t else (" ✓" if SC.match(k, r[k], t[k]) else " ✗")) for r in M.values()) + " |")
        out.append("| Traits missed (of 12) | " + " | ".join("-" if r is t else str(len(T448.misses(r, t))) for r in M.values()) + " |")
        m[L] = {n: {"missed": T448.misses(r, t), **r} for n, r in M.items()}
    out += ["", "## Verdict", "", f"- Latin A settings passing all four: {allp or 'none'}", f"- Latin A settings with edge MI and singletons both within 25%: {both or 'none'}",
            f"- Best setting: {best}; passes on A {passes(res[f'{best}|Latin|A'], VG['A'])}; on B {passes(res[f'{best}|Latin|B'], VG['B'])}",
            f"- Verdict: {verdict}"]
    (OUT / "t461.md").write_text("\n".join(out) + "\n")
    json.dump({"voynich": VG, "settings": res, "refs": refs, "t448": m, "best": best, "verdict": verdict, "table_chart": TAB},
              open(OUT / "t461.json", "w"), indent=1)
    print("\n".join(out))
