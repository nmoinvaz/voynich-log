"""Null screen N4: class-level bridge (deletion) test. Across a deleted mid-line token t, does L(prev) predict F(next) given F(t), L(t)?
Rules: results/nulls/RULES.md (N4). Usage: nulls_class.py REPO BIBLES WORK DL OUT.md"""
import collections, json, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import nulls_screen as NS  # noqa: E402
from t331_edge_chained import cmi  # noqa: E402

T = NS.T
NPERM, ZCUT = 200, 3.0
CLASSES = ["C1 one glyph", "C2 two glyphs", "C3 hapax", "C4 2-4 tokens", "C5 long", "C6 rare glyph", "ALL"]


def classes(paras):
    toks = [w for p in paras for l in p["lines"] for w in l]; tc = collections.Counter(toks); gc = collections.Counter(g for w in toks for g in w)
    ng = sum(gc.values()); rare = {g for g, k in gc.items() if k < .005 * ng}; ln = sorted(len(w) for w in toks); long_cut = ln[int(.95 * len(ln))]
    return {"C1 one glyph": lambda w: len(w) == 1, "C2 two glyphs": lambda w: len(w) == 2, "C3 hapax": lambda w: tc[w] == 1,
            "C4 2-4 tokens": lambda w: 2 <= tc[w] <= 4, "C5 long": lambda w: len(w) >= long_cut, "C6 rare glyph": lambda w: any(g in rare for g in w),
            "ALL": lambda w: True}, long_cut, sorted(rare)


def test(paras, seed):
    cl, long_cut, rare = classes(paras); r = random.Random(seed); out = {}
    trip = [(l[k - 1][-1], l[k + 1][0], (l[k][0], l[k][-1]), l[k]) for p in paras for l in p["lines"] for k in range(1, len(l) - 1)]
    for name in CLASSES:
        sel = [(x, y, z) for x, y, z, w in trip if cl[name](w)]
        if len(sel) < 30: out[name] = dict(n=len(sel)); continue
        xs, ys, zs = map(list, zip(*sel)); obs = cmi(xs, ys, zs); g = collections.defaultdict(list)
        for i, z in enumerate(zs): g[z].append(i)
        nul = []
        for _ in range(NPERM):
            ny = ys[:]
            for idx in g.values():
                v = [ys[i] for i in idx]; r.shuffle(v)
                for i, y in zip(idx, v): ny[i] = y
            nul.append(cmi(xs, ny, zs))
        m, sd = statistics.mean(nul), statistics.pstdev(nul) or 1e-9
        out[name] = dict(n=len(sel), obs=obs, excess=obs - m, z=(obs - m) / sd)
    return out, long_cut, rare


def gibberish(paras, rate, seed):
    r = random.Random(seed); types = sorted({w for p in paras for l in p["lines"] for w in l if len(w) >= 2})
    N = sum(len(l) for p in paras for l in p["lines"]); gaps = [(pi, li, k) for pi, p in enumerate(paras) for li, l in enumerate(p["lines"]) for k in range(1, len(l))]
    m = min(round(rate * N / (1 - rate)), len(gaps)); pick = sorted(r.sample(gaps, m), reverse=True); out = [dict(p, lines=[list(l) for l in p["lines"]]) for p in paras]
    for pi, li, k in pick:
        a, b = r.choice(types), r.choice(types); out[pi]["lines"][li].insert(k, a[:len(a) // 2] + b[len(b) // 2:])
    return out


if __name__ == "__main__":
    T.mx.setup(sys.argv[1], sys.argv[4]); repo, dl = Path(sys.argv[1]).resolve(), Path(sys.argv[4]); rd = Path(sys.argv[3]).parent / "results" / "nulls"
    rows = T.zl_lines(repo); hdr = T.headers(repo); pl = T.pliny(dl, range(20, 28)); md = []
    for lg in "AB":
        V = T.build(rows, lg, hdr); one = [w for w, _ in collections.Counter(w for p in V for l in p["lines"] for w in l if len(w) == 1).most_common(3)]
        texts = [("voynich", V), ("voynich+gibberish 3% s41", gibberish(V, .03, 41)), ("voynich+gibberish 1% s41", gibberish(V, .01, 41)),
                 (f"voynich+one-glyph {'/'.join(''.join(w) for w in one)} 3% s41", NS.plant(V, one, .03, 41)),
                 ("t331 s9", NS.tup(json.loads((rd / f"t331_{lg}_s9.json").read_text())["base"])),
                 ("latin (fresh offset)", T.latin(V, pl, 20000 if lg == "A" else 40000))]
        for name, P in texts:
            res, lc, rare = test(P, 51); nfl = sum(d.get("z", 0) >= ZCUT for d in res.values())
            cells = " | ".join(f"{d['z']:.1f} ({d['excess'] * 1000:+.1f}, {d['n']})" if "z" in d else f"- ({d['n']})" for d in (res[c] for c in CLASSES))
            md.append(f"| {lg} | {name} | {cells} | {nfl} |"); print(md[-1], f"long>={lc} rare={rare}", file=sys.stderr, flush=True)
    head = ["## N4: class-level bridge (deletion) test\n",
            "Rules fixed in RULES.md (N4) before running. Cell: z of I(L(prev); F(next) | F(t), L(t)) over the class's mid-line tokens against "
            f"{NPERM} within-stratum permutations (excess over the null mean in millibits, tokens). Flag z >= {ZCUT:.0f}.\n",
            "| Layout | Text | " + " | ".join(CLASSES) + " | Flagged |", "|---|---|" + "---:|" * (len(CLASSES) + 1)]
    Path(sys.argv[5]).write_text("\n".join(head + md) + "\n")
