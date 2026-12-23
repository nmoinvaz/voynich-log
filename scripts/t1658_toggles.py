#!/usr/bin/env python3
"""Effect of each unstated convention: one change at a time from the adopted set, no permutations."""
import csv, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1658_recount as rc  # noqa: E402

TOGGLES = [('adopted', {}), ('twin', {'twin': 'one'}), ('twin', {'twin': 'all'}),
           ('forecast', {'forecast': 'blind'}), ('lt_tilde', {'lt_tilde': 'join'}),
           ('space', {'space': 'split'}), ('pages', {'pages': 'rv'}), ('bingap', {'bingap': 'unstrat'})]


def main():
    dl, out = sys.argv[1], sys.argv[2]
    rc.low_priority()
    with open(os.path.join(out, 'toggles.csv'), 'w', newline='') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(['toggle', 'value', 'lines', 'pairs', 'sh', 'ch', 'q_sh', 'q_ch', 'unstrat', 'strat',
                    'share', 'forecast', 'bin1_word'])
        for name, change in TOGGLES:
            o = dict(rc.OPTIONS, **change)
            r, _, _ = rc.run(os.path.join(dl, 'ivtff', 'IT2a-n.txt'), o, full=False)
            a = r['all']
            w.writerow([name, ';'.join(change.values()), r['lines'], r['pairs'], a['sh'], a['ch'], a['q_sh'],
                        a['q_ch'], f"{a['unstrat']:+.2f}", f"{a['strat']:+.2f}", f"{a['share']:.3f}",
                        f"{r['forecast']['share']:.3f}", f"{r['by_bin']['bin'][0]:+.2f}"])


if __name__ == '__main__':
    main()
