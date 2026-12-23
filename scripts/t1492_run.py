import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from t1492_count import *

def main(dl, timm, out, tag, loci='P', brace='delete', spec=None, nseeds=5, nperm=20, extra=0):
    spec = spec or dict(g=12, f=8, l=8, s=8, e=8, w=10)
    vp = voynich_pages(os.path.join(dl, 'ivtff/ZL3b-n.txt'), loci, brace)
    sa = [len(p) for p in vp['A']]; sb = [len(p) for p in vp['B']]
    ply = pliny_words(os.path.join(dl, 'pliny/phi0978.phi001.perseus-lat2.xml'))
    bib = bible_words(os.path.join(dl, 'bible/Latin.xml'))
    tm = timm_words(timm)
    texts = [('Voynich A', vp['A'], units_voy), ('Voynich B', vp['B'], units_voy),
             ('Timm, A page sizes', cut(tm, sa), units_voy), ('Timm, B page sizes', cut(tm, sb), units_voy),
             ('Pliny 20-27, B page sizes', cut(ply, sb), units_lat), ('Latin Bible, B page sizes', cut(bib, sb), units_lat)]
    meta = dict(tag=tag, pages={n: len(p) for n, p, _ in texts}, pliny_words=len(ply), timm_words=len(tm), bible_words=len(bib),
                words={n: sum(map(len, p)) for n, p, _ in texts})
    rows = []
    seeds = list(range(nseeds)) + ([100 + i for i in range(extra)] if extra else [])
    for name, pages, units in texts:
        feats = build_spec(pages, units, spec)
        t = time.time()
        res = overdisp(pages, units, feats, list(range(nseeds)), nperm)
        for si, od in enumerate(res):
            st = stats(feats, od); st.update(text=name, seed=si, nfeat=len(feats)); rows.append(st)
        if extra:
            res2 = overdisp(pages, units, feats, [1000 + i for i in range(extra)], nperm)
            for si, od in enumerate(res2):
                st = stats(feats, od); st.update(text=name, seed=1000 + si, nfeat=len(feats)); rows.append(st)
        meta.setdefault('time', {})[name] = round(time.time() - t, 1)
    os.makedirs(out, exist_ok=True)
    json.dump(dict(meta=meta, rows=rows), open(os.path.join(out, tag + '.json'), 'w'), indent=1, sort_keys=True)
    return meta, rows

if __name__ == '__main__':
    dl, timm, out, tag = sys.argv[1:5]
    opts = dict(a.split('=') for a in sys.argv[5:])
    spec = None
    if 'spec' in opts:
        spec = dict(zip('gflsew', map(int, opts['spec'].split(','))))
    meta, rows = main(dl, timm, out, tag, opts.get('loci', 'P'), opts.get('brace', 'delete'), spec,
                      int(opts.get('nseeds', 5)), int(opts.get('nperm', 20)), int(opts.get('extra', 0)))
    print(json.dumps(meta, sort_keys=True))
    import statistics as S
    for name in dict.fromkeys(r['text'] for r in rows):
        rr = [r for r in rows if r['text'] == name and r['seed'] < 1000]
        print('%-28s >2 %5.1f >4 %5.1f med %5.2f q %5.2f/%5.2f  G/S/E/W %4.1f/%4.1f/%4.1f/%4.1f  | %s' % (name, S.mean(r['gt2'] for r in rr), S.mean(r['gt4'] for r in rr), S.mean(r['median'] for r in rr), S.mean(r['q1'] for r in rr), S.mean(r['q3'] for r in rr), *[S.mean(r[k] for r in rr) for k in ('glyph','start','end','word')], rr[0]['top']))
