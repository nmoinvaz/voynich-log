"""T217 junction or syntax, T218 stem-pair links, T215 model 4 (junction stems with stem families, per-language tuning).
Usage: t215_217_218.py REPO BIBLES WORK DL [skip215]"""
import random, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
from anomaly_map import one_off  # noqa: E402
from scorecard import CORE, structure, skeleton, wrap_into, words, mean_len, mi, traits, table, match, edge, near, neighbor_index, fmt, LABEL  # noqa: E402
from codebook_models import chain_words, edge_ratio  # noqa: E402
from t213_model3 import Junction  # noqa: E402
from t153_odd import dioscorides  # noqa: E402

def pairs_in_lines(T): return [(a, b) for pg in T for para in pg for ln in para for a, b in zip(ln, ln[1:])]

def prevword(T, reps=500, mins=10, seed=4):
    cells = defaultdict(list)
    for a, b in pairs_in_lines(T):
        if len(b) >= 2: cells[(b[1:], a[-1])].append((a, b[0]))
    keep = {c: v for c, v in cells.items() if len(v) >= mins and len({g for _, g in v}) >= 2}
    n = sum(len(v) for v in keep.values())
    def score(K): return sum(len(v) / n * mi(v) for v in K.values())
    real = score(keep); rnd = random.Random(seed); null = []
    for _ in range(reps):
        null.append(score({c: list(zip([a for a, _ in v], rnd.sample([g for _, g in v], len(v)))) for c, v in keep.items()}))
    m = sum(null) / reps; return real - m, (1 + sum(x >= real for x in null)) / (reps + 1), len(keep), n

def stem_links(T, seed=2, n=4000, draws=10):
    wi = pairs_in_lines(T); n = min(n, len(wi)); rnd = random.Random(seed); W = F = Ls = 0
    first = lambda w: w[1:] if len(w) >= 2 else w; last = lambda w: w[:-1] if len(w) >= 2 else w
    for _ in range(draws):
        s = rnd.sample(wi, n); W += mx.pair_excess(s); F += mx.pair_excess([(first(a), first(b)) for a, b in s]); Ls += mx.pair_excess([(last(a), last(b)) for a, b in s])
    return W / draws, F / draws, Ls / draws

class Model4:
    def __init__(self, V, pt, k, seed=1):
        rnd = random.Random(seed); toks = words(V); vc = Counter(toks); self.sk = skeleton(V)
        self.n = sum(m for s in self.sk for m, _ in s); self.pt = pt[:self.n]
        stems, self.pre = Counter(), defaultdict(Counter)
        for w, c in vc.items(): stems[w[1:]] += c; self.pre[w[1:]][w[0]] += c
        self.start = defaultdict(Counter)
        for w in toks: self.start[w[1] if len(w) > 1 else "$"][w[0]] += 1
        nb = neighbor_index(list(stems)); done, fams = set(), []
        for s, f in stems.most_common():
            if s in done: continue
            g = [s]; done.add(s)
            if k > 1:
                for u in sorted(nb(s), key=lambda u: (-stems[u], u)):
                    if len(g) >= k: break
                    if u not in done and stems[u] <= f: g.append(u); done.add(u)
            fams.append(g)
        fams.sort(key=lambda g: -sum(stems[x] for x in g))
        lat = [w for w, _ in Counter(self.pt).most_common()]; extra, seen = [], set(stems)
        while len(fams) + len(extra) < len(lat):
            for w in chain_words(list(vc), len(lat) - len(fams) - len(extra), set(vc), rnd):
                if w[1:] not in seen: seen.add(w[1:]); extra.append([w[1:]])
        self.code = {}
        for x, g in zip(lat, fams + extra):
            cands = []
            for s in g:
                c = self.pre.get(s) or self.start.get(s[0] if s else "$") or self.start["$"]
                cands += [((gl,) + s, b) for gl, b in c.items()]
            self.code[x] = cands
        self.ratio = edge_ratio(V)

    def generate(self, beta, gamma, seq=None, seed=7):
        rnd = random.Random(seed); seq = seq or self.pt; T, i = [], 0
        def choose(cands, cur):
            prev = cur[-1] if cur else None; recent = cur[-3:]; ws = []
            for wd, b in cands:
                w = b
                if prev is not None and beta: w *= self.ratio(prev[-1], wd[0]) ** beta
                if gamma and any(wd == r or one_off(wd, r) for r in recent): w *= 1 + gamma
                ws.append(w)
            return rnd.choices(cands, ws)[0][0]
        for sk in self.sk:
            pg = []
            for n, w in sk:
                lines, cur, cl = [], [], 0
                for x in seq[i:i + n]:
                    c = self.code[x]; y = choose(c, cur)
                    if cur and cl + len(y) > w: lines.append(cur); cur, cl = [], 0; y = choose(c, cur)
                    cur.append(y); cl += len(y)
                lines.append(cur); pg.append(lines); i += n
            T.append(pg)
        return T

