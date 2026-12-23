#!/usr/bin/env python3
"""T1329: one-step-at-a-time sensitivity of the exact counts to the steps T661's report leaves open.
usage: t1329_sensitivity.py IVTFF_DIR OUT_DIR   (exact values only, no draws; exploratory)"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1329_recount as R

BASE = dict(style='reviewed', minlines=1)
FROS = {'f85r2', 'f86v3', 'f86v4', 'f86v5', 'f86v6'}
GRID = [
    ('reviewed loader (baseline)', {}),
    ('paragraph also closes at <$>', dict(close_end=True)),
    ('words with apostrophes kept (apostrophe removed)', dict(wordrule='strip')),
    ('{..} text dropped instead of kept', dict(brace='drop')),
    ('commas deleted instead of word breaks', dict(comma='')),
    ('<-> deleted instead of word break', dict(gap='')),
    ('cth ckh cph cfh not folded into t k p f', dict(gallows_short=False)),
    ('pages f85r2 f86v3-v6 (rosettes) dropped', dict(drop_pages=FROS)),
    ('paragraphs of one line dropped', dict(minlines=2)),
    ('paragraphs under three lines dropped', dict(minlines=3)),
]


def main():
    ivtff, out = sys.argv[1:3]
    lines = ['# T1329 sensitivity of exact counts (exploratory; one change from the reviewed loader at a time)', '',
             '| Change | Reading | Paragraphs | Order can change | Triple can change | Observed triples | Exact mean | Exact p | Obs quads |',
             '|---|---|---:|---:|---:|---:|---:|---:|---:|']
    for label, ch in GRID:
        opt = dict(BASE)
        opt.update(ch)
        for name, fn in R.READINGS:
            seqs = R.opening_sequences(f'{ivtff}/{fn}', opt)
            paras = [R.Para(s) for pg, s in seqs if len(s) >= opt['minlines'] and pg not in opt.get('drop_pages', ())]
            X = R.Reading(name, paras)
            lines.append(f'| {label} | {name} | {len(paras)} | {len(X.var)} | {len(X.vart)} | {X.obs_t} | {float(X.mean):.4f} | {X.exact_p(X.obs_t):.6f} | {X.obs_q} |')
    os.makedirs(out, exist_ok=True)
    open(f'{out}/sensitivity.md', 'w').write('\n'.join(lines) + '\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
