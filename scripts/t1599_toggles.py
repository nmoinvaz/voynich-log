"""Effect of each unstated convention, on the reviewed code's own draws.

usage: t1599_toggles.py DLDIR OUTCSV
"""
import csv, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1599_recount as rc

TOGGLES = [
    ('reviewed', {}),
    ('no NFC', {'norm': 'none'}),
    ('NFD', {'norm': 'NFD'}),
    ('words are letter runs, marks dropped', {'tokens': 'letters'}),
    ('words split on whitespace', {'tokens': 'split'}),
    ('Vietnamese-tok file', {'vietnamese': 'Vietnamese-tok'}),
    ('across pairs inside a chapter only', {'across': 'chapter'}),
    ('whole Bible, no 6,000 cap', {'verses': 99999}),
    ('all within pairs, no sample', {'sub': 'full'}),
    ('sample seed 2', {'sample_seed': 2}),
    ('sample seed 3', {'sample_seed': 3}),
    ('200 shuffles', {'K': 200}),
]


def main():
    dl, out = sys.argv[1], sys.argv[2]
    rc.low_priority()
    default = dict(rc.OPTS)
    rows = []
    for name, change in TOGGLES:
        rc.OPTS.update(default)
        rc.OPTS.update(change)
        rc.OPTS['R'] = 0
        for lang in rc.LANGS:
            r = rc.measure(dl, lang)
            q = r['replay']
            rows.append([name, lang, r['verse_ends'], f"{q['within_excess']:+.3f}",
                         f"{q['across_excess']:+.3f}", f"{100 * q['share']:.0f}",
                         'yes' if q['share'] < 0.30 else 'no'])
        print(name, flush=True)
    with open(out, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['convention', 'language', 'verse_ends', 'within', 'across', 'share_pct',
                    'below_30'])
        w.writerows(rows)


if __name__ == '__main__':
    main()
