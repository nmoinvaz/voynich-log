"""T892: list the ZL words whose frame changes when the apostrophe is dropped. usage: t892_cases.py DL_IVTFF OUTDIR"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t892_recount as T
ivtff, out = sys.argv[1], sys.argv[2]
a = dict(T.PRIMARY); b = dict(T.PRIMARY); b['apos_drop'] = True
pa = T.read_pages(os.path.join(ivtff, T.ZL), a)
pb = T.read_pages(os.path.join(ivtff, T.ZL), b)
Ra, Rb = T.collect(pa, a), T.collect(pb, b)
fa = T.frame_tables([r for r in Ra if T.is_mid(r, a)])
fb = T.frame_tables([r for r in Rb if T.is_mid(r, b)])
lines = []
for p, q in zip(pa, pb):
    for (lid, ta, pe), (_, tb, _) in zip(p['lines'], q['lines']):
        for pos, (x, y) in enumerate(zip(ta, tb)):
            if x != y:
                n = len(ta)
                role = 'last (line end)' if pos == n - 1 and n >= 3 and not pe and p['lang'] == 'B' else \
                       'placebo' if pos == n // 2 and n >= 3 and not pe and p['lang'] == 'B' else \
                       'mid' if 1 <= pos <= n - 2 else 'first/other'
                if any(g in x for g in 'ei'):
                    lines.append(f"{lid}\t{p['lang']}\tword {pos+1}/{n}\t{x} -> {y}\t{role}")
open(os.path.join(out, 'cases_apostrophe.txt'), 'w').write('\n'.join(lines) + '\n')
print(len(lines), 'words with e or i change; roles:', {r: sum(l.endswith(r) for l in lines) for r in ('last (line end)', 'placebo', 'mid', 'first/other')})
