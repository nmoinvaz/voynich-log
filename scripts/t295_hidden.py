"""T295: are line-initial, paragraph-initial and gallows-marked words less copied than plain mid-line words?
Usage: t295_hidden.py REPO BIBLES WORK DL"""
import random, sys
from collections import Counter, defaultdict, deque
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
from t276_topic_code import code  # noqa: E402
from t295_common import voynich_pages, Scribe, to_pages  # noqa: E402

K, FAR, DRAWS = 60, 500, 3
GALLOWS = {"k", "t", "p", "f"}
GROUPS = ("line-initial", "paragraph-initial", "gallows-marked")

def neighbors(types):
    keys = defaultdict(set)
    for w in types:
        keys[w].add(w)
        for i in range(len(w)): keys[w[:i] + w[i + 1:]].add(w)
    out = {}
    for w in types:
        cand = set(keys[w])
        for i in range(len(w)): cand |= keys[w[:i] + w[i + 1:]]
        out[w] = {c for c in cand if c != w and one_edit(c, w)}
    return out

def one_edit(a, b):
    if abs(len(a) - len(b)) > 1: return False
    if len(a) == len(b): return sum(x != y for x, y in zip(a, b)) == 1
    s, l = (a, b) if len(a) < len(b) else (b, a)
    return any(l[:i] + l[i + 1:] == s for i in range(len(l)))

def rows(pages, seed=7):
    stream, meta = [], []
    for pi, pg in enumerate(pages):
        for words, pstart in pg:
            for j, w in enumerate(words):
                g = ("paragraph-initial" if pstart else "line-initial") if j == 0 else "gallows-marked" if w[0] in GALLOWS else "plain"
                stream.append(w); meta.append((pi, g))
    nb = neighbors(set(stream)); rnd = random.Random(seed); win, cnt, out = deque(), Counter(), []
    for i, w in enumerate(stream):
        near = any(cnt[n] for n in nb[w])
        far = [j for j in (rnd.randrange(K, len(stream)) for _ in range(DRAWS * 4)) if abs(j - i) >= FAR][:DRAWS]
        ch = sum(bool(nb[w] & set(stream[j - K:j])) for j in far) / len(far) if far else 0.0
        pi, g = meta[i]; out.append((pi, g, len(w), near - ch))
        win.append(w); cnt[w] += 1
        if len(win) > K: cnt[win.popleft()] -= 1
    return out

def tables(rs):
    """per page: {(group, len): [sum, n]}"""
    t = defaultdict(lambda: defaultdict(lambda: [0.0, 0]))
    for pi, g, ln, e in rs: c = t[pi][(g, ln)]; c[0] += e; c[1] += 1
    return t

def delta(tab, pages, g):
    S = defaultdict(lambda: [0.0, 0])
    for p in pages:
        for k, (s, n) in tab[p].items(): S[k][0] += s; S[k][1] += n
    num = den = 0.0
    for (gg, ln), (s, n) in list(S.items()):
        ps, pn = S.get(("plain", ln), (0.0, 0))
        if gg != g or not n or not pn: continue
        num += n * (s / n - ps / pn); den += n
    return num / den if den else float("nan")

def boot(fn, units, reps=2000, seed=3):
    rnd = random.Random(seed); vs = sorted(fn(rnd.choices(units, k=len(units))) for _ in range(reps)); return fn(units), vs[int(.025 * reps)], vs[int(.975 * reps) - 1]

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1])
    V = {L: voynich_pages(repo, L) for L in "AB"}; vb = Counter(w for pg in V["B"] for ws, _ in pg for w in ws)
    vtypes = [w for w, _ in vb.most_common()]; rare = [w for w, n in vb.items() if n == 1]
    bible = [w.lower() for w in vx.bible("Latin")]; S = Scribe(repo)
    fil, pla = [], []
    for seed in (21, 22, 23):
        pages = to_pages(S.eva(seed)); slots = [(pi, li) for pi, pg in enumerate(pages) for li, (ws, ps) in enumerate(pg) if not ps and ws]
        cw = code(bible[:len(slots)], vtypes, rare, random.Random(9)); planted = [[(list(ws), ps) for ws, ps in pg] for pg in pages]
        for (pi, li), w in zip(slots, cw): planted[pi][li][0][0] = w
        fil.append(pages); pla.append([[(tuple(ws), ps) for ws, ps in pg] for pg in planted])
    flat = lambda runs: [pg for run in runs for pg in run]
    texts = {"Voynich B": V["B"], "Voynich A": V["A"], "FILLER (scribe, seeds 21-23)": flat(fil), "PLANTED (Latin at line starts)": flat(pla)}
    T = {}
    print("## T295: are marked words less copied? (excess of one-edit near-copies in the previous 60 words over chance; group minus plain mid-line words, length-matched)\n")
    print("| Text | Plain mid-line excess | " + " | ".join(f"{g} delta (95% CI)" for g in GROUPS) + " |\n|---|---:|" + "---|" * len(GROUPS))
    for name, pages in texts.items():
        rs = rows(pages); tab = tables(rs); T[name] = tab; units = list(tab)
        plain = sum(e for _, g, _, e in rs if g == "plain") / max(1, sum(g == "plain" for _, g, _, _ in rs)); cells = []
        for g in GROUPS:
            m, lo, hi = boot(lambda u: delta(tab, u, g), units); cells.append(f"{m:+.3f} ({lo:+.3f} to {hi:+.3f})")
        print(f"| {name} | {plain:+.3f} | " + " | ".join(cells) + " |", flush=True)
    tf, tp = T["FILLER (scribe, seeds 21-23)"], T["PLANTED (Latin at line starts)"]; units = list(tf)
    c = boot(lambda u: delta(tp, u, "line-initial") - delta(tf, u, "line-initial"), units)
    fm = delta(tf, units, "line-initial"); tv = T["Voynich B"]; vu = list(tv)
    v = boot(lambda u: delta(tv, u, "line-initial") - fm, vu)
    ok = c[2] < 0
    print(f"\n- Control (PLANTED - FILLER line-initial delta {c[0]:+.3f}, CI {c[1]:+.3f} to {c[2]:+.3f}, must lie below 0): {'PASS' if ok else 'FAIL'}")
    print(f"- Voynich B line-initial delta - FILLER: {v[0]:+.3f} ({v[1]:+.3f} to {v[2]:+.3f}) -> " + (("supported" if v[2] < 0 else "not supported") if ok else "no verdict"))
