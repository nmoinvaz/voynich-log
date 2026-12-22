"""T520 follow-up: smallest planted o-to-a share detected at p < .01 in >= 16 of 20 draws (no Voynich labels used).
Usage: t520_power.py REPO BIBLES WORK DL OUT"""
import json, random, sys
import numpy as np
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t520_line_hands as h
import t459_hands as t

def main():
    import vx
    repo, dl, out = Path(sys.argv[1]).resolve(), Path(sys.argv[4]), Path(sys.argv[5])
    vx.setup(repo, dl)
    info = t.page_info(repo / "voynich_20261028/data/ZL3b-n.txt"); pages = h.load_pages(repo, info)
    fin = Counter(w[-1][-1] for ls in pages.values() for w, _, _ in ls)
    classes = sorted(c for c, v in fin.items() if v / sum(fin.values()) >= .03)
    names = sorted(pages); n = len(names)
    base = {p: h.Page(pages[p], classes) for p in names}
    M = h.mem(n, 12, h.NCTRL, 5201); rows = []
    for f in (.06, .07, .08, .09):
        det = {q: 0 for q in ("oa", "aonly", "slot", "raw")}
        for d in range(20):
            y = sorted(random.Random(520000 + d).sample(names, 12)); objs = dict(base); rnd = random.Random(52000 + d)
            for p in y: objs[p] = h.Page(h.plant_oa(pages[p], f, rnd), classes)
            mats = h.page_matrix(objs, names)
            m1 = np.zeros((1, n)); m1[0, [names.index(p) for p in y]] = 1
            obs, null = h.stats(m1, mats), h.stats(M, mats)
            for q in det: det[q] += h.pval(obs[q][0], null[q]) < .01
        rows.append({"f": f, **det}); print("power f=%.2f" % f, det, flush=True)
    json.dump(rows, open(out / "power.json", "w"))

if __name__ == "__main__":
    main()
