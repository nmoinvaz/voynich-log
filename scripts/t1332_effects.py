"""T1332 exploratory: effect of each unstated step, set back alone to the plan's reading.
usage: t1332_effects.py DATA_DIR OUT_CSV   (no draws; point values only)"""
import csv
import math
import os
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1332_lib as L  # noqa: E402

VARIANTS = [
    ('reviewed convention', {}, {}),
    ('fRos kept', {'fros': 1}, {}),
    ('unreadable words kept with their width', {'unread': 'width'}, {}),
    ('apostrophes stripped instead of dropping the word', {'apos': 'strip'}, {}),
    ('any <-> excludes the line', {'gap': 'any'}, {}),
    ('lower line parity from the locus number', {}, {'parity': 'locus'}),
]
data, out = sys.argv[1:3]
rows_out = []
for reading in ('ZL3b-n', 'IT2a-n'):
    for name, popt, vopt in VARIANTS:
        rows = L.parse_code(os.path.join(data, 'ivtff', reading + '.txt'), popt)
        pages = L.build_paras(rows)
        vp = L.vertical_code(rows, **vopt)
        cells, mexp = L.mid_expected(vp)
        oo, oe = L.opener_tables(pages, 'c', True, 'orig')
        mo = defaultdict(Counter)
        for pg, sec, u, l, cell in vp:
            mo[pg][(u, l)] += 1
        MO, ME, OO, OE = Counter(), defaultdict(float), Counter(), defaultdict(float)
        for pg in mo:
            MO.update(mo[pg])
        for pg in mexp:
            for k, v in mexp[pg].items():
                ME[k] += v
        for pg in oo:
            OO.update(oo[pg])
            for k, v in oe[pg].items():
                OE[k] += v
        seven_o = sum(MO[p] for p in L.SEVEN)
        seven_e = sum(ME[p] for p in L.SEVEN)
        allp = [(a, b) for a in L.CLASSES for b in L.CLASSES if a != b]
        pl = [p for p in allp if OE[p] >= 5 and ME[p] >= 5]
        x = [OO[p] / OE[p] for p in pl]
        y = [MO[p] / ME[p] for p in pl]
        rows_out.append(dict(reading=reading, variant=name, n_pairs=len(vp), strata=len(cells),
                             pages=len(pages), mid_mi='%.4f' % L.mi(MO), open_mi='%.4f' % L.mi(OO),
                             seven_obs=seven_o, seven_exp='%.1f' % seven_e, elig_both=len(pl),
                             rho='%.3f' % L.spearman(x, y), openers=sum(OO.values())))
with open(out, 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows_out[0]))
    w.writeheader()
    w.writerows(rows_out)
