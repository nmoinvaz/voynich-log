"""Compare T931's tables and stated figures, and the gate's saved tables, with the T1541 recount."""
import collections
import csv
import math
import os
from fractions import Fraction

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T931 = 'results/t931/'
MINE = 'results/t1541/recount/'
ADMITTED_HERNE = ('H1', 'H2', 'H3', 'H4', 'H5', 'H7', 'H9', 'H11', 'H12', 'H13')
out = []


def lines(path):
    with open(os.path.join(ROOT, path), encoding='utf-8') as f:
        return f.read().split('\n')


def table(path):
    """[(line number, row dict)] of a CSV file."""
    with open(os.path.join(ROOT, path), encoding='utf-8', newline='') as f:
        reader = csv.DictReader(f)
        return [(reader.line_num, r) for r in reader]


def add(name, target, got, tolerance='exact', ok=None, at=''):
    ok = str(target) == str(got) if ok is None else ok
    out.append([name, target, got, tolerance, 'yes' if ok else f'NO {at}'.strip()])


def draw_tolerance(a, b, n):
    """4 standard errors of the difference between two counts out of n, plus half a unit."""
    if a in (0, n) or b in (0, n):
        p = (a + b + 1) / (2 * n + 2)
        se_a = se_b = math.sqrt(p * (1 - p) / n)
    else:
        se_a, se_b = (math.sqrt(x / n * (1 - x / n) / n) for x in (a, b))
    return 4 * n * math.hypot(se_a, se_b) + 0.5


def compare_rows(name, keys, draws=()):
    theirs, mine = table(T931 + name), table(MINE + name)
    index = {tuple(r[k] for k in keys): r for _, r in mine}
    for n, r in theirs:
        key = tuple(r[k] for k in keys)
        got = index.get(key, {})
        cols = [c for c in r if c not in draws]
        add(f"{name} {' '.join(key)}", '|'.join(r[c] for c in cols), '|'.join(got.get(c, 'absent') for c in cols),
            at=f'{T931}{name}:{n}')
        for c in draws:
            a, b = int(r[c]), int(got[c])
            tol = draw_tolerance(a, b, 20)
            add(f"{name} {' '.join(key)} {c}", a, b, f'{tol:.2f}', abs(a - b) <= tol, f'{T931}{name}:{n}')
    add(f'{name} row count and order', len(theirs), len(mine),
        ok=[tuple(r[k] for k in keys) for _, r in theirs] == [tuple(r[k] for k in keys) for _, r in mine])


def markdown_rows(path, heading):
    text = lines(path)
    start = next(i for i, x in enumerate(text) if x.startswith(heading))
    rows = []
    for n, x in enumerate(text[start + 1:], start + 2):
        if x.startswith('## '):
            break
        if x.startswith('|') and not x.startswith('|---'):
            rows.append((n, [c.strip().replace('\u2212', '-') for c in x.strip().strip('|').split('|')]))
    return rows[1:]


def gate_tables():
    screen = {r['id']: r for _, r in table(MINE + 'screen.csv')}
    path = 'results/t652/candidates.md'
    for heading, fields in (('## Physical', ('physical', 'first', 'later', 'marked', 'guessed', 'removed', 'empty')),
                            ('## Power', ('later', 'eligible', 'low', 'low_z', 'high', 'high_z', 'false', 'found',
                                          'power', 'admit'))):
        for n, row in markdown_rows(path, heading):
            want = ['-' if c == '\u2014' else c for c in row[1:]]
            got = [screen[row[0]][f] for f in fields]
            add(f'T652 {heading[3:].lower()} {row[0]}', '|'.join(want), '|'.join(got), at=f'{path}:{n}')
    path = 'results/t652/t652.md'
    mine = {(r['id'], r['lines'], r['letter']): r for _, r in table(MINE + 'openings.csv')}
    rows = markdown_rows(path, '## Openings')
    for n, row in rows:
        got = mine.get(tuple(row[:3]))
        add(f"T652 openings {' '.join(row[:3])}", '|'.join(row[3:]),
            '|'.join(list(got.values())[3:]) if got else 'absent', at=f'{path}:{n}')
    add('T652 openings row count', len(rows), len(mine))
    adjacent = {r['id']: r for _, r in table(MINE + 'adjacency.csv')}
    for n, row in markdown_rows(path, '## Adjacent'):
        add(f'T652 adjacency {row[0]} (not deciding)', '|'.join(row[1:]),
            '|'.join(list(adjacent[row[0]].values())[1:]), at=f'{path}:{n}')
    for theirs, ours in (('transitions.csv', 'transitions.csv'), ('changes.csv', 't929_changes.csv')):
        a = [tuple(r.values()) for _, r in table('results/t929/' + theirs)]
        b = [tuple(r.values()) for _, r in table(MINE + ours)]
        add(f'T929 {theirs} rows', len(a), len(b))
        add(f'T929 {theirs} rows equal as a multiset', len(a),
            sum((collections.Counter(a) & collections.Counter(b)).values()))
    summary = {r['id']: r for _, r in table(MINE + 't929_summary.csv')}
    for n, r in table('results/t929/summary.csv'):
        got = summary[r['id']]
        numbers = [k for k in got if k not in ('share', 'crossing', 'within_limit')]
        add(f"T929 summary {r['id']}", '|'.join(r[k] for k in numbers), '|'.join(got[k] for k in numbers),
            at=f'results/t929/summary.csv:{n}')
        add(f"T929 summary {r['id']} share", r['share'], f"{100 * float(got['share']):.6f}%",
            'last printed digit', abs(float(r['share'].rstrip('%')) - 100 * float(got['share'])) <= 1e-4,
            f'results/t929/summary.csv:{n}')


