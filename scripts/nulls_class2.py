"""Null screen N4b: class-level post-hoc null likelihood shift against edge-matched tokens. Rules: results/nulls/RULES.md (N4b).
Usage: nulls_class2.py REPO BIBLES WORK DL OUT.md"""
import collections, json, math, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import nulls_screen as NS  # noqa: E402
import nulls_mix as MX  # noqa: E402
import nulls_class as NC  # noqa: E402

T = NS.T
NPERM, ZCUT = 200, 3.0
CL = NC.CLASSES[:-1]


def token_llr(paras):
    tb = [NS.tables(paras, 0), NS.tables(paras, 1)]; out = []
    for pi, p in enumerate(paras):
        t = tb[1 - pi % 2]
        for l in p["lines"]:
            for k in range(1, len(l) - 1):
                w, x, y = l[k], l[k - 1][-1], l[k + 1][0]
                pxf, px = MX.prob(t["left"], w[0], x); pyl, _ = MX.prob(t["right"], w[-1], y); pyx, _ = MX.prob(t["bridge"], x, y)
                out.append((w, math.log(px) + math.log(pyx) - math.log(pxf) - math.log(pyl)))
    return out


def test(paras, seed):
    cl, _, _ = NC.classes(paras); L = token_llr(paras); r = random.Random(seed); res = {}
    for name in CL:
        st = collections.defaultdict(list)
        for w, v in L: st[(w[0], w[-1])].append((cl[name](w), v))
        st = [g for g in st.values() if any(c for c, _ in g) and not all(c for c, _ in g)]
        lab = [[c for c, _ in g] for g in st]; val = [[v for _, v in g] for g in st]; nC = sum(sum(x) for x in lab)

        meta = [(sum(lb), len(lb), sum(vs)) for lb, vs in zip(lab, val)]

        def S(sums):  # sum over strata of (C sum - nc * mean of the rest)
            return sum(sc - nc * (tot - sc) / (n - nc) for sc, (nc, n, tot) in zip(sums, meta))
        obs = S([sum(v for b, v in zip(lb, vs) if b) for lb, vs in zip(lab, val)]); nul = []
        for _ in range(NPERM):
            nul.append(S([sum(r.sample(vs, nc)) for vs, (nc, _, _) in zip(val, meta)]))
        m, sd = statistics.mean(nul), statistics.pstdev(nul) or 1e-9
        res[name] = dict(n=nC, shift=obs / nC if nC else 0.0, z=(obs - m) / sd)
    return res


if __name__ == "__main__":
    T.mx.setup(sys.argv[1], sys.argv[4]); repo, dl = Path(sys.argv[1]).resolve(), Path(sys.argv[4]); rd = Path(sys.argv[3]).parent / "results" / "nulls"
    rows = T.zl_lines(repo); hdr = T.headers(repo); pl = T.pliny(dl, range(20, 28)); md = []
    for lg in "AB":
        V = T.build(rows, lg, hdr); one = [w for w, _ in collections.Counter(w for p in V for l in p["lines"] for w in l if len(w) == 1).most_common(3)]
        texts = [("voynich", V), ("voynich+gibberish 3% s61", NC.gibberish(V, .03, 61)), ("voynich+gibberish 1% s61", NC.gibberish(V, .01, 61)),
                 (f"voynich+one-glyph {'/'.join(''.join(w) for w in one)} 3% s61", NS.plant(V, one, .03, 61)),
                 ("t331 s9", NS.tup(json.loads((rd / f"t331_{lg}_s9.json").read_text())["base"])),
                 ("latin (fresh offset)", T.latin(V, pl, 20000 if lg == "A" else 40000))]
        for name, P in texts:
            res = test(P, 71); nfl = sum(d["z"] >= ZCUT for d in res.values())
            md.append(f"| {lg} | {name} | " + " | ".join(f"{res[c]['z']:.1f} ({res[c]['shift']:+.3f}, {res[c]['n']})" for c in CL) + f" | {nfl} |")
            print(md[-1], file=sys.stderr, flush=True)
    head = ["## N4b: class-level post-hoc null likelihood shift against edge-matched tokens\n",
            "Rules fixed in RULES.md (N4b) before running. Cell: z of the summed shift of the class's per-token post-hoc-null log-likelihood ratio over "
            f"non-class tokens with the same first and last glyph ({NPERM} within-stratum label permutations); in brackets the mean shift in nats per token and "
            f"the class tokens used. Flag z >= {ZCUT:.0f}.\n", "| Layout | Text | " + " | ".join(CL) + " | Flagged |", "|---|---|" + "---:|" * (len(CL) + 1)]
    Path(sys.argv[5]).write_text("\n".join(head + md) + "\n")
