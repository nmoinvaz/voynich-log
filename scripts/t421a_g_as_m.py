"""T421a: is `g` a variant of the line-end `m`?
Scribe's process tested: at the end of a line the scribe writes `m`, mostly in place of `r` (STRUCTURE item 8). Sometimes the same
line-end stroke gets an extra tail or a longer flourish, and the transcriber reads it as `g` (IT2a reads ZL's `g` as `m` in 25 of
69 aligned spots, T419a). If so, the words that end in `g` are the same words, in the same lines, as the words that end in line-end
`m`: the same glyph before the closer, the same first glyph, the same length, the same crowded lines. If `g` is a sign of its own,
or a variant of another closer, its words look like that closer's words instead, or like none.
Falsified if: another closer's words fit `g`'s words better than `m`'s do (with page-bootstrap support), or `g` fits `m` worse
than real `m` words of the same number do.
Units: line-final words (last word of each paragraph line, t328 lines), per layout. Candidates X: final glyph units other than `g`
with >= 40 line-final tokens in the layout and at least twice its `g` count. Features per token: the glyph before the closer (`#` for one-glyph words; categories
with < 5 reference tokens pooled), the word's first glyph (`#` for one-glyph words), the length in glyph units (1..6+), the line's
word count (<= 5, 6-7, 8-9, 10+). Model for X: per-feature frequencies over X's line-final tokens of the same layout, add-0.5
smoothing (naive Bayes). Score LL_X = mean over `g`'s line-final tokens of the summed log-probabilities under X; winner = argmax.
Support = share of 1000 page bootstraps of `g`'s tokens in which the winner wins. Pooled cell: each token scored against its own
layout's models (primary); A and B cells are secondary.
Controls, at each cell's own `g` count (200 draws each; the planted tokens are removed from their source's model):
 - positive (m source): n random line-final `m` tokens relabeled; `m` must win in >= 80% of draws. Its LL_m 5th percentile is
   the fit bar.
 - specificity (other source): n random line-final tokens of one other candidate (chosen uniformly); `m` may win in <= 10%.
 - negative (an own line-end sign): n random line-final tokens drawn from all candidates but `m`, in proportion; `m` may win in
   <= 20%.
Rule, fixed before running, per transcription on the pooled cell: controls must pass, else control-failed. "variant of m" if `m`
wins, support >= .80 and LL_m(g) >= the fit bar; "m-like but its own form" if `m` wins with support >= .80 and LL_m(g) < the fit
bar; "behaves like X" if X != m wins with support >= .80; else undecided. Verdict: the same reading in ZL and IT2a, else
undecided. A and B cells: read by the same rule where their own controls pass, else reported as not scorable.
Descriptive: per-feature winners; ZL `g` tokens split by what IT2a reads at the aligned spot (m or g); line-final share of `g`
and `m` by layout.
Usage: t421a_g_as_m.py REPO BIBLES WORK DL OUT.md"""
import collections, math, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402,F401
from t328_gap_junction import lines  # noqa: E402
from t419a_rare_glyphs import align  # noqa: E402

FILES = {"ZL": "voynich_20261028/data/ZL3b-n.txt", "IT": "voynich_20261028/data/IT2a-n.txt"}
SEED, NDRAW, NBOOT, MINX, MINCAT, ALPHA = 4211, 200, 1000, 40, 5, .5
FEATS = ("pen", "first", "len", "crowd")


def crowd(n): return "<=5" if n <= 5 else "6-7" if n <= 7 else "8-9" if n <= 9 else "10+"


def finals(L):
    """Line-final tokens: dict(lg, pg, j, k, final, feats, word)."""
    out, per = [], collections.defaultdict(int)
    for lg, pg, ws, gaps, st, en in L:
        j = per[pg]; per[pg] += 1; w = tuple(ws[-1]); k = len(ws) - 1
        f = dict(pen=w[-2] if len(w) > 1 else "#", first=w[0] if len(w) > 1 else "#", len=str(min(len(w), 6)), crowd=crowd(len(ws)))
        out.append(dict(lg=lg, pg=pg, j=j, k=k, final=w[-1], f=f, w=w))
    return out


class Models:
    def __init__(self, T, cands):
        self.c = {x: {f: collections.Counter() for f in FEATS} for x in cands}; self.n = collections.Counter()
        allpen = collections.Counter(t["f"]["pen"] for t in T if t["final"] in cands)
        self.pen_ok = {p for p, v in allpen.items() if v >= MINCAT}
        self.vals = {f: set() for f in FEATS}
        for t in T:
            if t["final"] in cands: self.add(t, 1)
        for t in T:
            for f in FEATS: self.vals[f].add(self.v(t, f))
        if "pen" in self.vals: self.vals["pen"].add("other")

    def v(self, t, f):
        x = t["f"][f]
        return x if f != "pen" or x in self.pen_ok else "other"

    def add(self, t, s):
        x = t["final"]; self.n[x] += s
        for f in FEATS: self.c[x][f][self.v(t, f)] += s

    def ll(self, t, x):
        return sum(math.log((self.c[x][f][self.v(t, f)] + ALPHA) / (self.n[x] + ALPHA * len(self.vals[f]))) for f in FEATS)

    def ll1(self, t, x, f):
        return math.log((self.c[x][f][self.v(t, f)] + ALPHA) / (self.n[x] + ALPHA * len(self.vals[f])))


