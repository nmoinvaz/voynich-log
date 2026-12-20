"""Null screen: T331 model text without nulls and with nulls written on the fly (next word fitted to the null).
Usage: nulls_gen.py REPO BIBLES WORK DL LAYOUT RATE   writes results/nulls/t331_{LAYOUT}.json"""
import collections, json, math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import t331_edge_chained as M  # noqa: E402
from t331_edge_chained import L250, CARDS, ORDER, Naibbe, table_opts, one_edit, edge_ratio, margin_ratio, structure, skeleton, mean_len, words  # noqa: E402

SEED = int(sys.argv[7]) if len(sys.argv) > 7 else 7


def generate_nulls(N, toks, sk, scale, ratio, Mr, beta, gamma, sigma, seed, nulls, rate, mu=0, copy=False, delta=1, lam=1, phi=1):
    """T331 generate; before each content word that is not first in its line, with probability rate/(1-rate) a null from the list is
    written unfitted, and the content word is then fitted to the null's last glyph."""
    rnd = random.Random(seed); nr = random.Random(seed + 1); p = rate / (1 - rate)
    out, i, used, cache = [], 0, [], {}; total = min(sum(n for pg in sk for n, _ in pg), len(toks))

    def choose(tok, cur, c, first_line, prev_open, room):
        if tok not in cache: cache[tok] = table_opts(N, tok)
        opts, ws = cache[tok], []
        for w, ts in opts:
            v = 1.0
            for t in ts: v *= CARDS[ORDER[t]] * math.exp(-(t - c) ** 2 / (2 * sigma ** 2))
            if cur:
                if not (copy and w == cur[-1]): v *= ratio(cur[-1][-1], w[0]) ** beta
                if gamma and any(one_edit(w, q) for q in cur[-3:]): v *= 1 + gamma
                if len(w) > room: v *= phi
            elif prev_open is not None: v *= Mr(prev_open, w[0]) ** mu if mu else (delta if w[0] == prev_open else 1)
            if first_line: v *= lam ** len(w)
            ws.append(v)
        return rnd.choices(opts, ws)[0][0]

    for pg_sk in sk:
        if i + sum(n for n, _ in pg_sk) > len(toks): break
        pg, prev_open = [], None
        for n, wd in pg_sk:
            lines, cur, cl = [], [], 0; width = wd * scale
            for tok in toks[i:i + n]:
                if cur and nulls and nr.random() < p:
                    z = nr.choice(nulls); cur.append(z); cl += len(z)
                c = 5 * len(used) / total; y = choose(tok, cur, c, not lines, prev_open if not cur else None, width - cl)
                if cur and cl + len(y) > width:
                    while cur and cur[-1] in nulls and len(cur) > 1: cl -= len(cur.pop())
                    lines.append(cur); prev_open = cur[0][0]; cur, cl = [], 0; y = choose(tok, cur, c, False, prev_open, width)
                cur.append(y); cl += len(y); used.append(tok)
            lines.append(cur); prev_open = cur[0][0] if cur else prev_open; pg.append(lines); i += n
        out.append(pg)
    return out, used


def pick_nulls(V, avoid, seed=4242):
    c = collections.Counter(w for pg in V for p in pg for l in p for w in l)
    pool = sorted(w for w, k in c.items() if 5 <= k <= 15 and 4 <= len(w) <= 6 and avoid.get(w, 0) <= 3)
    return random.Random(seed).sample(pool, 4)


if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, bib, dl, Lg, rate = Path(sys.argv[1]).resolve(), Path(sys.argv[2]), Path(sys.argv[4]), sys.argv[5], float(sys.argv[6])
    rd = Path(sys.argv[3]).parent / "results"
    V = structure(Lg); sk = skeleton(V); ratio = edge_ratio(V); Mr = margin_ratio(V); N = Naibbe(repo / "voynich_20261028/controls/references/naibbe_tables.csv")
    cfg = json.loads((rd / "t241/German__W.json").read_text())["layouts"][Lg]; Bt, G, Sg = cfg["beta"], cfg["gamma"], cfg["sigma"]
    hab = dict(lam=1.15 if Lg == "A" else 1.3, phi=1 if Lg == "A" else .05)
    toks = L250.setup(N, V, "German", bib, dl, Lg)
    T0, _ = L250.generate(N, toks, sk, 1.0, ratio, 0, 0, 3, 1); sc = mean_len([w for pg in T0 for p in pg for l in p for w in l]) / mean_len(words(V))
    kw = dict(hab, mu=1, copy=True)
    base, _ = M.generate(N, toks, sk, sc, ratio, Mr, Bt, G, Sg, SEED, **kw); bp = M.as_paras(base)
    seen = collections.Counter(w for p in bp for l in p["lines"] for w in l)
    nulls = pick_nulls(V, seen); ns = ["".join(w) for w in nulls]
    withn, _ = generate_nulls(N, toks, sk, sc, ratio, Mr, Bt, G, Sg, SEED, ns, rate, **kw); wp = M.as_paras(withn)
    js = lambda P: [dict(page=p["page"], sec=p["sec"], lines=[[list(w) for w in l] for l in p["lines"]]) for p in P]
    out = dict(layout=Lg, seed=SEED, rate=rate, nulls=[list(w) for w in nulls], base=js(bp), with_nulls=js(wp))
    (rd / "nulls" / (f"t331_{Lg}.json" if SEED == 7 else f"t331_{Lg}_s{SEED}.json")).write_text(json.dumps(out))
    nn = sum(tuple(w) in set(nulls) for p in wp for l in p["lines"] for w in l); nt = sum(len(l) for p in wp for l in p["lines"])
    print(f"{Lg}: base tokens {sum(len(l) for p in bp for l in p['lines'])}, with nulls {nt}, null tokens {nn} ({nn / nt:.3f}), nulls {ns}")
