"""T1697 exploratory sensitivity of unstated steps. Args: DL OUT."""
import sys, json, math, re
sys.path.insert(0, sys.argv[0].rsplit("/", 1)[0] if "/" in sys.argv[0] else ".")
import t1697_lib as L
dl, out = sys.argv[1], sys.argv[2]
path = dl + "/ivtff/IT2a-n.txt"
res = {}
lines, _ = L.load(path, "sep", "@+")
base = (len(lines), sum(len(w) - 2 for _, _, _, w in lines if len(w) > 2))
toks, _ = L.build_tokens(lines)
N, K, cells = L.strata_and_cells(toks)
pageinfo = {p: (l, s) for p, l, s, _ in lines}
EV = {k: L.cell_EV(c, N, K) for k, c in cells.items()}
def run(floor):
    pg = sorted({k[0] for k in cells})
    ent = [p for p in pg if (p, "e") in EV and (p, "i") in EV and EV[(p, "e")][2] >= floor and EV[(p, "i")][2] >= floor]
    z = lambda k: (EV[k][0] - float(EV[k][1])) / math.sqrt(float(EV[k][2]))
    x = [z((p, "e")) for p in ent]; y = [z((p, "i")) for p in ent]
    return len(ent), L.pearson(x, y)
res["floor_V2_exact"] = run(2)
res["floor_V1"] = run(1)
res["floor_V3"] = run(3)
res["cells_with_V_exactly_2"] = sorted("%s/%s" % k for k, v in EV.items() if v[2] == 2)
res["cells_with_V_between_1.999_and_2.001"] = sorted("%s/%s %.6f" % (k[0], k[1], float(v[2])) for k, v in EV.items() if abs(float(v[2]) - 2) < .001)
txt = open(path, encoding="utf-8").read()
res["inline_H_tags"] = re.findall(r"<@H=\d>", txt)
json.dump(res, open(out + "/sens.json", "w"), indent=1, sort_keys=True)
print(json.dumps(res, indent=1))
