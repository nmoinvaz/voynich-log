"""Judge a recount against results/t058.md under the tolerances frozen in plan.md.

usage: t1599_compare.py TARGETMD RECOUNTJSON OUTCSV
"""
import csv, json, math, re, sys

HALF = {'within_excess': 0.0005, 'across_excess': 0.0005, 'share': 0.005}
PREFIX = {'within_excess': 'within', 'across_excess': 'across', 'share': 'share'}


def target(path):
    out = {}
    with open(path, encoding='utf-8') as f:
        for no, line in enumerate(f, 1):
            m = re.match(r'\| (\w+) \(([\d,]+) verse ends\) \| ([+-][\d.]+) \| '
                         r'([+-][\d.]+) \| (-?\d+)% \|', line)
            if m:
                out[m[1]] = {'line': no, 'verse_ends': int(m[2].replace(',', '')),
                             'within_excess': float(m[3]), 'across_excess': float(m[4]),
                             'share': int(m[5]) / 100}
    assert len(out) == 5, sorted(out)
    return out


def judge(t, r):
    rows = []
    for lang, want in t.items():
        got = r['languages'][lang]
        where = f"results/t058.md:{want['line']}"
        own = got['verse_ends']
        rows.append([lang, 'verse_ends', want['verse_ends'], own, '', '', 0,
                     own == want['verse_ends'], where])
        tol = {}
        for q in HALF:
            p = PREFIX[q]
            st, so = got[p + '_se_t'], got[p + '_se_o']
            tol[q] = 4 * math.hypot(st, so) + HALF[q]
            rows.append([lang, q, want[q], f'{got[q]:.5f}', f'{st:.5f}', f'{so:.5f}',
                         f'{tol[q]:.5f}', abs(want[q] - got[q]) <= tol[q], where])
        same = (got['share'] < 0.30) == (want['share'] < 0.30)
        rows.append([lang, 'share_below_30', want['share'] < 0.30, got['share'] < 0.30, '', '',
                     f"{tol['share']:.5f}", same or abs(got['share'] - 0.30) <= tol['share'], where])
    kept = sum(r['languages'][l]['share'] >= 0.30 for l in t)
    rows.append(['all', 'call_refuted', True, kept >= 3, '', '', 0, kept >= 3,
                 'results/t058.md:3'])
    return rows


def replay_fails(t, r):
    fails = []
    for lang, want in t.items():
        q = r['languages'][lang]['replay']
        for key, fmt in (('within_excess', '{:+.3f}'), ('across_excess', '{:+.3f}'),
                         ('share', '{:.0%}')):
            if fmt.format(q[key]) != fmt.format(want[key]):
                fails.append(f"{lang} {key} {fmt.format(q[key])} results/t058.md:{want['line']}")
    return fails


def main():
    t = target(sys.argv[1])
    with open(sys.argv[2], encoding='utf-8') as f:
        r = json.load(f)
    rows = judge(t, r)
    with open(sys.argv[3], 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['language', 'quantity', 'target', 'own', 'se_t', 'se_o', 'tolerance', 'pass',
                    'target_at'])
        w.writerows(rows)
    failed = [row for row in rows if not row[7]]
    print(f'deciding rows {len(rows)}, pass {len(rows) - len(failed)}')
    for row in failed:
        print('FAIL', row[0], row[1], 'target', row[2], 'own', row[3], 'tol', row[6], row[8])
    fails = replay_fails(t, r)
    print(f'replay of the reviewed draws: {15 - len(fails)} of 15 printed values identical', fails)
    moved = {l: dict(v) for l, v in t.items()}
    for row in rows:
        if row[1] in HALF:
            moved[row[0]][row[1]] += 2 * float(row[6])
    caught = sum(not row[7] for row in judge(moved, r) if row[1] in HALF)
    print(f'negative control: {caught} of 15 targets moved by two tolerances fail')


if __name__ == '__main__':
    main()