def quick(T, t):
    e = edge(T); rnd = random.Random(1)
    from scorecard import rep_share, shuffled, page_lines
    P = page_lines(T); o = rep_share(P); s = sum(rep_share(shuffled(P, rnd)) for _ in range(10)) / 10; nr = o / s - 1
    return e, nr, abs(e - t["edge"]) / abs(t["edge"]) + abs(nr - t["near"]) / abs(t["near"])

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); dl = Path(sys.argv[4]); V = {L: structure(L) for L in "AB"}
    la = [tuple(w) for w in vx.bible("Latin")]; latB = wrap_into(la, skeleton(V["B"]), mean_len(la[:20000]) / mean_len(words(V["B"])))
    j3 = Junction(V["B"], "B"); m3 = j3.generate(2, 9); tw = j3.generate(2, 9, seq=j3.iid())
    print("## T217: junction or syntax? (does the previous word matter beyond its last glyph)\n\n| Text | Tokens in cells | Cells | Excess (bits) | p | Share of Latin's |\n|---|---:|---:|---:|---:|---:|")
    rows = [("Latin, B layout (syntax control)", latB), ("Model 3, B layout (junction control)", m3), ("Voynich A", V["A"]), ("Voynich B", V["B"])]
    res = {}
    for name, T in rows: res[name] = prevword(T)
    lx = res[rows[0][0]][0]
    for name, _ in rows:
        ex, p, nc, n = res[name]; print(f"| {name} | {n:,} | {nc} | {ex:+.4f} | {p:.3f} | {ex / lx:.0%} |")
    print("\n## T218: do stems carry the word-to-word links?\n\n| Text | Word pairs | Stem pairs (first glyph off) | Ratio | Last glyph off | Ratio |\n|---|---:|---:|---:|---:|---:|")
    tmA = wrap_into([tuple(vx.glyphs(w)) for w in vx.timm()], skeleton(V["A"]), 1.0)
    for name, T in [("Latin, first letter off (reference)", latB), ("Model 3 (positive control)", m3), ("Model 3, no plaintext (negative control)", tw),
                    ("Timm generator", tmA), ("Voynich A", V["A"]), ("Voynich B", V["B"])]:
        w, f, l = stem_links(T); print(f"| {name} | {w:+.3f} | {f:+.3f} | {f / w:.2f} | {l:+.3f} | {l / w:.2f} |")
    print()
    if len(sys.argv) > 5: sys.exit()
    tv = {L: traits(V[L]) for L in "AB"}
    dio = dioscorides(dl); dw = [w for c in dio for w in c]
    PT = {"Latin Bible": {"A": vx.bible("Latin"), "B": vx.bible("Latin")[30000:]},
          "Italian Bible": {"A": vx.bible("Italian"), "B": vx.bible("Italian")[30000:]},
          "Dioscorides (Greek)": {"A": dw, "B": dw[60000:]}}
    print("## T215: model 4 tuning (edge and near repeats only)\n\n| Plaintext | k | Layout | beta | gamma | Edge | Near repeats |\n|---|---:|---|---:|---:|---:|---:|")
    final = {}
    for pname, pts in PT.items():
        for k in (1, 3):
            for L in "AB":
                M = Model4(V[L], pts[L], k); best = None
                for beta in (1, 1.5, 2, 2.5, 3, 4):
                    for gamma in (0, 3, 9, 27):
                        e, nr, d = quick(M.generate(beta, gamma), tv[L])
                        if best is None or d < best[0]: best = (d, beta, gamma, e, nr)
                d, beta, gamma, e, nr = best; print(f"| {pname} | {k} | {L} | {beta} | {gamma} | {e:+.3f} | {nr:+.1%} |", flush=True)
                final[(pname, k, L)] = traits(M.generate(beta, gamma))
    TEST = [c for c in CORE if c not in ("edge", "near")]
    for L in "AB":
        cols = [(f"Voynich {L}", tv[L])] + [(f"{p.split(' ')[0]} k={k}", final[(p, k, L)]) for p in PT for k in (1, 3)]
        print(f"\n## T215: model 4, layout {L}\n\n" + table(cols, tv[L]))
    print("\n## T215: untuned core traits missed (of 7)\n\n| Plaintext | k | A | B | Matches all 7 in both |\n|---|---:|---:|---:|---|")
    for p in PT:
        for k in (1, 3):
            mA = [t for t in TEST if not match(t, final[(p, k, "A")][t], tv["A"][t])]; mB = [t for t in TEST if not match(t, final[(p, k, "B")][t], tv["B"][t])]
            print(f"| {p} | {k} | {len(mA)} ({', '.join(mA) or '-'}) | {len(mB)} ({', '.join(mB) or '-'}) | {'yes' if not mA and not mB else 'no'} |")
