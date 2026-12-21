"""T418d: does the scribe squeeze the spaces as the pen nears the right margin?
Scribe's process: a scribe who sees the margin coming and still has words to fit narrows the last spaces of the line. A narrow,
doubtful space is what transcribers mark as uncertain (','). Squeezing predicts more uncertain spaces in a line's last gaps than in its
middle, given the glyphs on both sides, and more so in lines that ran fuller than the page's usual width (the scribe was short of room).
Falsifier: the gap before a line's last word is no more often uncertain than mid-line gaps with the same glyph context.
Lines: non-final paragraph lines without drawing gaps (T418c's parser), pooled A+B for the rule (the pen's spacing is a habit of the
hand on the page, and the split layouts are too small), A and B shown apart. Gaps: '.' or ',' between two readable words; the gap
after the first word is left out. Position: k1 = before the last word, k2 = before the penultimate word, mid = the rest. Context
strata: left word's last glyph x right word's first glyph x right word's length (1-2, 3-4, 5+ glyph units). OR = Mantel-Haenszel odds
ratio of an uncertain space at k1 (or k2) against mid gaps. Fill = EVA characters plus spaces over the median of the page's non-final
lines; hi = fill >= 1, lo = fill < 1. 95% CIs: pages resampled (1000 draws).
Controls (the Voynich's own lines, 10 runs each): negative: uncertain marks shuffled among the gaps of the same page and context
stratum (position erased); squeeze plant: on top of the shuffled marks, a k1 '.' in a hi-fill line turns into ',' with probability
equal to half the k1 base rate (+50%); position-only plant: the same raise at k1 in every line.
Rule, fixed before running. Supported (squeezing at the margin) if OR k1 has its CI above 1 in ZL and IT2a and the hi/lo ratio of the
k1 OR has its CI above 1 in both; refuted if OR k1's CI upper end is below 1.2 in both; else undecided (a k1 excess that does not
grow with fill reads as a line-end trait, not squeezing). Control-failed unless the negative reads supported in at most 1 of 10, the
squeeze plant reads supported in 8+ of 10, and the position-only plant reads supported in at most 2 of 10.
Descriptive: k2 (anticipation), paragraph-final short lines (fill <= .6), A and B apart.
Usage: t418d_margin_squeeze.py REPO BIBLES WORK DL OUT.md"""
import collections, math, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t162_169 import mh  # noqa: E402
from t418c_short_line_end import full_lines  # noqa: E402

NBOOT, NRUN, SEED = 1000, 10, 4184


def lb(n): return 0 if n <= 2 else 1 if n <= 4 else 2


def gaps(L, lgs=("A", "B"), short=False):
    """Records (page, position 'k1'/'k2'/'mid', fill bin 'hi'/'lo', context, uncertain)."""
    by = collections.defaultdict(list)
    for l in L:
        if l["lg"] in lgs and not l["plast"]: by[l["page"]].append(l["chars"])
    med = {p: statistics.median(v) for p, v in by.items()}; out = []
    for l in L:
        if l["lg"] not in lgs or l["gap"] or l["page"] not in med: continue
        fill = l["chars"] / med[l["page"]]
        if short:
            if not (l["plast"] and not l["pfirst"] and fill <= .6): continue
        elif l["plast"]: continue
        t = l["toks"]; n = len(t)
        for j in range(2, n):
            (_, a), (s, b) = t[j - 1], t[j]
            if a is None or b is None or s not in (".", ","): continue
            pos = "k1" if j == n - 1 else "k2" if j == n - 2 else "mid"
            out.append([l["page"], pos, "hi" if fill >= 1 else "lo", (a[-1], b[0], lb(len(b))), s == ","])
    return out


def table(G):
    t = collections.Counter()
    for p, ps, f, c, u in G: t[(ps, f, c, u)] += 1
    return t


def OR(T, pos, fb=None):
    """Mantel-Haenszel OR from a count table {(position, fill bin, context, uncertain): n}, or from records."""
    if isinstance(T, list): T = table(T)
    st = collections.defaultdict(lambda: [0, 0, 0, 0])
    for (ps, f, c, u), n in T.items():
        if fb and f != fb: continue
        if ps == pos: st[c][0 if u else 1] += n
        elif ps == "mid": st[c][2 if u else 3] += n
    return mh([tuple(v) for v in st.values()])


def boot(G, r, nboot):
    by = collections.defaultdict(list)
    for g in G: by[g[0]].append(g)
    tabs = {p: table(v) for p, v in by.items()}; pages = sorted(tabs)
    k1, k2, rat = [], [], []
    for _ in range(nboot):
        B = collections.Counter()
        for p in (r.choice(pages) for _ in pages): B.update(tabs[p])
        a, h, lo = OR(B, "k1"), OR(B, "k1", "hi"), OR(B, "k1", "lo"); k1.append(a); k2.append(OR(B, "k2"))
        rat.append(h / lo if lo and lo != float("inf") else float("inf"))
    q = lambda v: (sorted(v)[int(.025 * nboot)], sorted(v)[int(.975 * nboot) - 1])
    return q(k1), q(k2), q(rat)


def summary(G, r, nboot=NBOOT):
    T = table(G); k1, k2, hi, lo = OR(T, "k1"), OR(T, "k2"), OR(T, "k1", "hi"), OR(T, "k1", "lo"); c1, c2, cr = boot(G, r, nboot)
    base = {ps: (sum(g[4] for g in G if g[1] == ps) / max(1, sum(g[1] == ps for g in G))) for ps in ("k1", "k2", "mid")}
    return dict(k1=k1, k2=k2, hi=hi, lo=lo, rat=hi / lo if lo else float("inf"), c1=c1, c2=c2, cr=cr, base=base, n=len(G))