def score(S, M, cands, f=None):
    """S: list of (layout, token); M: layout -> Models. Returns {X: mean LL}."""
    out = {}
    for x in cands:
        v = [(M[lg].ll(t, x) if f is None else M[lg].ll1(t, x, f)) for lg, t in S if x in M[lg].n]
        out[x] = statistics.mean(v) if v else -1e9
    return out


def winner(sc): return max(sc, key=sc.get)


def cands_of(T):
    """Candidates need >= MINX line-final tokens and twice the layout's g count, so a plant leaves a model behind."""
    by = collections.defaultdict(collections.Counter)
    for t in T: by[t["lg"]][t["final"]] += 1
    return {lg: [x for x, v in c.items() if v >= max(MINX, 2 * c["g"]) and x != "g"] for lg, c in by.items()}


def plant(T, M, cands, need, src, r):
    """need: layout -> n. src(lg) -> list of reference tokens to draw from. Removes planted tokens from their models, scores, restores."""
    S = []
    for lg, n in need.items():
        pool = src(lg)
        for t in r.sample(pool, min(n, len(pool))): S.append((lg, t))
    for lg, t in S: M[lg].add(t, -1)
    common = sorted(set.intersection(*[set(cands[lg]) for lg in need]))
    sc = score(S, M, common)
    for lg, t in S: M[lg].add(t, 1)
    return sc


def boot(S, M, cands, r):
    by = collections.defaultdict(list)
    for s in S: by[s[1]["pg"]].append(s)
    pages = list(by); wins = collections.Counter()
    for _ in range(NBOOT):
        B = [s for p in (r.choice(pages) for _ in pages) for s in by[p]]
        wins[winner(score(B, M, cands))] += 1
    return wins


def pct(v, q): v = sorted(v); return v[min(len(v) - 1, max(0, int(round(q * (len(v) - 1)))))]


def cell(T, layouts, r):
    """Run controls and the Voynich score for g tokens in the given layouts."""
    Tl = [t for t in T if t["lg"] in layouts]; C = cands_of(Tl)
    M = {lg: Models([t for t in Tl if t["lg"] == lg], C[lg]) for lg in layouts}
    common = sorted(set.intersection(*[set(C[lg]) for lg in layouts]))
    G = [(t["lg"], t) for t in Tl if t["final"] == "g"]; need = collections.Counter(lg for lg, _ in G)
    ref = {lg: collections.defaultdict(list) for lg in layouts}
    for t in Tl:
        if t["final"] in C[t["lg"]]: ref[t["lg"]][t["final"]].append(t)
    pos_w, pos_ll, spec_m, spec_rec, neg_m = 0, [], 0, 0, 0
    for _ in range(NDRAW):
        sc = plant(Tl, M, C, need, lambda lg: ref[lg]["m"], r); pos_w += winner(sc) == "m"; pos_ll.append(sc["m"])
        x = r.choice([c for c in common if c != "m"])
        sc = plant(Tl, M, C, need, lambda lg: ref[lg][x], r); spec_m += winner(sc) == "m"; spec_rec += winner(sc) == x
        sc = plant(Tl, M, C, need, lambda lg: [t for c in C[lg] if c != "m" for t in ref[lg][c]], r); neg_m += winner(sc) == "m"
    ctl = dict(pos=pos_w / NDRAW, bar=pct(pos_ll, .05), spec=spec_m / NDRAW, rec=spec_rec / NDRAW, neg=neg_m / NDRAW)
    ctl["ok"] = ctl["pos"] >= .8 and ctl["spec"] <= .1 and ctl["neg"] <= .2
    sc = score(G, M, common); w = winner(sc); sup = boot(G, M, common, r)[w] / NBOOT
    if sup >= .8 and w == "m": rd = "variant of m" if sc["m"] >= ctl["bar"] else "m-like but its own form"
    elif sup >= .8: rd = f"behaves like {w}"
    else: rd = "undecided"
    perf = {f: winner(score(G, M, common, f)) for f in FEATS}
    return dict(n=len(G), need=dict(need), ctl=ctl, sc=sc, w=w, sup=sup, rd=rd, perf=perf, M=M, common=common, G=G)


