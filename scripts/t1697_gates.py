"""T1697 plant gates. Args: DL OUT KIND SEED NCOPIES [NPERM]. KIND: forecast|control|null|both."""
import sys, json, math, random
sys.path.insert(0, sys.argv[0].rsplit("/", 1)[0] if "/" in sys.argv[0] else ".")
import t1697_lib as L

dl, out, kind, seed, ncop = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
nperm = int(sys.argv[6]) if len(sys.argv) > 6 else 10000
SD = 0.6
lines, _ = L.load(dl + "/ivtff/IT2a-n.txt", "sep", "@+")
toks, _ = L.build_tokens(lines)
N, K, cells = L.strata_and_cells(toks)
pageinfo = {pg: (lang, sec) for pg, lang, sec, _ in lines}
EV = {k: L.cell_EV(c, N, K) for k, c in cells.items()}
pages = sorted({k[0] for k in cells})
ent = [p for p in pages if (p, "e") in EV and (p, "i") in EV and EV[(p, "e")][2] >= 2 and EV[(p, "i")][2] >= 2]
Ef = {k: (float(v[1]), math.sqrt(float(v[2]))) for k, v in EV.items()}
groups = L.groups_of([pageinfo[p] for p in ent])
P = L.Perm(groups)
# stratum -> members (page, cls, i)
st = {}
for page, lang, cls, tw, f, isA in toks:
    st.setdefault((lang, cls, tw, f), []).append((page, cls, 0))
rng = random.Random(seed)
res = []
for c in range(ncop):
    th = {}
    if kind == "null":
        for p in pages:
            for cl in "ei":
                th[(p, cl)] = 0.0
    else:
        base = {p: rng.gauss(0, SD) for p in pages}
        for p in pages:
            for cl in "ei":
                th[(p, cl)] = base[p] + (rng.gauss(0, SD) if kind == "both" else 0.0)
    O = L.plant_copy(rng, st, N, K, th)
    x = [(O.get((p, "e"), 0) - Ef[(p, "e")][0]) / Ef[(p, "e")][1] for p in ent]
    y = [(O.get((p, "i"), 0) - Ef[(p, "i")][0]) / Ef[(p, "i")][1] for p in ent]
    P.setup(x, y)
    r = L.pearson(x, y)
    rs = P.draw(rng, nperm)
    ge = sum(1 for v in rs if v >= r - 1e-9)
    res.append({"r": r, "ge": ge, "p": (1 + ge) / (nperm + 1)})
rr = sorted(v["r"] for v in res)
summ = {"kind": kind, "seed": seed, "copies": ncop, "nperm": nperm,
        "p_lt_01": sum(1 for v in res if v["ge"] <= 99),
        "p_le_05": sum(1 for v in res if v["p"] <= .05 + 1e-12),
        "r_min": rr[0], "r_median": (rr[(ncop - 1) // 2] + rr[ncop // 2]) / 2, "r_max": rr[-1],
        "r_sd": math.sqrt(sum((v - sum(rr) / ncop) ** 2 for v in rr) / (ncop - 1)),
        "copies_below_manuscript_r": None}
json.dump({"summary": summ, "copies": res}, open("%s/gate_%s.json" % (out, kind), "w"), indent=1)
print(summ)
