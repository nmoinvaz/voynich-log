"""Compare t1197 values with T637's t637.md. Usage: t1197_compare.py WT RUN OUT.csv"""
import csv, sys
from pathlib import Path

DRAWN = {('t635', 'Null MI'): 'mean', ('t635', 'MI z'): 'z'}
HEADINGS = {'Word agreement': 'agree', 'GC losses': 'loss', 'GC opening shares': 'share',
            'Original first word': 'orig', 'T635 within': 't635'}


def cells(line):
    return [c.strip() for c in line.strip().strip('|').split('|')]


def published(path):
    """(table, row, col) -> (value, line number)."""
    out, table, head = {}, None, None
    for no, line in enumerate(path.read_text(encoding='utf-8').splitlines(), 1):
        if line.startswith('## '):
            table = next(v for k, v in HEADINGS.items() if line[3:].startswith(k))
            head = None
        if not line.startswith('|'):
            head = None
            continue
        row = cells(line)
        if head is None:
            head = row
            continue
        if set(line) <= set('|-: '):
            continue
        r = dict(zip(head, row))
        name, keys = table, 1
        if table == 'agree':
            key = f"{r['Reference']}|{r['Table']}"
            keys = 2
        elif table == 'loss':
            key = f"{r['Section']}|{r['Paragraph line']}"
            keys = 2
        elif table in ('share', 'orig'):
            key = f"{r['Section']}|{r['Lines']}|{r['Initial']}"
            keys = 3
        elif 'Above' in r:
            name, key, keys = 'pairs', f"{r['Section']}|{r['Above']}|{r['Below']}", 3
        else:
            key = r['Section']
        for col in head[keys:]:
            out[name, key, col] = (r[col], no)
    return out


def main(wt, run, dest):
    wt = Path(wt)
    with open(Path(run) / 'values.csv', newline='', encoding='utf-8') as fh:
        mine = {(r['table'], r['row'], r['col']): r['value'] for r in csv.DictReader(fh)}
    pub = published(wt / 'results/t637/t637.md')
    rows, fails = [], 0
    for key, (value, no) in pub.items():
        table, row, col = key
        got = mine.get(key, 'missing')
        kind, tol = 'exact', ''
        if (table, col) in DRAWN and got != 'missing':
            kind = 'draw'
            what = DRAWN[table, col]
            tol = 3 * float(mine['mc', row, what + '_se'])
            got = mine['mc', row, what]
            ok = abs(float(value) - float(got)) <= tol
            tol = f'{tol:.6f}'
        else:
            ok = value == got
        fails += not ok
        rows.append((f'results/t637/t637.md:{no}', table, row, col, kind, value, got, tol,
                     'ok' if ok else 'FAIL'))
    for name, col, want in (('unreadable', 'unreadable', '685'), ('tokens', 'tokens', '36663')):
        got = mine['control', 'GC', col]
        fails += got != want
        rows.append(('results/t442/t442b_map.md', 'control', 'GC', name, 'exact', want, got, '',
                     'ok' if got == want else 'FAIL'))
    extra = sorted(k for k in mine if k[0] in ('agree', 'loss', 'share', 'orig', 't635', 'pairs') and k not in pub)
    for k in extra:
        fails += 1
        rows.append(('results/t637/t637.md', *k, 'exact', 'missing', mine[k], '', 'FAIL'))
    with open(dest, 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(('file:line', 'table', 'row', 'column', 'kind', 't637', 't1197', 'tolerance', 'status'))
        w.writerows(rows)
    print(f'{len(rows)} checks, {fails} fail')
    for r in [r for r in rows if r[-1] == 'FAIL'][:60]:
        print(' ', *r)


if __name__ == '__main__':
    main(*sys.argv[1:4])
