"""Diagnostic run after the recount: T834's own reader and calibration, imported read-only.
Usage: t1116_hashseed.py DL OUTDIR"""
import csv
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import t1116_recount as R

ROWS = [(r, f, s, g) for r, f in R.READINGS for s, g in ((-1, 'plant-short'), (1, 'plant-long'))]


def load(dl, name):
    import t834_menzerath as T
    with open(os.path.join(dl, name), encoding='utf-8') as f:
        return T, T.parse(f.read())


def child(dl):
    for reading, name, sign, gate in ROWS:
        T, paras = load(dl, name)
        x, y, s, n, m = T.arr(T.units(paras))
        print(reading, gate, f'{T.calibrate(x, y, n, m, s, sign, f"{reading}:{gate}"):.6f}')


def units_check(dl):
    """Paragraph by paragraph: stratum, words and glyph total of every paragraph with 10+ words."""
    opt = dict(R.OPT)
    opt.update(R.T834)
    for reading, name in R.READINGS:
        T, paras = load(dl, name)
        theirs = [(u['s'].replace('None', '?'), u['x'], round(u['y'] * u['x'])) for u in T.units(paras)]
        mine = [(f'{p[2]}|{p[3]}', len(p[4]), sum(p[4]))
                for p in R.paragraphs(os.path.join(dl, name), opt) if len(p[4]) >= 10]
        differ = sum(a != b for a, b in zip(theirs, mine)) + abs(len(theirs) - len(mine))
        yield [reading, len(theirs), len(mine), differ]


def main():
    R.below_normal()
    dl = sys.argv[1]
    if len(sys.argv) == 2:
        return child(dl)
    out = sys.argv[2]
    with open(os.path.join(out, 'units.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['reading', 't834_units', 'mine', 'differing'])
        w.writerows(units_check(dl))
    rows = []
    for seed in range(12):
        env = dict(os.environ, PYTHONHASHSEED=str(seed))
        text = subprocess.run([sys.executable, '-B', os.path.abspath(__file__), dl], env=env,
                              capture_output=True, text=True, check=True).stdout
        rows += [[seed] + line.split() for line in text.splitlines()]
    with open(os.path.join(out, 'hashseed.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['PYTHONHASHSEED', 'reading', 'gate', 'c'])
        w.writerows(rows)


if __name__ == '__main__':
    main()
