"""T326: does a line's opening glyph change the rest of the line (a key indicator), beyond page style? A and B.
Usage: t326_opening_key.py REPO BIBLES WORK DL"""
import collections, json, math, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import t311_fresh_message as T311  # noqa: E402
from anomaly_map import headers  # noqa: E402
from t130_133 import zl_lines  # noqa: E402
from t223_solver3 import pliny  # noqa: E402
from t325_oddity_screen import build, latin  # noqa: E402

NPERM, THRESH, TOP = 1000, 3.0, 7
KEY = {1: {"k": "t", "t": "k", "ch": "sh", "sh": "ch"}, 2: {"o": "a", "a": "o", "r": "l", "l": "r"}}
WEAK = {1: {"k": "t", "t": "k"}}
TESTS = {"opening -> words 3-5": (0, (2, 5), 6), "opening -> words 6-8": (0, (5, 8), 9), "word 2 -> words 4-6": (1, (3, 6), 7)}


def mi(tab):
    n = sum(sum(c.values()) for c in tab.values()); col = collections.Counter()
    for c in tab.values(): col.update(c)
    return sum(v / n * math.log2(v * n / (sum(c.values()) * col[g])) for c in tab.values() for g, v in c.items())


def test(paras, anchor, window, minw, seed):
    L = [((p["page"], li == len(p["lines"]) - 1), l) for p in paras for li, l in enumerate(p["lines"]) if li > 0 and len(l) >= minw]
    S = [l[anchor][0] for _, l in L]; keep = {g for g, _ in collections.Counter(S).most_common(TOP)}; S = [s if s in keep else "other" for s in S]
    C = [collections.Counter(g for w in l[window[0]:window[1]] for g in w) for _, l in L]

    def table(lab):
        t = collections.defaultdict(collections.Counter)
        for s, c in zip(lab, C): t[s].update(c)
        return t
    groups = collections.defaultdict(list)
    for i, (k, _) in enumerate(L): groups[k].append(i)
    r = random.Random(seed); obs = table(S); o = mi(obs); null = []; cells = collections.defaultdict(list)
    for _ in range(NPERM):
        lab = S[:]
        for g in groups.values():
            v = [S[i] for i in g]; r.shuffle(v)
            for i, x in zip(g, v): lab[i] = x
        t = table(lab); null.append(mi(t))
        for s in keep | {"other"}:
            for g in obs[s].keys() | t[s].keys(): cells[(s, g)].append(t[s][g])
    top = []
    for (s, g), v in cells.items():
        m = sum(v) / NPERM; sd = statistics.pstdev(v + [0] * (NPERM - len(v))) or 1e-9
        if m >= 10: top.append((s, g, obs[s][g], m, (obs[s][g] - m) / sd))
    top.sort(key=lambda c: -abs(c[4]))
    return dict(lines=len(L), mi=o, null=statistics.mean(null), z=(o - statistics.mean(null)) / (statistics.pstdev(null) or 1e-9), top=top[:8])


def plant_key(paras, swaps):
    opens = [g for g, _ in collections.Counter(l[0][0] for p in paras for li, l in enumerate(p["lines"]) if li > 0).most_common()]
    m = {opens[i]: sw for i, sw in swaps.items()}; out = []
    for p in paras:
        q = []
        for li, l in enumerate(p["lines"]):
            sw = m.get(l[0][0]) if li > 0 else None
            q.append([l[0]] + [tuple(sw.get(g, g) for g in w) for w in l[1:]] if sw else l[:])
        out.append(dict(p, lines=q))
    return out


def redrawn(paras, seed):
    r = random.Random(seed); pool = collections.defaultdict(list)
    for p in paras:
        for li, l in enumerate(p["lines"]):
            if li > 0: pool[p["page"]].append(l[0][0])
    return [dict(p, lines=[l[:] if li == 0 else [(r.choice(pool[p["page"]]),) + l[0][1:]] + l[1:] for li, l in enumerate(p["lines"])]) for p in paras]


