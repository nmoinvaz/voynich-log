"""Scorecard of the established Voynich traits for any text laid out like the Voynich (T209).
Usage: scorecard.py REPO BIBLES WORK DL"""
import json, math, random, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
from anomaly_map import one_off, rep_score  # noqa: E402
from t130_133 import zl_lines  # noqa: E402
from t177_183 import drift  # noqa: E402
from t127_129_092 import adjacent  # noqa: E402

CORE = ["edge", "R", "reset", "wordmi", "near", "oneedit", "halves", "drift", "types"]
LAYOUT = ["linestart", "firstline", "shorten", "fill"]
LABEL = {"edge": "Edge MI excess", "R": "R (edge / within-word)", "reset": "Line reset (across / within)",
         "wordmi": "Word-pair MI excess", "near": "Near-repeat excess", "oneedit": "Types with a one-edit neighbor",
         "halves": "Halves MI / entropy", "drift": "Vocabulary drift (rho, p)", "types": "Types per 10k tokens",
         "linestart": "Line-start same first glyph (ratio)", "firstline": "First-line word gain (glyphs)",
         "shorten": "Line-final shortening", "fill": "Last-line fill"}
FLOOR = {"edge": .02, "R": .02, "reset": .15, "wordmi": .01, "near": .05, "oneedit": .03, "halves": .03, "types": 300,
         "linestart": .15, "firstline": .10, "shorten": .02, "fill": .08}

def structure(L):
    """Voynich language L as pages -> paragraphs -> lines -> words (glyph tuples)."""
    pages, last = [], None
    for lang, pg, ws, st, _ in zl_lines(vx.REPO):
        if lang != L: continue
        if pg != last: pages.append([]); last = pg
        if st or not pages[-1]: pages[-1].append([])
        pages[-1][-1].append([tuple(w) for w in ws])
    return pages

def words(T): return [w for pg in T for para in pg for ln in para for w in ln]
def page_words(T): return [[w for para in pg for ln in para for w in ln] for pg in T]
def page_lines(T): return [[ln for para in pg for ln in para] for pg in T]
def mean_len(ws): return sum(map(len, ws)) / len(ws)

def skeleton(T):
    """Per page, per paragraph: (token count, mean glyphs of its non-final lines)."""
    out = []
    for pg in T:
        sk = []
        for para in pg:
            body = para[:-1] if len(para) > 1 else para
            sk.append((sum(len(l) for l in para), sum(sum(map(len, l)) for l in body) / len(body)))
        out.append(sk)
    return out

def wrap_into(stream, skel, scale):
    """Cut a word stream into the skeleton's paragraphs and wrap each greedily at its width x scale."""
    T, i = [], 0
    for sk in skel:
        if i + sum(n for n, _ in sk) > len(stream): break
        pg = []
        for n, w in sk:
            lines, cur, cl = [], [], 0
            for x in stream[i:i + n]:
                if cur and cl + len(x) > w * scale: lines.append(cur); cur, cl = [], 0
                cur.append(x); cl += len(x)
            lines.append(cur); pg.append(lines); i += n
        T.append(pg)
    return T

def mi(pairs):
    n = len(pairs); a = Counter(x for x, _ in pairs); b = Counter(y for _, y in pairs); ab = Counter(pairs)
    return sum(c / n * math.log2(c * n / (a[x] * b[y])) for (x, y), c in ab.items())

def edge(T):
    P = page_words(T)
    def pairs(ps): return [(p[i][-1], p[i + 1][0]) for p in ps for i in range(len(p) - 1)]
    return mi(pairs(P)) - sum(mi(pairs(vx.shuffle_within(P, s))) for s in range(5)) / 5

def within(T): return mi([(x, y) for w in words(T) for x, y in zip(w, w[1:])])

def reset(T, rnd):
    wi = [(a[-1], b[0]) for pg in T for para in pg for ln in para for a, b in zip(ln, ln[1:])]
    ac = [(x[-1][-1], y[0][0]) for pg in T for para in pg for x, y in zip(para, para[1:]) if x and y]
    n = min(len(wi), len(ac))
    ea = sum(mx.pair_excess(rnd.sample(ac, n)) for _ in range(20)) / 20; ew = sum(mx.pair_excess(rnd.sample(wi, n)) for _ in range(20)) / 20
    return ea / ew

