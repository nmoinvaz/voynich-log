"""Compare the recount with T665's report, its gate and observed records and T658's tables. Usage: REPO"""
import csv, json, sys
from math import comb, sqrt
from pathlib import Path

repo = Path(sys.argv[1])
own = json.loads((repo / 'results/t1350/recount.json').read_text())
T665, T658 = repo / 'results/t665', repo / 'results/t658'
NAME = {'X': 'other', 'C': 'ch', 'H': 'sh'}
rows = []

def add(name, theirs, mine, tol='exact', deciding=True, ok=None):
    if ok is None:
        ok = str(theirs) == str(mine)
    rows.append([name, theirs, mine, tol, 'yes' if deciding else 'no', ok if ok == 'n/a' else 'yes' if ok else 'no'])

def cells(line):
    return [c.strip() for c in line.split('|')[1:-1]]

def num(s):
    return s.replace(',', '')

def report_table(path, first):
    """Rows of the markdown table whose header starts with the given cells."""
    lines = path.read_text().splitlines()
    i = next(i for i, l in enumerate(lines) if l.startswith(first))
    out = []
    for l in lines[i + 2:]:
        if not l.startswith('|'):
            break
        out.append(cells(l))
    return out

def powered_se(detected):
    var = 0.0
    for _, k in detected:
        q = k / 20
        p = sum(comb(20, n) * q ** n * (1 - q) ** (20 - n) for n in range(16, 21))
        var += p * (1 - p)
    return sqrt(var)

def add_powered(name, theirs, mine, detected):
    se = powered_se(detected)
    tol = 4 * sqrt(2) * se + .5
    add(name, theirs, mine, f'{tol:.2f}', ok=abs(int(theirs) - mine) <= tol)

def add_clean(name, theirs, mine):
    var = sum(20 * f * (1 - f) for f in (theirs / 20, mine / 20))
    tol = 4 * sqrt(var) + .5
    add(name, theirs, mine, f'{tol:.2f}', ok=abs(theirs - mine) <= tol)

def pair_table(path, title):
    text = path.read_text().split(f'\n## {title}\n')[1].split('\n## ')[0]
    out = {}
    for l in text.splitlines():
        c = cells(l) if l.startswith('|') else []
        if len(c) == 12 and c[2].isdigit():
            out[c[0], c[1]] = c
    return out

def compare_pairs(label, path, title, mine):
    theirs = pair_table(path, title)
    got = {(NAME.get(a, a), NAME.get(b, b)): r for r in mine['pairs'] for a, b in [r['pair']]}
    bad = []
    for k in sorted(set(theirs) | set(got)):
        t, r = theirs.get(k), got.get(k)
        if (not t or not r or int(t[2]) != r['obs'] or t[3] != f"{r['mean']:.6f}"
                or t[7] != f"{r['p']:.8g}" or (t[9] == 'yes') != r['passed']):
            bad.append(f'{k[0]}>{k[1]}')
    add(f'{label} pair table: observed, mean, p, call', f'{len(theirs)} pairs',
        f'{len(got) - len(bad)} match' + (f'; differ: {" ".join(bad[:8])}' if bad else ''),
        'printed digits', ok=not bad and len(theirs) == len(got))

gate_rows = {c[0]: c for c in report_table(T665 / 'plan.md', '| ID | Language | Blocks')}
report = {c[0]: c for c in report_table(T665 / 't665.md', '| ID | Language | Lines')}
printed = {c[0]: c for c in report_table(T665 / 'summary.md', '| ID | Language')}
desc = {c[0]: c for c in report_table(T665 / 't665.md', '| Text | Eligible')}
assert len(gate_rows) == len(report) == len(printed) == 21 and len(desc) == 11

passing, shares = [], []
for key, m in own['texts'].items():
    g, r, s = gate_rows[key], report[key], printed[key]
    add(f'{key} blocks', g[2], m['blocks'])
    add(f'{key} lines', g[3], m['lines'])
    add(f'{key} lines (report, summary)', f'{num(r[2])} {s[2]}', f"{m['lines']} {m['lines']}")
    add(f'{key} eligible', f'{g[4]} {r[3]} {s[3]}', ' '.join([str(m['eligible'])] * 3))
    add_clean(f'{key} clean shuffles', int(g[5].split('/')[0]), m['clean'])
    add_powered(f'{key} powered pairs', g[6], m['powered'], m['detected'])
    add(f'{key} powered (report, summary)', f'{r[4]} {s[4]}', f'{g[6]} {g[6]}')
    add(f'{key} gate call', g[7], 'pass' if m['passed'] else 'set aside')
    record = json.loads((T665 / 'gate' / f'{key}.json').read_text())
    add(f'{key} opening classes', ' '.join(record['classes']), ' '.join(m['classes']))
    if not m['passed']:
        add(f'{key} not scored', r[5], 'set aside')
        continue
    passing.append(key)
    o = m['observed']
    add(f'{key} excess', f'{r[5]} {s[5]}', f"{o['excess']} {o['excess']}")
    add(f'{key} O/E range of excesses', s[6], '—' if not o['excess'] else 'some')
    add(f'{key} deficits', f'{r[6]} {s[7]}', f"{o['deficits']} {o['deficits']}")
    add(f'{key} kept deficits', f'{r[7]} {s[8]}', f"{o['kept']} {o['kept']}")
    compare_pairs(key, T665 / 'observed' / f'{key}.md', key, o)