if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1]).resolve(); dl = Path(sys.argv[4])
    fab = repo / "research/2026-12-19-fabrication"; sys.path.insert(0, str(fab)); argv = sys.argv; sys.argv = [argv[0]]
    import fabriquer as F1; LOCAL = F1.retoucher; import fabriquer2 as F2, fabriquer3 as F3  # noqa: E402,E401,F401
    F1.retoucher = LOCAL; sys.argv = argv
    import vx  # noqa: E402
    T311.SETTINGS = json.loads(next(l for l in (Path(__file__).parent.parent / "results/t310.md").read_text().splitlines() if l.startswith("Best settings: "))[15:])
    rows = zl_lines(repo); hdr = headers(repo); P = {l: build(rows, l, hdr) for l in "AB"}; words = pliny(dl, range(20, 28))
    mep, res, _ = F2.section("B", T311.SETTINGS["reserve"])
    scribe = [[dict(page=f"s{s}.{i}", lines=[t for t in ([tuple(vx.glyphs(w)) for w in l if w] for l in pg[1:]) if t]) for i, pg in enumerate(T311.write(F1, mep, res, s))]
              for s in range(301, 306)]
    print("## T326: does the opening glyph change the rest of the line?\n")
    print(f"Lines after the first of each paragraph. Anchor: first glyph of the line's first word (top {TOP} kept, the rest pooled). "
          f"Statistic: mutual information between the anchor and the glyphs of a window of later words. Null: anchors permuted among lines of the same page "
          f"with the same last-line flag, {NPERM} times. Primary test: opening -> words 3-5 in lines of 6+ words, combined z = (zA + zB) / sqrt 2. "
          f"Positive: a line key that swaps k/t and ch/sh after the 2nd-commonest opening glyph and o/a and r/l after the 3rd. "
          f"Negatives: Pliny Latin in the Voynich layout; opening glyphs redrawn from the same page's openings (5 seeds). "
          f"Context only: copying scribe T310 (B, 5 seeds), weaker key (k/t only), opening -> words 6-8, word 2 -> words 4-6.\n")
    print("| Text | Test | Lines A | z A | Lines B | z B | combined z |\n|---|---|---:|---:|---:|---:|---:|")
    out = {}

    def run(name, a, b, tests=TESTS, s=11):
        for tn, (an, win, mw) in tests.items():
            x = test(a, an, win, mw, s) if a else None; y = test(b, an, win, mw, s + 1)
            c = (x["z"] + y["z"]) / math.sqrt(2) if x else y["z"]; out[(name, tn)] = (x, y, c)
            print(f"| {name} | {tn} | {x['lines'] if x else '-'} | {x['z']:.2f} | {y['lines']} | {y['z']:.2f} | {c:.2f} |" if x else f"| {name} | {tn} | - | - | {y['lines']} | {y['z']:.2f} | {c:.2f} |", flush=True)
    prim = {"opening -> words 3-5": TESTS["opening -> words 3-5"]}
    run("planted line key", plant_key(P["A"], KEY), plant_key(P["B"], KEY))
    run("weaker key (k/t only)", plant_key(P["A"], WEAK), plant_key(P["B"], WEAK), prim)
    run("Latin in the same layout", latin(P["A"], words, 0), latin(P["B"], words, 60000))
    for s in range(1, 6): run(f"openings redrawn, seed {s}", redrawn(P["A"], s), redrawn(P["B"], s + 50), prim, s)
    for k, sc in enumerate(scribe): run(f"T310 scribe B, seed {301 + k}", None, sc, prim, 400 + k)
    run("Voynich", P["A"], P["B"])
    k = "opening -> words 3-5"; pa, pb, _ = out[("planted line key", k)]
    negs = [out[n] for n in out if n[1] == k and (n[0].startswith("openings redrawn") or n[0].startswith("Latin"))]
    ok = pa["z"] >= THRESH and pb["z"] >= THRESH and sum(max(x["z"], y["z"]) >= THRESH for x, y, _ in negs) <= 1
    v = out[("Voynich", k)]
    print(f"\n- Controls: planted key z A {pa['z']:.2f}, B {pb['z']:.2f}; negatives at or above {THRESH} in either language: {sum(max(x['z'], y['z']) >= THRESH for x, y, _ in negs)}/{len(negs)} -> {'pass' if ok else 'FAIL'}")
    print(f"- Voynich opening -> words 3-5: combined z {v[2]:.2f}")
    print(f"- Verdict: {'control-failed' if not ok else 'supported' if v[2] >= THRESH else 'refuted'}\n")
    print("### Strongest opening-glyph x glyph cells (Voynich, opening -> words 3-5, exploratory)\n\n| Lang | Opening | Glyph in words 3-5 | Observed | Expected | O/E | z |\n|---|---|---|---:|---:|---:|---:|")
    for lang, d in zip("AB", v[:2]):
        for s, g, o, m, z in d["top"]: print(f"| {lang} | {s} | {g} | {o} | {m:.1f} | {o / m:.2f} | {z:.1f} |")
    print("\n### Same cells for the planted key (what a line key looks like)\n\n| Lang | Opening | Glyph | Observed | Expected | O/E | z |\n|---|---|---|---:|---:|---:|---:|")
    for lang, d in zip("AB", (pa, pb)):
        for s, g, o, m, z in d["top"][:5]: print(f"| {lang} | {s} | {g} | {o} | {m:.1f} | {o / m:.2f} | {z:.1f} |")