def word_mi(T, rnd, n=4000):
    wi = [(a, b) for pg in T for para in pg for ln in para for a, b in zip(ln, ln[1:])]; n = min(n, len(wi))
    return sum(mx.pair_excess(rnd.sample(wi, n)) for _ in range(10)) / 10

def rep_share(pages):
    hit = tot = 0
    for pg in pages:
        for ln in pg:
            for i in range(len(ln)): hit += rep_score(ln, i) > 0; tot += 1
    return hit / tot

def shuffled(pages, rnd):
    out = []
    for pg in pages:
        flat = [w for ln in pg for w in ln]; rnd.shuffle(flat); it = iter(flat); out.append([[next(it) for _ in ln] for ln in pg])
    return out

def near(T, rnd):
    P = page_lines(T); o = rep_share(P); s = sum(rep_share(shuffled(P, rnd)) for _ in range(20)) / 20
    return o / s - 1

def neighbor_index(types):
    idx = defaultdict(set)
    for u in types:
        idx[u].add(u)
        for i in range(len(u)): idx[u[:i] + u[i + 1:]].add(u)
    def nbrs(t):
        c = set(idx.get(t, ()))
        for i in range(len(t)): c |= idx.get(t[:i] + t[i + 1:], set())
        return {u for u in c if u != t and one_off(t, u)}
    return nbrs

def oneedit(T):
    c = Counter(words(T)[:10000]); nb = neighbor_index(list(c)); ts = [w for w, v in c.items() if v >= 2]
    return sum(bool(nb(w)) for w in ts) / len(ts)

