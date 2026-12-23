"""T1330 pass: counts, expected, eligible pairs, tables, rho. usage: t1330_count.py DATA_DIR OUT_DIR [pass1|pass2]"""
import csv
import hashlib
import json
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1330_lib as L

data, out = sys.argv[1], sys.argv[2]
mode = sys.argv[3] if len(sys.argv) > 3 else "pass1"
conv = dict(L.PASS1)
if mode == "pass2":
    import t1330_conv2
    conv.update(t1330_conv2.CONV2)
os.makedirs(out, exist_ok=True)
PAIRS = [(a, b) for a in L.CLASSES for b in L.CLASSES if a != b]
res = {}
elig = None
for name in ("ZL3b-n", "IT2a-n"):
    pages, order = L.load(os.path.join(data, name + ".txt"), conv)
    pt = L.page_tables(pages, order, conv)
    tot = {k: L.total(pt, k) for k in ("vo", "ve", "ho", "he", "jo", "je")}
    if elig is None:
        ev = [p for p in PAIRS if tot["ve"].get(p, 0) >= 5]
        eh = [p for p in PAIRS if tot["he"].get(p, 0) >= 5]
        ej = [p for p in PAIRS if tot["je"].get(p, 0) >= 5]
        elig = dict(v=ev, h=eh, j=ej,
                    vh=[p for p in ev if p in eh], vj=[p for p in ev if p in ej])
    pgs = [p for p in order if pt[p]["vo"] or pt[p]["ho"] or pt[p]["jo"] or pt[p]["ve"]]
    rows = []
    for p in PAIRS:
        rows.append([p[0] + ">" + p[1]] + [tot[k].get(p, 0) for k in ("vo", "ve", "ho", "he", "jo", "je")])
    with open(os.path.join(out, "tables_%s.csv" % name), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["pair", "V_obs", "V_exp", "H_obs", "H_exp", "J_obs", "J_exp"])
        for r in rows:
            w.writerow([r[0], int(r[1]), "%.4f" % r[2], int(r[3]), "%.4f" % r[4], int(r[5]), "%.4f" % r[6]])

    def rho(a, b, key_o, key_e, key_o2, key_e2, pairs):
        x = [L.logoe(tot[key_o][p], tot[key_e][p]) for p in pairs]
        y = [L.logoe(tot[key_o2][p], tot[key_e2][p]) for p in pairs]
        keep = [(u, v) for u, v in zip(x, y) if u is not None and v is not None]
        return L.spearman([u for u, v in keep], [v for u, v in keep]), len(keep)

    rh, nh = rho(0, 0, "vo", "ve", "ho", "he", elig["vh"])
    rj, nj = rho(0, 0, "vo", "ve", "jo", "je", elig["vj"])
    res[name] = dict(pages=len(pgs), n_pages_with_text=len(order),
                     elig={k: len(v) for k, v in elig.items()},
                     rho_h=rh, n_h=nh, rho_j=rj, n_j=nj,
                     seven={"%s>%s" % p: dict(
                         v_obs=tot["vo"].get(p, 0), v_exp=tot["ve"].get(p, 0),
                         h_obs=tot["ho"].get(p, 0), h_exp=tot["he"].get(p, 0),
                         h_oe=tot["ho"].get(p, 0) / tot["he"][p] if tot["he"].get(p) else None)
                         for p in L.SEVEN})
json.dump(res, open(os.path.join(out, "summary.json"), "w"), indent=1, sort_keys=True)
json.dump({k: ["%s>%s" % p for p in v] for k, v in elig.items()}, open(os.path.join(out, "eligible.json"), "w"), indent=1)
print(json.dumps(res, indent=1, sort_keys=True))
