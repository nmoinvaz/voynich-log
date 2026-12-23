"""T1500: compare T207's report table and F358 with the recount.
Usage: t1500_checks.py REPORT.md findings.csv recount.json other_loader.json OUT.csv"""
import csv, json, math, re, sys

N = 200
TEXTS = ('latin', 'timm', 'voynich_a', 'voynich_b')


def places(s):
    return len(s.split('.')[1]) if '.' in s else 0


def se(kind, part):
    m, s, o, z = part['null'], part['sd'], part['obs'], part['z']
    if kind == 'null':
        return s / math.sqrt(N)
    if kind == 'excess':
        return o * s / (m * m * math.sqrt(N))
    return math.sqrt((1 + z * z / 2) / N)


def main():
    report, findings, ours, other, dest = sys.argv[1:]
    ours, other = json.load(open(ours)), json.load(open(other))
    rows = []

    def exact(name, where, target, mine, alt):
        rows.append([name, where, target, mine, 'exact', 'yes', 'pass' if str(target) == str(mine) else 'FAIL', alt])

    def drawn(name, where, target, text, part, kind):
        p = ours[text][part]
        tol = 4 * math.sqrt(2) * se(kind, p) + 0.5 * 10 ** -places(target)
        rows.append([name, where, target, f'{p[kind]:.4f}', f'{tol:.4f}', 'yes',
                     'pass' if abs(float(target) - p[kind]) <= tol else 'FAIL', f'{other[text][part][kind]:.4f}'])

    table = []
    for n, line in enumerate(open(report, encoding='utf-8'), 1):
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if line.startswith('|') and len(cells) == 9 and cells[1].isdigit():
            table.append((n, cells))
        if len(table) == 4:
            break
    for text, (n, c) in zip(TEXTS, table):
        where = f'results/t207_208.md:{n}'
        exact(f'{text} turns', where, int(c[1]), ours[text]['turns'], other[text]['turns'])
        for part, i in (('exact', 2), ('variant', 5)):
            obs, null = c[i].split(' / ')
            exact(f'{text} {part} observed', where, int(obs), ours[text][part]['obs'], other[text][part]['obs'])
            drawn(f'{text} {part} null mean', where, null, text, part, 'null')
            drawn(f'{text} {part} excess', where, c[i + 1], text, part, 'excess')
            drawn(f'{text} {part} z', where, c[i + 2], text, part, 'z')
        exact(f'{text} reading', where, c[8], ours[text]['reading'], other[text]['reading'])

    for n, line in enumerate(open(findings, encoding='utf-8'), 1):
        if line.startswith('F358,'):
            break
    row = next(csv.reader([line]))
    where = f'findings.csv:{n}'
    logged = ' '.join(row[4:7])
    values = [  # quoted string, text, part, kind
        ('+0.93', 'timm', 'exact', 'excess'), ('+0.25', 'timm', 'variant', 'excess'),
        ('+0.73', 'latin', 'exact', 'excess'), ('+0.11', 'latin', 'variant', 'excess'),
        ('+0.02', 'voynich_b', 'exact', 'excess'), ('0.3', 'voynich_b', 'exact', 'z'),
        ('+0.19', 'voynich_a', 'exact', 'excess'), ('3.4', 'voynich_a', 'exact', 'z'),
        ('33.2', 'latin', 'exact', 'z'), ('3.7', 'latin', 'variant', 'z'),
        ('14.3', 'timm', 'exact', 'z'), ('6.9', 'timm', 'variant', 'z'),
        ('.06', 'voynich_a', 'variant', 'excess'), ('1.2', 'voynich_a', 'variant', 'z'),
        ('-.00', 'voynich_b', 'variant', 'excess')]
    for s, text, part, kind in values:
        assert s.lstrip('+').lstrip('0') in logged, s
        drawn(f'F358 {text} {part} {kind}', where, s, text, part, kind)
    for text, turns in zip(TEXTS, re.findall(r'(\d+) turns', row[5])):
        exact(f'F358 {text} turns', where, int(turns), ours[text]['turns'], other[text]['turns'])

    gate = 'pass' if ours['latin']['reading'] == 'topical' and ours['timm']['reading'] == 'copying' else 'control-failed'
    alt = 'pass' if other['latin']['reading'] == 'topical' and other['timm']['reading'] == 'copying' else 'control-failed'
    exact('control gate', where, row[3], gate, alt)

    with open(dest, 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['name', 'where', 't207', 'recount', 'tolerance', 'deciding', 'pass', 'braces_deleted'])
        w.writerows(rows)
    bad = [r for r in rows if r[6] != 'pass']
    print(len(rows), 'rows', len(bad), 'fail')
    for r in bad:
        print(r)


if __name__ == '__main__':
    main()
