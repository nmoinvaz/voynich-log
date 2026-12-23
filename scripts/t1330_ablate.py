"""T1330: effect of each unstated step, one at a time from pass 1 and one at a time out of pass 2. usage: t1330_ablate.py DATA_DIR OUT.csv"""
import csv, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1330_lib as L
import t1330_conv2
P = [(a, b) for a in L.CLASSES for b in L.CLASSES if a != b]
def run(conv):
    pages, order = L.load(os.path.join(sys.argv[1], "ZL3b-n.txt"), conv)
    pt = L.page_tables(pages, order, conv)
    t = {k: L.total(pt, k) for k in ("vo", "ve", "ho", "he", "jo", "je")}
    el = lambda k: [p for p in P if t[k].get(p, 0) >= 5]
    ev, eh, ej = el("ve"), el("he"), el("je")
    vh = [p for p in ev if p in eh]; vj = [p for p in ev if p in ej]
    r = lambda a, b, ps: L.spearman([t[a[0]][p] / t[a[1]][p] for p in ps], [t[b[0]][p] / t[b[1]][p] for p in ps])
    return dict(pages=len([p for p in order if pages[p]["lines"]]), elig_v=len(ev), elig_h=len(eh), elig_j=len(ej),
                q_ch_V=int(t["vo"][("q", "ch")]), y_o_H=int(t["ho"][("y", "o")]), q_ch_H=int(t["ho"][("q", "ch")]),
                rho_h="%.4f" % r(("vo", "ve"), ("ho", "he"), vh), rho_j="%.4f" % r(("vo", "ve"), ("jo", "je"), vj))
base = dict(L.PASS1); full = dict(base); full.update(t1330_conv2.CONV2)
rows = [("pass1 (all off)", base)]
for k, v in t1330_conv2.CONV2.items():
    c = dict(base); c[k] = v; rows.append(("pass1 + " + k, c))
rows.append(("pass2 (all on)", full))
for k in t1330_conv2.CONV2:
    c = dict(full); c[k] = base[k]; rows.append(("pass2 - " + k, c))
with open(sys.argv[2], "w", newline="") as fh:
    w = csv.writer(fh); out = None
    for name, c in rows:
        d = run(c)
        if out is None:
            w.writerow(["variant"] + list(d)); out = 1
        w.writerow([name] + list(d.values()))
        print(name, d, flush=True)