if __name__ == "__main__":
    repo, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[5]); r = random.Random(SEED)
    LS = {k: lines(repo / f) for k, f in FILES.items()}; TS = {k: finals(L) for k, L in LS.items()}
    md = ["## T421a: is `g` a variant of the line-end `m`?\n",
          f"Line-final words only. Features: glyph before the closer, first glyph, length, line word count; naive Bayes per final glyph (candidates with >= {MINX} line-final tokens per layout). "
          f"LL = mean log-likelihood of `g`'s line-final words under each candidate's model. Support = share of {NBOOT} page bootstraps won. Controls: {NDRAW} draws at the cell's own `g` count.\n",
          "### Controls", "", "| Transcription | Cell | n | m plant: m wins | Fit bar (m plant LL 5th pct) | Other source: m wins (true source named) | Own sign (mix without m): m wins | Pass |",
          "|---|---|---:|---:|---:|---:|---:|---|"]
    vrows, R = [], {}
    for k, T in TS.items():
        for name, lay in (("A+B", ("A", "B")), ("A", ("A",)), ("B", ("B",))):
            c = cell(T, lay, r); R[(k, name)] = c; ct = c["ctl"]
            md.append(f"| {k} | {name} | {c['n']} | {ct['pos']:.2f} | {ct['bar']:.2f} | {ct['spec']:.2f} ({ct['rec']:.2f}) | {ct['neg']:.2f} | {'pass' if ct['ok'] else 'FAIL'} |")
            top = sorted(c["sc"].items(), key=lambda kv: -kv[1])[:4]
            vrows.append(f"| {k} | {name} | {c['n']} | " + ", ".join(f"`{x}` {v:.2f}" for x, v in top) + f" | {c['sc']['m']:.2f} | `{c['w']}` ({c['sup']:.2f}) | "
                         + ", ".join(f"{f} `{x}`" for f, x in c["perf"].items()) + f" | {c['rd'] if ct['ok'] else 'not scored (control failed)'} |")
            print(k, name, c["rd"], ct, file=sys.stderr, flush=True)
    md += ["", "### Voynich", "", "| Transcription | Cell | `g` line-final tokens | Best candidates (LL) | LL_m | Winner (support) | Winner per feature alone | Reading |",
           "|---|---|---:|---|---:|---|---|---|"] + vrows
    # descriptive: ZL g split by IT2a's reading at the aligned spot
    al = align(LS["ZL"], LS["IT"]); c = R[("ZL", "A+B")]; sub = collections.defaultdict(list)
    for lg, t in c["G"]:
        wb = al.get((t["pg"], t["j"], t["k"]))
        key = "IT2a not aligned" if wb is None else f"IT2a ends in `{wb[-1]}`" if wb[-1] in ("m", "g") else "IT2a other"
        sub[key].append((lg, t))
    md += ["", "### Descriptive: ZL's line-final `g` split by IT2a's reading at the same spot (ZL A+B models)", "", "| Subset | Tokens | LL_m | Best candidates (LL) |", "|---|---:|---:|---|"]
    for key, S in sorted(sub.items()):
        sc = score(S, c["M"], c["common"]); top = sorted(sc.items(), key=lambda kv: -kv[1])[:3]
        md.append(f"| {key} | {len(S)} | {sc['m']:.2f} | " + ", ".join(f"`{x}` {v:.2f}" for x, v in top) + " |")
    md += ["", "### Descriptive: `g` and `m` by layout", "", "| Transcription | Layout | `g` tokens | `g` line-final | `m` tokens | `m` line-final | line-final `g` / `m` |", "|---|---|---:|---:|---:|---:|---:|"]
    for k, L in LS.items():
        for lg in "AB":
            ng = sum(w.count("g") for l in L if l[0] == lg for w in l[2]); nm = sum(w.count("m") for l in L if l[0] == lg for w in l[2])
            fg = sum(1 for t in TS[k] if t["lg"] == lg and t["final"] == "g"); fm = sum(1 for t in TS[k] if t["lg"] == lg and t["final"] == "m")
            md.append(f"| {k} | {lg} | {ng} | {fg} | {nm} | {fm} | {fg / max(fm, 1):.2f} |")
    md += ["", "### Descriptive: glyph before the closer in line-final words (share of each final glyph's tokens; added after the first run)", "",
           "| Transcription | Final | Tokens | Glyph before the closer (top 6) |", "|---|---|---:|---|"]
    for k, T in TS.items():
        for x in ("g", "m", "r", "y", "s", "l", "d"):
            c = collections.Counter(t["f"]["pen"] for t in T if t["final"] == x); n = sum(c.values())
            md.append(f"| {k} | `{x}` | {n} | " + ", ".join(f"`{p}` {v / n:.2f}" for p, v in c.most_common(6)) + " |")
    out = []
    for name in ("A+B", "A", "B"):
        a, b = R[("ZL", name)], R[("IT", name)]
        if not (a["ctl"]["ok"] and b["ctl"]["ok"]):
            out.append(f"{name}: control-failed" if name == "A+B" else f"{name}: not scorable (ZL {'pass' if a['ctl']['ok'] else 'fail'}, IT2a {'pass' if b['ctl']['ok'] else 'fail'})"); continue
        out.append(f"{name}: " + (a["rd"] if a["rd"] == b["rd"] else f"undecided (ZL {a['rd']}, IT2a {b['rd']})"))
    md.append("\nVerdict: " + "; ".join(out) + ".")
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
