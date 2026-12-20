"""E1 (exploratory): side decomposition of the N4b class shift (left unlinked, bridge linked, right unlinked), with (F, L) and (F, L, page) matching.
Usage: nulls_hapax_explore.py REPO BIBLES WORK DL OUT.md"""
import collections, json, math, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import nulls_screen as NS  # noqa: E402
import nulls_mix as MX  # noqa: E402
import nulls_class as NC  # noqa: E402

T = NS.T
NPERM = 200
CL = ["C3 hapax", "C5 long", "C6 rare glyph", "C1 one glyph"]


def token_sides(paras):
    tb = [NS.tables(paras, 0), NS.tables(paras, 1)]; out = []
    for pi, p in enumerate(paras):
        t = tb[1 - pi % 2]
        for l in p["lines"]:
            for k in range(1, len(l) - 1):
                w, x, y = l[k], l[k - 1][-1], l[k + 1][0]
                pxf, px = MX.prob(t["left"], w[0], x); pyl, py = MX.prob(t["right"], w[-1], y); pyx, pyb = MX.prob(t["bridge"], x, y)
                out.append((w, p["page"], (math.log(px / pxf), math.log(pyx / pyb), math.log(py / pyl))))
    return out


def shift(L, member, key, side, r):
    st = collections.defaultdict(list)
    for w, pg, v in L: st[key(w, pg)].append((member(w), v[side]))
    st = [g for g in st.values() if any(c for c, _ in g) and not all(c for c, _ in g)]
    val = [[v for _, v in g] for g in st]; meta = [(sum(c for c, _ in g), len(g), sum(v for _, v in g)) for g in st]; nC = sum(m[0] for m in meta)
    S = lambda sums: sum(sc - nc * (tot - sc) / (n - nc) for sc, (nc, n, tot) in zip(sums, meta))
    obs = S([sum(v for c, v in g if c) for g in st]); nul = [S([sum(r.sample(vs, nc)) for vs, (nc, _, _) in zip(val, meta)]) for _ in range(NPERM)]
    return (obs - statistics.mean(nul)) / (statistics.pstdev(nul) or 1e-9), obs / nC if nC else 0.0, nC


if __name__ == "__main__":
    T.mx.setup(sys.argv[1], sys.argv[4]); repo, dl = Path(sys.argv[1]).resolve(), Path(sys.argv[4]); rd = Path(sys.argv[3]).parent / "results" / "nulls"
    rows = T.zl_lines(repo); hdr = T.headers(repo); pl = T.pliny(dl, range(20, 28)); md = []
    keys = {"F,L": lambda w, pg: (w[0], w[-1]), "F,L,page": lambda w, pg: (w[0], w[-1], pg)}
    for lg in "AB":
        V = T.build(rows, lg, hdr)
        texts = [("voynich", V), ("voynich+gibberish 3% s61", NC.gibberish(V, .03, 61)), ("t331 s9", NS.tup(json.loads((rd / f"t331_{lg}_s9.json").read_text())["base"])),
                 ("latin (fresh offset)", T.latin(V, pl, 20000 if lg == "A" else 40000))]
        for name, P in texts:
            cl, _, _ = NC.classes(P); L = token_sides(P); r = random.Random(81)
            for c in CL:
                for kn, kf in keys.items():
                    cells = [shift(L, cl[c], kf, s, r) for s in range(3)]
                    md.append(f"| {lg} | {name} | {c} | {kn} | {cells[0][2]} | " + " | ".join(f"{z:.1f} ({m:+.3f})" for z, m, _ in cells) + " |")
                    print(md[-1], file=sys.stderr, flush=True)
    head = ["## E1 (exploratory): which junction side carries the class shift?\n",
            "Per mid-line token: Lambda_L = ln P(x)/P(x|F(t)) (left edge unlinked), Lambda_B = ln P(y|x)/P(y) (bridge linked), Lambda_R = ln P(y)/P(y|L(t)) (right edge unlinked). "
            f"Cell: z of the class's summed shift over matched non-class tokens ({NPERM} within-stratum permutations), mean shift in nats per token.\n",
            "| Layout | Text | Class | Matching | Class tokens | Left unlinked z (shift) | Bridge linked z (shift) | Right unlinked z (shift) |", "|---|---|---|---|---:|---:|---:|---:|"]
    Path(sys.argv[5]).write_text("\n".join(head + md) + "\n")
