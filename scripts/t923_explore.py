"""T923 exploratory (chosen after seeing results): exact interval and lower-tail probability when fRos takes its own
page header (type C, language B) instead of the reviewed header regex that skips it. usage: t923_explore.py DATA OUT"""
import sys, os, csv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t923_recount as R
from collections import defaultdict
D, O = sys.argv[1], sys.argv[2]
rows = [['header_source', 'reading', 'mode', 'n', 'close', 'share', 'exact_mean', 'exact_lo', 'exact_hi', 'P(S<=observed)']]
for hdr in ('zlregex', 'self'):
    for k, f in (('ZL', 'ZL3b-n.txt'), ('IT', 'IT2a-n.txt')):
        for mode in ('native', 'restored'):
            conv = dict(R.B, hdr=hdr)
            pages, lab, run = R.sample(os.path.join(D, f), mode == 'restored', conv)
            rc = R.strata(pages, run); big = {t for t, n in rc.items() if n >= 300}
            pool = defaultdict(list)
            for pg, tok, us in run: pool[R.key_of(pages, pg, big)].append(R.is_closer(us))
            probs = [sum(pool[R.key_of(pages, pg, big)]) / len(pool[R.key_of(pages, pg, big)]) for pg, _, _ in lab]
            dist = [1.0]
            for p in probs:
                nd = [0.0] * (len(dist) + 1)
                for i, v in enumerate(dist): nd[i] += v * (1 - p); nd[i + 1] += v * p
                dist = nd
            cdf, c = [], 0
            for v in dist: c += v; cdf.append(c)
            n = len(probs); close = sum(R.is_closer(us) for _, _, us in lab)
            lo = next(i for i, c in enumerate(cdf) if c >= .005) / n; hi = next(i for i, c in enumerate(cdf) if c >= .995) / n
            rows.append([hdr, k, mode, n, close, f'{close/n:.4f}', f'{sum(probs)/n:.4f}', f'{lo:.4f}', f'{hi:.4f}', f'{cdf[close]:.2e}'])
csv.writer(open(os.path.join(O, 'explore_fros.csv'), 'w', newline='')).writerows(rows)
for r in rows: print(r)
