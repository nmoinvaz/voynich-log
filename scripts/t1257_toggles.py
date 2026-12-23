"""Effect of each unstated step. Usage: t1257_toggles.py DL WT OUT"""
import csv, subprocess, sys, tempfile
from pathlib import Path

from_here = Path(__file__).resolve().parent
sys.path.insert(0, str(from_here))
from t1257_compare import published

STEPS = [
    ('pages', 'all', 'Only f<n>r/v pages are read, so fRos is skipped', 'nulls_hapax_confirm.py lines_from'),
    ('start', 'pct', 'A paragraph starts at <%>, an @ locator or a page change', 'lines_from, t325 build'),
    ('carry', '1', "A line with no readable word is dropped with its paragraph start", 'lines_from'),
    ('gaps', 'join', '<-> splits words', 'lines_from'),
    ('tilde', 'split', '<~> is removed as a tag, joining two words', 'lines_from'),
    ('apos', 'drop', "A word with an apostrophe is unreadable", 'lines_from'),
    ('zl_word', 'noq', 'ZL and IT2a words must be [a-z]+', 'lines_from'),
    ('gc_space', 'keep', 'Whitespace inside a GC word is removed before conversion', 't442_ivtff render'),
    ('roles', 'only-first-second-last', 'Roles are taken in the order only, first, last, second, middle',
     "T636 plan; t636_roles role (T660's plan does not say)"),
    ('adjacent', 'file', 'Kept lines are consecutive even across a dropped line', 't586 pairs'),
    ('benched', 'no', 'Benched gallows (ckh cth cph cfh) count as gallows', 't586 GAL'),
]


def main():
    dl, wt, out = (Path(a) for a in sys.argv[1:4])
    exact, _ = published(wt)
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        for i, (key, other, taken, source) in enumerate([('none', '', 'All conventions as taken', '-')] + STEPS):
            run = Path(tmp) / str(i)
            sets = [] if key == 'none' else ['--set', f'{key}={other}']
            subprocess.run([sys.executable, '-I', '-B', str(from_here / 't1257_recount.py'), str(dl), str(wt),
                            str(run), '--batches', '1', *sets], check=True)
            with open(run / 'values.csv', encoding='utf-8') as fh:
                mine = {tuple(r[:6]): r[6] for r in list(csv.reader(fh))[1:]}
            fails = sum(mine.get(k) != v for k, (v, _) in exact.items())
            a = ['/'.join((mine[('cell', r, 'A', 'type', 'within', 'O')], mine[('cell', r, 'A', 'type', 'within', 'O/E')]))
                 for r in ('ZL3b', 'IT2a', 'GC2a')]
            rows.append((taken, source, f'{key}={other}' if other else '-', fails, len(exact), *a))
            print(rows[-1], flush=True)
    with open(out / 'unstated.csv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(('convention_taken', 'taken_from', 'alternative', 'exact_failing', 'exact_total',
                    'A_within_O/OE_ZL3b', 'A_within_O/OE_IT2a', 'A_within_O/OE_GC2a'))
        w.writerows(rows)


if __name__ == '__main__':
    main()