def halves(T):
    pr = [(w[:len(w) // 2], w[len(w) // 2:]) for w in words(T) if len(w) >= 4]
    def H(xs):
        c = Counter(xs); n = len(xs); return -sum(v / n * math.log2(v / n) for v in c.values())
    return mx.pair_excess(pr) / min(H([a for a, _ in pr]), H([b for _, b in pr]))

def linestart(T):
    PL = [ls for ls in page_lines(T) if len(ls) >= 4]
    return adjacent(PL, lambda a, b: a[0][0] == b[0][0])[2]

def firstline(T):
    P = [p for pg in T for p in pg if len(p) >= 2]
    a = [len(w) for p in P for w in p[0][1:]]; b = [len(w) for p in P for ln in p[1:] for w in ln[1:]]
    return mean_len_l(a) - mean_len_l(b)

def mean_len_l(xs): return sum(xs) / len(xs)

def shorten(T):
    ls = [ln for pg in T for para in pg for ln in para[:-1] if len(ln) >= 3]
    f = [len(l[-1]) for l in ls]; m = [len(w) for l in ls for w in l[1:-1]]
    return 1 - mean_len_l(f) / mean_len_l(m)

def fill(T):
    P = [p for pg in T for p in pg if len(p) >= 3]; L = lambda ln: sum(map(len, ln))
    o = [L(ln) for p in P for ln in p[:-1]]
    return mean_len_l([L(p[-1]) for p in P]) / mean_len_l(o)

def traits(T, seed=1, layout=True):
    rnd = random.Random(seed); e = edge(T)
    r = {"edge": e, "R": e / within(T), "reset": reset(T, rnd), "wordmi": word_mi(T, rnd), "near": near(T, rnd),
         "oneedit": oneedit(T), "halves": halves(T), "drift": drift(equal_pages(T)),
         "types": len(set(words(T)[:10000])) * 10000 / min(10000, len(words(T)))}
    if layout: r.update(linestart=linestart(T), firstline=firstline(T), shorten=shorten(T), fill=fill(T))
    return r

def equal_pages(T, n=80, seed=5):
    """Pages of >= n words, each cut to a random n words, so page size can't drive JS."""
    rnd = random.Random(seed); return [rnd.sample(p, n) for p in page_words(T) if len(p) >= n]

def drifts(v): return v[0] >= .1 and v[1] < .01

def match(k, v, t):
    if k == "drift": return drifts(v) == drifts(t)
    return abs(v - t) <= max(.25 * abs(t), FLOOR[k])

def fmt(k, v):
    if k == "drift": return f"{v[0]:+.2f}, p {v[1]:.3f}"
    if k in ("near", "oneedit", "shorten"): return f"{v:+.1%}" if k != "oneedit" else f"{v:.1%}"
    if k == "types": return f"{v:,.0f}"
    if k in ("reset", "linestart", "fill", "R"): return f"{v:.2f}"
    return f"{v:+.3f}"

def table(cols, target, keys=CORE + LAYOUT):
    """cols: [(name, traits)]; target: traits to match against."""
    out = ["| Trait | " + " | ".join(n for n, _ in cols) + " |", "|---|" + "---:|" * len(cols)]
    for k in keys:
        cells = []
        for _, r in cols:
            if k not in r: cells.append("-"); continue
            cells.append(fmt(k, r[k]) + ("" if r is target else (" ✓" if match(k, r[k], target[k]) else " ✗")))
        out.append(f"| {LABEL[k]}{' (layout)' if k in LAYOUT else ''} | " + " | ".join(cells) + " |")
    miss = [sum(not match(k, r[k], target[k]) for k in CORE if k in r) for _, r in cols]
    out.append("| Core traits missed | " + " | ".join("-" if r is target else str(m) for (_, r), m in zip(cols, miss)) + " |")
    return "\n".join(out)

def control_streams(repo):
    tm = [tuple(vx.glyphs(w)) for w in vx.timm()]
    nb = [tuple(vx.glyphs(w)) for l in open(repo / "voynich_20261028/controls/generated/naibbe_ciphertext.txt") for w in l.split()]
    la = [tuple(w) for w in vx.bible("Latin")]; it = [tuple(w) for w in vx.bible("Italian")]
    return {"A": {"Latin": la, "Italian": it, "Timm": tm, "Naibbe": nb},
            "B": {"Latin": la[30000:], "Italian": it[30000:], "Timm": tm, "Naibbe": nb}}

CHECK = {"edge": ((.118, .226), .005), "R": ((.08, .14), .005), "near": ((.25, .30), .03), "oneedit": ((.999, .997), .002),
         "halves": ((.189, .259), .01), "firstline": ((.27, .38), .03), "shorten": ((-.031, .069), .01), "fill": ((.66, .63), .02)}

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, work = Path(sys.argv[1]), Path(sys.argv[3])
    V = {L: structure(L) for L in "AB"}; tv = {L: traits(V[L]) for L in "AB"}
    print("## T209: scorecard check against earlier results\n\n| Trait | Earlier A / B | Scorecard A / B | Within tolerance |\n|---|---|---|---|")
    ok = True
    for k, ((a, b), tol) in CHECK.items():
        good = abs(tv["A"][k] - a) <= tol + 1e-9 and abs(tv["B"][k] - b) <= tol + 1e-9; ok &= good
        print(f"| {LABEL[k]} | {fmt(k, a)} / {fmt(k, b)} | {fmt(k, tv['A'][k])} / {fmt(k, tv['B'][k])} | {'yes' if good else 'NO'} |")
    print(f"\nAll checks pass: {ok}\n")
    S = control_streams(repo)
    for L in "AB":
        sk = skeleton(V[L]); vm = mean_len(words(V[L])); cols = [(f"Voynich {L}", tv[L])]
        for name, s in S[L].items():
            T = wrap_into(s, sk, mean_len(s[:20000]) / vm)
            cols.append((f"{name} ({len(words(T)):,})", traits(T)))
        print(f"## T209: scorecard, {L} layout (✓ = within the band around Voynich {L})\n\n" + table(cols, tv[L]) + "\n")
    import re
    from anomaly_map import headers
    H = headers(repo); byp = {}
    for lang, pg, ws, _, _ in zl_lines(repo):
        if lang == "A" and H[pg].get("I") == "H": byp.setdefault(pg, []).extend(tuple(w) for w in ws)
    herb = sorted([p for p in byp if len(byp[p]) >= 80], key=lambda p: (int(re.match(r"f(\d+)", p)[1]), p))
    r0 = drift([byp[p] for p in herb]); rr = random.Random(5); r1 = drift([rr.sample(byp[p], 80) for p in herb])
    print(f"## T183 recheck with equal page sizes\n\n| Herbal A pages | As run in T183 | Each page cut to 80 words |\n|---:|---|---|\n| {len(herb)} | {fmt('drift', r0)} | {fmt('drift', r1)} |\n")
    json.dump({L: {k: v for k, v in tv[L].items()} for L in "AB"}, open(work.parent / "results/scorecard_targets.json", "w"), indent=1)