def stated():
    letters = [r for _, r in table(MINE + 'letters.csv')]
    witnesses = [r for _, r in table(MINE + 'witnesses.csv')]
    gate = [r for _, r in table(MINE + 'gate.csv')]
    call = table(MINE + 'call.csv')[0][1]
    readme = lines(T931 + 'README.md')
    findings = lines('findings.csv')
    f_line = next(i for i, x in enumerate(findings, 1) if x.startswith('F1020,'))

    def at(needle):
        return f"{T931}README.md:{next(i for i, x in enumerate(readme, 1) if needle in x)}"

    def claim(name, want, got, needle):
        add(name, want, got, at=at(needle))

    totals = {s: sum(int(r[s + '_lines']) for r in witnesses) for s in ('pooled', 'own')}
    eligible = {s: [r for r in letters if r[s + '_call'] != 'out'] for s in ('pooled', 'own')}
    claim('README retained later lines pooled', 84556, totals['pooled'], '| Retained later lines')
    claim('README retained later lines own', 84455, totals['own'], '| Retained later lines')
    for s, n_el, n_sd, n_hi, n_lo, herne, where, h7 in (
            ('pooled', 420, 17, 0, 1, '1.575', 'H12 k', ('36', '25.980', '1.386')),
            ('own', 418, 25, 0, 1, '1.583', 'H4 j', ('16', '23.433', '0.683'))):
        rows = eligible[s]
        claim(f'README eligible rows {s}', n_el, len(rows), '| Eligible manuscript')
        claim(f'README letters at five SD {s}', n_sd, sum(r[s + '_sd_bar'] != '-' for r in rows), '| Letters at least')
        claim(f'README both excess tests {s}', n_hi, sum(r[s + '_call'] == 'high' for r in rows), 'both excess')
        claim(f'README both shortage tests {s}', n_lo, sum(r[s + '_call'] == 'low' for r in rows), 'both shortage')
        claim(f'README manuscripts with both {s}', 0, sum(int(r[s + '_both']) for r in witnesses), 'both kinds')
        top = max((r for r in rows if r['id'] in ADMITTED_HERNE), key=lambda r: float(r[s + '_ratio']))
        claim(f'README largest Herne ratio {s}', f'{herne} ({where})',
              f"{float(top[s + '_ratio']):.3f} ({top['id']} {top['letter']})", '| Largest Herne')
        k = next(r for r in letters if (r['id'], r['letter']) == ('H7', 'k'))
        claim(f'README H7 k openings {s}', h7[0], k[s + '_open'], '| H7 k openings')
        claim(f'README H7 k expected {s}', h7[1], f"{float(k[s + '_expected']):.3f}", '| H7 k expected')
        claim(f'README H7 k ratio {s}', h7[2], f"{float(k[s + '_ratio']):.3f}", '| H7 k ratio')
        top = max(rows, key=lambda r: float(r[s + '_ratio']))
        claim(f'largest O/E overall {s}', '1.669 (P1 l)',
              f"{float(top[s + '_ratio']):.3f} ({top['id']} {top['letter']})", 'remained 1.669')
    own = eligible['own']
    claim('README no own letter reaches 2.4', 0, sum(r['own_ratio_bar'] == 'high' for r in own), 'letter reached 2.4')
    claim('README full shortage rule, own', 'P1 b',
          ', '.join(f"{r['id']} {r['letter']}" for r in own if r['own_call'] == 'low'), 'full shortage rule')
    gone = [f"{r['id']} {r['letter']}" for r in letters if r['own_call'] == 'out']
    claim('README letters below the minimum', 'H2 r, H2 \ua75f', ', '.join(gone), 'dropped below')
    claim('README new eligible letters', 0, sum(r['pooled_call'] == 'out' for r in letters), 'letter became eligible')
    both = [r for r in letters if 'out' not in (r['pooled_call'], r['own_call'])]
    down = [f"{r['id']} {r['letter']}" for r in both if r['pooled_ratio_bar'] != 'low' and r['own_ratio_bar'] == 'low']
    up = [f"{r['id']} {r['letter']}" for r in both if r['pooled_ratio_bar'] == 'low' and r['own_ratio_bar'] != 'low']
    claim('README crossed below 0.4', 'B2 r', ', '.join(down), 'crossed below')
    claim('README moved above 0.4', 'H1 \ua75f', ', '.join(up), 'moved above it')
    moved = [r for r in both if f"{r['id']} {r['letter']}" in down + up]
    claim('README those two met five SD', 0,
          sum(r[s + '_sd_bar'] != '-' for r in moved for s in ('pooled', 'own')), 'Neither met')
    alone = [r for r in both if r['pooled_ratio_bar'] == r['own_ratio_bar']]
    claim('README gained the five-SD flag alone', 9,
          sum(r['pooled_sd_bar'] == '-' and r['own_sd_bar'] != '-' for r in alone), 'Nine letters gained')
    claim('README lost the five-SD flag alone', 1,
          sum(r['pooled_sd_bar'] != '-' and r['own_sd_bar'] == '-' for r in alone), 'Nine letters gained')
    top = max(both, key=lambda r: abs(float(r['own_ratio']) - float(r['pooled_ratio'])))
    claim('README largest absolute ratio change', 'H7 k', f"{top['id']} {top['letter']}", 'largest absolute ratio')
    claim('README false pairs', '0 / 420',
          f"{sum(int(r['false_pairs']) for r in gate)} / {20 * len(gate)}", '| False pairs')
    claim('README plants recovered', '420 / 420',
          f"{sum(int(r['recovered']) for r in gate)} / {20 * len(gate)}", '| Both planted')
    claim('README smallest retained sample', 1018, min(int(r['later']) for r in gate), '| Smallest retained')
    shares = [r for _, r in table(MINE + 't929_summary.csv') if r['pool'] == 'Herne' and float(r['share']) > 0.05]
    claim('README Herne manuscripts moved over 5%', 6, len(shares), 'six Herne')

    ev = f'findings.csv:{f_line}'
    add('F1020 witnesses with the pattern, own', 0, int(call['both']), at=ev)
    add('F1020 witnesses with the pattern, pooled', 0, sum(int(r['pooled_both']) for r in witnesses), at=ev)
    add('F1020 witnesses', 21, int(call['witnesses']), at=ev)
    add('F1020 verdict', 'supported', call['decision'], at=ev)
    add('F1020 H7 k ratios', '1.386 to .683', ' to '.join(
        f"{float(k[s + '_ratio']):.3f}".removeprefix('0') for k in letters if (k['id'], k['letter']) == ('H7', 'k')
        for s in ('pooled', 'own')), at=ev)
    add('F1020 only P1 b meets the full low rule', 'P1 b',
        ', '.join(f"{r['id']} {r['letter']}" for r in own if r['own_call'] == 'low'), at=ev)
    add('F1020 H2 r and one other letter drop', 2, len([g for g in gone if g.startswith('H2 ')]), at=ev)
    for name, want, got in (('later lines', '84,455 vs 84,556', f"{totals['own']:,} vs {totals['pooled']:,}"),
                            ('eligible rows', '418 vs 420', f"{len(eligible['own'])} vs {len(eligible['pooled'])}")):
        add(f'F1020 {name}', want, got, at=ev)


