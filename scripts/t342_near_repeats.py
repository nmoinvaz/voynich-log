"""T342: where do near-repeats come from? A scribe copying a recent word and adapting it to its new neighbors changes an end glyph;
spellings that are merely similar across the vocabulary differ anywhere. Local near-repeats (one edit from one of the previous three
words in the paragraph) are compared with one-edit pairs drawn at random from the same text's vocabulary (frequency-weighted).
Usage: t342_near_repeats.py REPO BIBLES WORK DL OUT.md"""
import collections, json, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import t331_edge_chained as C  # noqa: E402
from t231_naibbe_hybrid import one_edit  # noqa: E402

T = C.T
WINDOW, NBOOT, SEED, PLANT, MARGIN = 3, 2000, 342, .03, 10.0


def where(a, b):
    """Edit position of a one-edit pair: first, last or inside."""
    if len(a) > len(b): a, b = b, a
    if len(a) == len(b):
        k = next(i for i in range(len(a)) if a[i] != b[i])
        return "first" if k == 0 else "last" if k == len(a) - 1 else "inside"
    return "first" if b[1:] == a else "last" if b[:-1] == a else "inside"


def local(paras):
    out = []
    for p in paras:
        ws = [tuple(w) for l in p["lines"] for w in l]
        for i, w in enumerate(ws):
            for j in range(max(0, i - WINDOW), i):
                if ws[j] != w and len(w) >= 2 and len(ws[j]) >= 2 and one_edit(ws[j], w): out.append(where(ws[j], w)); break
    return out


def background(paras):
    """Share of edit positions among all one-edit type pairs, weighted by the product of token counts."""
    f = collections.Counter(tuple(w) for p in paras for l in p["lines"] for w in l if len(w) >= 2); idx = collections.defaultdict(set)
    for w in f:
        idx[("w", w)].add(w)
        for k in range(len(w)): idx[("d", k, w[:k] + w[k + 1:])].add(w); idx[("x", w[:k] + w[k + 1:])].add(w)
    seen, acc = set(), collections.Counter()
    for w in f:
        cands = set(idx[("x", w)])
        for k in range(len(w)): cands |= idx[("d", k, w[:k] + w[k + 1:])] | idx[("w", w[:k] + w[k + 1:])]
        for v in cands:
            if v != w and (v, w) not in seen and one_edit(v, w): seen.add((w, v)); acc[where(v, w)] += f[v] * f[w]
    n = sum(acc.values()); return {k: acc[k] / n for k in ("first", "last", "inside")}


def score(paras, r):
    L = local(paras); bg = background(paras); end = lambda xs: 100 * sum(x != "inside" for x in xs) / max(len(xs), 1)
    d = end(L) - 100 * (bg["first"] + bg["last"]); boot = []
    for _ in range(NBOOT): boot.append(end([r.choice(L) for _ in L]) - 100 * (bg["first"] + bg["last"]))
    boot.sort(); c = collections.Counter(L)
    return dict(n=len(L), first=100 * c["first"] / max(len(L), 1), last=100 * c["last"] / max(len(L), 1), bg_end=100 * (bg["first"] + bg["last"]),
                diff=d, lo=boot[int(.025 * NBOOT)], hi=boot[int(.975 * NBOOT)])


def plant(paras, rate, r):
    """Copier: before a share of words, insert a copy of one of the previous three words with its first or last glyph replaced."""
    glyphs = sorted({g for p in paras for l in p["lines"] for w in l for g in w}); out = []
    for p in paras:
        lines, hist = [], []
        for l in p["lines"]:
            nl = []
            for w in l:
                if hist and r.random() < rate:
                    s = list(r.choice(hist[-WINDOW:]))
                    if len(s) >= 2:
                        k = 0 if r.random() < .5 else len(s) - 1; s[k] = r.choice([g for g in glyphs if g != s[k]]); nl.append(tuple(s)); hist.append(tuple(s))
                nl.append(tuple(w)); hist.append(tuple(w))
            lines.append(nl)
        out.append(dict(p, lines=lines))
    return out


def row(name, s):
    return f"| {name} | {s['n']} | {s['first']:.1f} | {s['last']:.1f} | {s['bg_end']:.1f} | {s['diff']:+.1f} ({s['lo']:+.1f} to {s['hi']:+.1f}) |"


if __name__ == "__main__":
    repo, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[5]); rd = Path(sys.argv[3]).parent / "results"
    mx.setup(sys.argv[1], sys.argv[4]); hdr = T.headers(repo); rows = T.zl_lines(repo); r = random.Random(SEED)
    load = lambda lg, f: [dict(p, lines=[[tuple(w) for w in l] for l in p["lines"]]) for p in json.loads((rd / f"nulls/t331_{lg}{f}.json").read_text())["base"]]
    M7 = load("A", "") + load("B", ""); negs = {"T331 seeds 8": load("A", "_s8") + load("B", "_s8"), "T331 seeds 9": load("A", "_s9") + load("B", "_s9")}
    pos = score(plant(M7, PLANT, random.Random(SEED + 1)), r); neg = {k: score(v, r) for k, v in negs.items()}
    ctl_pos = pos["diff"] >= MARGIN and pos["lo"] > 0; ctl_neg = all(s["diff"] < MARGIN for s in neg.values()); ctl = ctl_pos and ctl_neg
    V = {lg: T.build(rows, lg, hdr) for lg in "AB"}; V["A+B"] = V["A"] + V["B"]; vs = {k: score(v, r) for k, v in V.items()}
    s = vs["A+B"]
    if not ctl: verdict = "control-failed"
    elif s["diff"] >= MARGIN and s["lo"] > 0: verdict = "supported: local near-repeats change an end glyph more often than one-edit pairs at large (copy and adapt)"
    elif s["hi"] < MARGIN: verdict = "refuted: local near-repeats are no more end-edited than one-edit pairs at large"
    else: verdict = "undecided"
    md = ["## T342: where near-repeats differ (ZL)\n",
          f"Local near-repeat: a word one edit from one of the previous {WINDOW} words in its paragraph (both at least 2 glyphs). Background: all one-edit "
          f"type pairs of the same text, weighted by the product of their token counts. Difference = local end-edit share minus background, "
          f"in points, with a {NBOOT}-resample bootstrap 95% interval over local pairs.\n",
          "| Text | Local near-repeats | Edit at first glyph, % | Edit at last glyph, % | Background end-edit share, % | Difference (95% interval) |",
          "|---|---:|---:|---:|---:|---|"]
    md += [row(f"Voynich {k}", v) for k, v in vs.items()]
    md += [row(f"Positive: T331 seeds 7 (A+B) with a planted copier at {PLANT:.0%}", pos)] + [row(f"Negative: {k} (A+B)", v) for k, v in neg.items()]
    md += [f"\n- Positive control (difference >= {MARGIN:.0f} points, interval above 0): {'pass' if ctl_pos else 'FAIL'}.",
           f"- Negative controls (difference < {MARGIN:.0f} points in both): {'pass' if ctl_neg else 'FAIL'}.", f"- Verdict (A+B): {verdict}\n"]
    outp.write_text("\n".join(md)); print("\n".join(md))
