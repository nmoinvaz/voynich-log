"""Exploratory, not deciding: does the 30% gate hold over sample draws and over other verses?

usage: t1599_sensitivity.py DLDIR OUTCSV
gate200: share of 200 replicates of the reviewed procedure (one sample, 5 shuffles) below 30%.
block and whole rows: exact across excess over mean exact within excess of 20 samples.
"""
import csv, os, random, statistics, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1599_recount as rc

BLOCK = 6000


def pairs(v):
    within = [(l[-1], r[0]) for _, w in v for l, r in zip(w, w[1:])]
    across = [(a[-1][-1], b[0][0]) for (_, a), (_, b) in zip(v, v[1:])]
    return within, across


def exact_row(lang, name, v):
    within, across = pairs(v)
    xs = []
    for r in range(20):
        s = random.Random(f'1599:{lang}:{name}:{r}').sample(within, len(across))
        xs.append(rc.mi(s) - rc.emi(s))
    w, a = statistics.fmean(xs), rc.mi(across) - rc.emi(across)
    return [name, lang, len(across), f'{w:+.4f}', f'{a:+.4f}', f'{100 * a / w:.1f}', '']


def gate_row(lang, v):
    within, across = pairs(v)
    a_obs = rc.mi(across)
    shares = []
    for r in range(200):
        s = random.Random(f'1599:{lang}:sample:{r}').sample(within, len(across))
        w = rc.mi(s) - rc.shuffled_mean(s, 5, random.Random(f'1599:{lang}:w:{r}'))
        a = a_obs - rc.shuffled_mean(across, 5, random.Random(f'1599:{lang}:a:{r}'))
        shares.append(a / w)
    q = statistics.quantiles(shares, n=20)
    return ['gate200', lang, len(across), f'share 5%={100 * q[0]:.1f}',
            f'95%={100 * q[-1]:.1f}', f'{100 * statistics.median(shares):.1f}',
            sum(x < 0.30 for x in shares)]


def main():
    dl, out = sys.argv[1], sys.argv[2]
    rc.low_priority()
    rc.OPTS['verses'] = 99999
    rows = []
    for lang in rc.LANGS:
        v = rc.verses(dl, lang)
        rows.append(gate_row(lang, v[:BLOCK]))
        for i in range(len(v) // BLOCK):
            rows.append(exact_row(lang, f'block{i + 1}', v[i * BLOCK:(i + 1) * BLOCK]))
        rows.append(exact_row(lang, 'whole', v))
        print(lang, flush=True)
    with open(out, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['row', 'language', 'verse_ends', 'within', 'across', 'share_pct',
                    'below_30_of_200'])
        w.writerows(rows)


if __name__ == '__main__':
    main()