def reading(S):
    if S["c1"][0] > 1 and S["cr"][0] > 1: return "supported"
    if S["c1"][1] < 1.2: return "refuted"
    return "undecided"


def shuffled(G, r):
    st = collections.defaultdict(list)
    for i, g in enumerate(G): st[(g[0], g[3])].append(i)
    out = [g[:] for g in G]
    for idx in st.values():
        u = [G[i][4] for i in idx]; r.shuffle(u)
        for i, x in zip(idx, u): out[i][4] = x
    return out


def plant(G, r, only_hi):
    base = sum(g[4] for g in G if g[1] == "k1") / sum(g[1] == "k1" for g in G); p = .5 * base / (1 - base)
    for g in G:
        if g[1] == "k1" and not g[4] and (g[2] == "hi" or not only_hi) and r.random() < p: g[4] = True
    return G


def fmt(name, S):
    return (f"| {name} | {S['n']} | {S['base']['mid']:.3f} / {S['base']['k2']:.3f} / {S['base']['k1']:.3f} | {S['k1']:.2f} ({S['c1'][0]:.2f} to "
            f"{S['c1'][1]:.2f}) | {S['k2']:.2f} ({S['c2'][0]:.2f} to {S['c2'][1]:.2f}) | {S['hi']:.2f} / {S['lo']:.2f} | {S['rat']:.2f} "
            f"({S['cr'][0]:.2f} to {S['cr'][1]:.2f}) | {reading(S)} |")


if __name__ == "__main__":
    repo, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[5]); r = random.Random(SEED)
    ZL = full_lines(repo / "voynich_20261028/data/ZL3b-n.txt"); IT = full_lines(repo / "voynich_20261028/data/IT2a-n.txt")
    hdr = ["| Text | Gaps | Uncertain rate mid / k2 / k1 | OR k1 (CI) | OR k2 (CI) | OR k1 hi / lo fill | hi / lo ratio (CI) | Reading |",
           "|---|---:|---|---|---|---|---|---|"]
    md = ["## T418d: are spaces squeezed as the pen nears the right margin?\n",
          "Uncertain spaces (',') by gap position in non-final paragraph lines; Mantel-Haenszel odds ratios against mid-line gaps, stratified by "
          "left last glyph x right first glyph x right word length. CIs: pages resampled.\n", "### Controls (the Voynich's own gaps, marks shuffled within page and context)\n"] + hdr
    tally = collections.Counter()
    for name, L in (("ZL", ZL), ("IT2a", IT)):
        G = gaps(L)
        for kind in ("negative", "squeeze plant", "position-only plant"):
            for k in range(NRUN):
                rr = random.Random(SEED + 100 * k + len(kind)); X = shuffled(G, rr)
                if kind != "negative": X = plant(X, rr, kind == "squeeze plant")
                S = summary(X, r, NBOOT // 2); tally[(name, kind)] += reading(S) == "supported"
                if k < 2: md.append(fmt(f"{name} {kind}, run {k + 1}", S))
                print(fmt(f"{name} {kind}, run {k + 1}", S), file=sys.stderr, flush=True)
    ctl = all(tally[(n, "negative")] <= 1 and tally[(n, "squeeze plant")] >= 8 and tally[(n, "position-only plant")] <= 2 for n in ("ZL", "IT2a"))
    md += ["", "Supported readings out of 10: " + ", ".join(f"{n} {k} {c}" for (n, k), c in tally.items()),
           f"\nControls: {'pass' if ctl else 'FAIL'} (negative at most 1, squeeze plant 8+, position-only plant at most 2, each transcription).\n",
           "### Voynich\n"] + hdr
    res = {}
    for name, L in (("ZL", ZL), ("IT2a", IT)):
        for lgs, lab in ((("A", "B"), "A+B (scored)"), (("A",), "A"), (("B",), "B")):
            S = summary(gaps(L, lgs), r); md.append(fmt(f"Voynich {name}, {lab}", S)); print(md[-1], file=sys.stderr, flush=True)
            if lab.startswith("A+B"): res[name] = S
        G = gaps(L, short=True); n1 = sum(g[1] == "k1" for g in G); u1 = sum(g[4] for g in G if g[1] == "k1"); um = sum(g[4] for g in G if g[1] == "mid")
        nm = sum(g[1] == "mid" for g in G); md.append(f"| Voynich {name}, short paragraph-final lines (descriptive) | {len(G)} | {um / max(nm, 1):.3f} / - / "
                                                       f"{u1 / max(n1, 1):.3f} | {OR(G, 'k1'):.2f} | | | | |")
    a, b = res["ZL"], res["IT2a"]
    if not ctl: v = "control-failed"
    elif reading(a) == reading(b) == "supported": v = "supported (spaces squeezed near the margin)"
    elif a["c1"][1] < 1.2 and b["c1"][1] < 1.2: v = "refuted (no squeezing at the line end)"
    else: v = "undecided"
    md += ["", f"- A+B: OR k1 ZL {a['k1']:.2f} ({a['c1'][0]:.2f} to {a['c1'][1]:.2f}), IT2a {b['k1']:.2f} ({b['c1'][0]:.2f} to {b['c1'][1]:.2f}); "
           f"hi/lo ZL {a['rat']:.2f} ({a['cr'][0]:.2f} to {a['cr'][1]:.2f}), IT2a {b['rat']:.2f} ({b['cr'][0]:.2f} to {b['cr'][1]:.2f}): {v}."]
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
