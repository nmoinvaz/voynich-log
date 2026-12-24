"""T1577: calibrate unstated trait definitions on printed T448 values. Args: DL OUT"""
import sys, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1577_voy as V, t1577_texts as T, t1577_traits as R

DL, OUT = sys.argv[1], sys.argv[2]
vsg = lambda w: tuple(V.signs(w))
lsg = lambda w: tuple(w)
res = {}
for name, kw in [('PLCR_delete', dict(loci='PLCR', brace='delete')), ('P_delete', dict(loci='P', brace='delete')),
                 ('PLCR_keep', dict(loci='PLCR', brace='keep'))]:
    pg = V.load(DL + '/ivtff/ZL3b-n.txt', **kw)
    lay = {k: V.layout(pg, k) for k in 'AB'}
    for k in 'AB':
        res[f'voy_{name}_{k}'] = R.raw_traits(lay[k], vsg)
    lens = {k: [len(l) for l in lay[k]] for k in 'AB'}
    if name == 'PLCR_delete':
        ids, bw = T.bible_words(DL + '/bible/Latin.xml')
        bible = [w for v in bw for w in v]
        pl = T.pliny(DL + '/pliny/phi0978.phi001.perseus-lat2.xml')
        tm = [w for l in T.timm(DL + '/timm/timm_generated_text.txt') for w in l]
        for k in 'AB':
            res[f'bible_{k}'] = R.raw_traits(R.pour(bible, lens[k]), lsg)
            res[f'pliny_{k}'] = R.raw_traits(R.pour(pl, lens[k]), lsg)
            res[f'pliny30_{k}'] = R.raw_traits(R.pour(pl[30000:], lens[k]), lsg)
            res[f'timm_{k}'] = R.raw_traits(R.pour(tm, lens[k]), vsg)
json.dump(res, open(OUT + '/calib.json', 'w'), indent=1, sort_keys=True)
for k, v in res.items():
    print(k, {a: (round(b, 3) if isinstance(b, float) else b) for a, b in v.items()})