def margin():
    """Issue 534's screen: first-to-second moves enough to lift an eligible letter to 2.4 at fixed E."""
    moves = {r['id']: int(r['first_to_second']) for _, r in table(MINE + 't929_summary.csv')}
    need = collections.defaultdict(dict)
    for _, r in table(MINE + 'letters.csv'):
        if r['pooled_call'] != 'out':
            expected = Fraction(r['pooled_expected'])
            need[r['id']][r['letter']] = math.ceil(Fraction(12, 5) * expected) - int(r['pooled_open'])
    allowed = [w for w in ADMITTED_HERNE if min(need[w].values()) <= moves[w]]
    at = f"findings.csv:{next(i for i, x in enumerate(lines('findings.csv'), 1) if x.startswith('F1020,'))}"
    add('F1020 caveat: Herne witnesses where the margin screen allows a crossing (not deciding)', 10,
        len(allowed), at=at)
    for w, need_stated, moves_stated in (('H2', 18, 116), ('H9', 17, 104)):
        add(f'issue 534 {w} r openings needed (not deciding)', need_stated, need[w]['r'], at='issue 534')
        add(f'issue 534 {w} first-to-second moves (not deciding)', moves_stated, moves[w], at='issue 534')


compare_rows('witnesses.csv', ['id'])
compare_rows('letters.csv', ['id', 'letter'])
compare_rows('changes.csv', ['id', 'letter'])
compare_rows('gate.csv', ['id'], draws=('false_pairs', 'recovered'))
compare_rows('call.csv', ['witnesses'])
stated()
margin()
gate_tables()
with open(os.path.join(ROOT, 'results/t1541/checks.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, lineterminator='\n')
    w.writerow(['name', 'T931', 'recount', 'tolerance', 'pass'])
    w.writerows(out)
failed = [r for r in out if r[-1] != 'yes']
print(len(out), 'checks,', len(failed), 'fail')
for r in failed[:30]:
    print(r)
