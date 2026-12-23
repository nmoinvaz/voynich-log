"""Judge a T1257 run against T660's tables. Usage: t1257_compare.py WT RUN [--negative]"""
import argparse, csv, math, re, sys
from fractions import Fraction
from pathlib import Path


def published(wt):
    """(exact, draws): key -> (published text, file:line)."""
    exact, draws = {}, {}
    title, path = None, 'results/t660/t660.md'
    for number, line in enumerate((wt / path).read_text(encoding='utf-8').splitlines(), 1):
        if line.startswith('## '):
            title = line[3:]
            continue
        c = [x.strip() for x in line.strip().strip('|').split('|')]
        if not line.startswith('|') or c[0] in ('Section', 'Reading') or set(c[0]) <= set('-'):
            continue
        where = f'{path}:{number}'
        if title.startswith(('Gallows-opening', 'Page pool')):
            pool = 'page' if title.startswith('Page') else 'type'
            sec, kind, reading = c[:3]
            fields = dict(zip(('line_pairs', 'O', 'E', 'O/E', 'p') if pool == 'type' else ('O', 'E', 'O/E', 'p'), c[3:]))
            for field, value in fields.items():
                if value != '-':
                    (draws if field == 'p' else exact)[('cell', reading, sec, pool, kind, field)] = (value, where)
        elif title == 'Text size':
            for field, value in zip(('lines', 'paragraphs', 'gallows'), c[2:]):
                exact[('size', c[0], c[1], '-', '-', field)] = (value, where)
        elif title.startswith('Controls'):
            reading, sec, pool, kind, movable, e = c[:6]
            exact[('cell', reading, sec, pool, '-', 'movable')] = (movable, where)
            exact.setdefault(('cell', reading, sec, pool, kind, 'E'), (e, where))
    path = 'results/t660/adapter_controls.md'
    for number, line in enumerate((wt / path).read_text(encoding='utf-8').splitlines(), 1):
        c = [x.strip() for x in line.strip().strip('|').split('|')]
        if len(c) == 4 and c[2].isdigit():
            ref = {'ZL': 'ZL3b'}.get(c[0], c[0])
            exact[('adapter', ref, '-', '-', c[1], 'tokens')] = (c[2], f'{path}:{number}')
            exact[('adapter', ref, '-', '-', c[1], 'identity')] = (c[3], f'{path}:{number}')
    path = 'results/t660/plan.md'
    for number, line in enumerate((wt / path).read_text(encoding='utf-8').splitlines(), 1):
        m = re.search(r'\(([\d,]+) tokens, ([\d,]+) lost\)', line)
        if m:
            for field, value in (('tokens', m[1]), ('lost', m[2])):
                exact[('adapter', 'GC2a', '-', '-', '-', field)] = (value.replace(',', ''), f'{path}:{number}')
    return exact, draws


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('wt', type=Path)
    ap.add_argument('run', type=Path)
    ap.add_argument('--negative', action='store_true', help='shift every published value; all must fail')
    args = ap.parse_args()
    with open(args.run / 'values.csv', encoding='utf-8') as fh:
        mine = {tuple(r[:6]): r[6] for r in list(csv.reader(fh))[1:]}
    exact, draws = published(args.wt)
    rows = []
    for key, (value, where) in exact.items():
        if args.negative:
            value += '1'
        got = mine.get(key, 'missing')
        rows.append(('exact', *key, value, got, '', '', 'match' if got == value else 'FAIL', where))
    for key, (value, where) in draws.items():
        p = Fraction(value) + (Fraction(1, 10) if args.negative else 0)
        base = key[:5]
        n = int(mine[base + ('draws',)])
        q = Fraction(int(mine[base + ('hits',)]), n)
        centre = (1 + 2000 * q) / 2001
        var = 2000 * q * (1 - q) / Fraction(2001 ** 2)
        ok = (p - centre) ** 2 <= 9 * var if q else abs(p - centre) <= Fraction(5, 10 ** 6)
        rows.append(('draw', *key, f'{float(p):.5f}', f'{float(centre):.5f}', f'{3 * math.sqrt(var):.5f}',
                     mine[base + ('p_first_batch',)], 'match' if ok else 'FAIL', where))
    fails = sum(r[-2] == 'FAIL' for r in rows)
    counts = f'exact {len(exact)}, draw {len(draws)}, failing {fails}'
    if args.negative:
        print('negative control:', counts)
        sys.exit(0 if fails == len(rows) else 1)
    with open(args.run / 'checks.csv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(('kind', 'table', 'reading', 'section', 'pool', 'pairs', 'field', 'published', 'mine',
                    'tolerance', 'own_2000_draw_p', 'result', 'source'))
        w.writerows(rows)
    print(counts)
    for r in rows:
        if r[-2] == 'FAIL':
            print(','.join(map(str, r)))


if __name__ == '__main__':
    main()
