"""T1462, exploratory: how far the random non-adjacent reference line moves T418e's "other" rows.
Usage: t1462_other.py DL OUT.csv"""
import csv, random, sys
from pathlib import Path

src = (Path(__file__).parent / 't1462_reviewed.py').read_text()
exec(src[:src.rindex('\nmain()')])

dl = Path(sys.argv[1]).expanduser()
rows = [['text', 'layout', 'draws', 'pairs_min', 'pairs_max', 'oe_mean', 'oe_sd', 'oe_min', 'oe_max']]
for t, f in (('ZL', 'ZL3b-n.txt'), ('IT2a', 'IT2a-n.txt')):
    text = load(dl / 'ivtff' / f)
    for lg in 'AB':
        L = [l for l in text if l['L'] == lg]
        got = [oe(collect(L, random.Random(f'T1462 o{r} {t} {lg}'))['other'], 200, random.Random(r),
                  lambda w: w[-1]) for r in range(40)]
        v = [g['oe'] for g in got]
        rows.append([t, lg, len(v), min(g['n'] for g in got), max(g['n'] for g in got), f'{mean(v):.4f}',
                     f'{psd(v):.4f}', f'{min(v):.4f}', f'{max(v):.4f}'])
with open(sys.argv[2], 'w', newline='') as out:
    csv.writer(out, lineterminator='\n').writerows(rows)
