"""Effect of each unstated step, and of the calibration seed. Usage: t1116_unstated.py DL OUTDIR SCRATCH [counts]"""
import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import t1116_recount as R
import t1116_compare as C

GATES = ('plant-short', 'plant-long', 'scramble')
PUBLISHED_C = '.31,.261,.283,.324'  # results/t834/logs/gates.log
STEPS = [
    ('pages', 'only f<n>r/v headers are read', 'every page'),
    ('tags', '<...> deleted, so <-> joins its two words', 'tags separate words'),
    ('braces', '{x} becomes x', 'braces left in place'),
    ('words', "split on . and , ; a chunk counts only if wholly a-z", 'every a-z run'),
    ('emptyline', 'a P line with no word opens no paragraph', 'it opens one'),
    ('frac', 'rank fraction (rank-1)/(n-1)', '(rank-.5)/n'),
    ('calkind', 'c calibrated on the rho of the expected planted y', 'mean realized rho'),
    ('cal', 'c calibrated on 10 permutations', '400 copies'),
]


def adopted(**changes):
    opt = dict(R.OPT)
    opt.update(R.T834)
    opt.update(changes)
    return opt


def gates(dl, scratch, opt):
    rows = R.run(dl, scratch, dict(opt, call='rho', sddraws='1000'))
    return {(r[0], r[1]): r for r in rows['gates']}


def write(path, head, rows):
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(head)
        w.writerows(rows)


def main():
    dl, out, scratch = sys.argv[1:4]
    counts_only = sys.argv[4:] == ['counts']
    base = C.my_counts(dl, adopted())
    table = []
    flips = [([key], key, taken, blind) for key, taken, blind in STEPS[:5]]
    # these three only move counts in combination
    flips.append((['tags', 'braces', 'words'], 'tags+braces+words', "T834's text rules", 'all three blind'))
    flips.append(([k for k, _, _ in STEPS[:5]], 'all parse steps', "T834's reading", 'all five blind'))
    for keys, name, taken, blind in flips:
        flip = C.my_counts(dl, adopted(**{k: R.OPT[k] for k in keys}))
        row = [name, taken, blind]
        for r in ('ZL3b', 'IT2a'):
            for what in ('paragraphs', 'ten_words', 'held'):
                row.append(f'{base[r, what]}>{flip[r, what]}')
        row.append(sum(base.get(k) != flip.get(k) for k in set(base) | set(flip) if k[1].startswith('stratum')))
        table.append(row)
    write(os.path.join(out, 'unstated.csv'),
          ['step', 'adopted_from_t834', 'blind_default', 'zl_paragraphs', 'zl_ten_words', 'zl_held',
           'it_paragraphs', 'it_ten_words', 'it_held', 'strata_counts_changed'], table)
    if counts_only:
        return

    variants = [('adopted', adopted())]
    variants += [(f'blind {k}', adopted(**{k: R.OPT[k]})) for k, _, _ in STEPS[5:]]
    variants += [('published c', adopted(fixedc=PUBLISHED_C))]
    variants += [(f'seed {s}', adopted(seed=str(s))) for s in range(1117, 1136)]
    plant = []
    for name, opt in variants:
        got = gates(dl, scratch, opt)
        for r in ('ZL3b', 'IT2a'):
            for g in GATES:
                row = got[r, g]
                # rho-bar calls; the scramble counts copies past the bar in either direction
                plant.append([name, r, g, row[5], row[8]])
        print(name, flush=True)
    write(os.path.join(out, 'calibration.csv'), ['variant', 'reading', 'gate', 'c', 'rho_bar_calls'], plant)


if __name__ == '__main__':
    R.below_normal()
    main()