v = own['voynich']
for key in passing + ['ZL3b (T658)']:
    d = desc[key]
    o, n = (v['ZL3b'], v['eligible']) if key.startswith('ZL') else (own['texts'][key]['observed'],
                                                                   own['texts'][key]['eligible'])
    add(f'{key} raw table eligible', d[1], n)
    add(f'{key} raw p < .05', d[2], o['raw05'])
    add(f'{key} smallest p', d[3], f"{o['min_p']:.3g}", ok=float(d[3]) == float(f"{o['min_p']:.3g}"))
    add(f'{key} smallest-p pair', d[4], '→'.join(NAME.get(x, x) for x in o['min_pair']))
    digits = len(d[5].split('.')[1])
    add(f'{key} smallest-p O/E', d[5], f"{o['min_oe']:.{digits}f}")
    share = 100 * o['raw05'] / n
    if not key.startswith('ZL'):
        shares.append(share)

zl = v['ZL3b']
power = (T658 / 'tables.md').read_text().split('## ZL single-pair controls')[1].split('\n## ')[0]
theirs_powered = sum(int(c[5]) >= 16 for c in (cells(l) for l in power.splitlines() if l.startswith('|'))
                     if len(c) == 7 and '→' in c[0])
add('ZL3b paragraphs (report)', 712, v['blocks'])
add('ZL3b lines (report)', 4023, v['lines'])
add('ZL3b eligible', 89, v['eligible'])
add_powered('ZL3b powered pairs (F774: 51)', theirs_powered, v['powered'], v['detected'])
add('ZL3b passing excesses', 10, zl['excess'])
add('ZL3b passing deficits', 4, zl['deficits'])
add('ZL3b deficits displaced', 4, zl['deficits'] - zl['kept'])
add('ZL3b share raw p < .05 (percent)', '30.3', f"{100 * zl['raw05'] / v['eligible']:.1f}")
add('replicated ZL3b and GC2a, before displacement', 10, v['same_before'])
add('replicated ZL3b and GC2a, after displacement', 7, v['replicated'])
add('q above ch, forward/reverse, ZL3b', '63/23', '/'.join(map(str, v['baseline']['ZL3b'])))
add('q above ch, forward/reverse, GC2a', '62/25', '/'.join(map(str, v['baseline']['GC2a'])))
for name in ('ZL3b', 'GC2a', 'IT2a'):
    compare_pairs(name, T658 / 'tables.md', name, v[name])

powered = [own['texts'][k]['powered'] for k in passing]
aside = [k for k in own['texts'] if k not in passing]
add('passing manuscripts', 'F1 D3 H1 H3 H4 H5 H7 H11 H12 H13', ' '.join(passing))
add('F774 powered pairs range, passing texts', '27-116', f'{min(powered)}-{max(powered)}')
add('F774 raw p share range (percent)', '3.0-7.6', f'{min(shares):.1f}-{max(shares):.1f}')
low = [own['texts'][k]['powered'] for k in aside]
add('F774 set aside', 11, len(aside))
add('F774 powered pairs range, set aside', '2-15', f'{min(low)}-{max(low)}')
add('F774 every text under 1800 lines set aside', 'yes',
    'yes' if all(k in aside for k, m in own['texts'].items() if m['lines'] < 1800) else 'no')
latin = [k for k in own['texts'] if gate_rows[k][1] == 'Latin']
add('F774 all five Latin set aside', '5 of 5', f'{sum(k in aside for k in latin)} of {len(latin)}')
counts = [own['texts'][k]['observed']['excess'] for k in passing]
call = ('Untestable' if not counts else 'Ordinary-like' if 4 * sum(c >= 7 for c in counts) >= len(counts)
        else 'Unusual' if all(c < 3 for c in counts) else 'Mixed')
add('call', 'Unusual', call)

lines = [own['texts'][k]['lines'] for k in passing]
add('beside: scored texts, lines', '2252-11626', f'{min(lines)}-{max(lines)}', deciding=False)
add('beside: size against ZL3b', '0.56-2.9', f"{min(lines) / v['lines']:.2f}-{max(lines) / v['lines']:.1f}",
    deciding=False)
for key in own['texts']:
    text = (T665 / 'gate' / f'{key}.md').read_text().split('## Single-pair controls')[1]
    theirs = {c[0]: int(c[5]) for c in (cells(l) for l in text.splitlines() if l.startswith('|'))
              if len(c) == 7 and '→' in c[0]}
    mine = {'→'.join(NAME.get(x, x) for x in p): k for p, k in own['texts'][key]['detected']}
    assert set(theirs) == set(mine)
    gap = max(abs(theirs[p] - mine[p]) for p in theirs)
    flips = sum((theirs[p] >= 16) != (mine[p] >= 16) for p in theirs)
    add(f'beside: {key} per-pair detections of 20', f'{len(theirs)} pairs', f'largest gap {gap}; '
        f'{flips} cross 16', 'none set', False, 'n/a')

with open(repo / 'results/t1350/checks.csv', 'w', newline='') as f:
    w = csv.writer(f, lineterminator='\n')
    w.writerow(['name', 'T665', 'recount', 'tolerance', 'deciding', 'pass'])
    w.writerows(rows)
deciding = [r for r in rows if r[4] == 'yes']
failed = [r for r in deciding if r[5] == 'no']
print(f'{len(rows)} rows, {len(deciding)} deciding, {len(failed)} deciding failures')
for r in failed:
    print(*r, sep=' | ')
