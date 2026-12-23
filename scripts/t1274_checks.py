"""Compare every number in T495's report and F584 with the recount; write checks.csv."""
import csv
import json
import math
import re

R = 'results/t495/results.md'
reviewed = json.load(open('results/t1274/reviewed.json'))
blind = json.load(open('results/t1274/recount.json'))
text = open(R).read().split('\n')
rows = []


def add(name, theirs, mine, line, deciding, other=None, tol='exact', ok=None):
    if ok is None:
        ok = str(theirs) == str(mine)
    rows.append([name, theirs, mine, tol, 'yes' if deciding else 'no', 'yes' if ok else 'no',
                 line if ':' in str(line) else f'{R}:{line}', mine if other is None else other])


def rate(name, theirs, mine, other, line, deciding):
    t = 3 * math.sqrt(mine * (1 - mine) / 200)
    add(name, theirs, f'{mine:.3f}', line, deciding, f'{other:.3f}', f'{t:.4f}',
        abs(float(theirs) - mine) <= t + 1e-12)


def cells(line):
    return [c.strip() for c in line.strip('|').split('|')]


def yn(flags):
    return ', '.join('y' if f else 'n' for f in flags)


def find(pattern, start=0):
    for i in range(start, len(text)):
        m = re.search(pattern, text[i])
        if m:
            return i + 1, m
    raise SystemExit(f'not found: {pattern}')


n, m = find(r'\(\$I=Z\): (\d+); with label loci: ZL3b (\d+), IT2a (\d+)')
add('zodiac pages', m[1], reviewed['zodiac_pages'], n, True)
add('ZL3b pages with labels', m[2], reviewed['ZL3b']['pages_with_labels'], n, True)
add('IT2a pages with labels', m[3], reviewed['IT2a']['pages_with_labels'], n, True)

for name, head in (('ZL3b', '### ZL3b'), ('IT2a', '### IT2a')):
    at, _ = find('^' + head)
    first, _ = find(r'^\| f70v1', at)
    for i in range(first - 1, first + 11):
        page, sizes, clock = cells(text[i])
        s = reviewed[name]['structure'][page]
        add(f'{name} {page} group sizes', sizes, s['groups'], i + 1, True)
        add(f'{name} {page} clocked/labels', clock, f"{s['clocked']}/{s['labels']}", i + 1, True)
    ln, m = find(r'^Ten-groups not tested.*?: (.*)', first)
    add(f'{name} untested ten-groups', m[1], ', '.join(reviewed[name]['primary']['untested']), ln, True)

at = 0
for tol in ('12', '7.5', '36'):
    at, _ = find(rf'^### TOL = {float(tol)} degrees', at)
    for label, mode in (('unplanted', 'unplanted'), ('planted decan', 'planted'), ('half the', 'half')):
        ln, _ = find(r'^\| ' + label, at)
        c = cells(text[ln - 1])
        mine, other = reviewed['controls'][f'{mode} {tol}'], blind['controls'][f'{mode} {tol}']
        rate(f'control {mode} tol {tol} cluster rate', c[1], mine['cluster'], other['cluster'], ln, tol == '12')
        rate(f'control {mode} tol {tol} per-ring rate', c[2], mine['ring'], other['ring'], ln, False)
        add(f'control {mode} tol {tol} mean clusters', c[3], mine['mean_clusters'], ln, False)
    ln, m = find(r'^Pass .*: (yes|NO)', at)
    mine = reviewed['controls']
    ok = mine[f'planted {tol}']['cluster'] >= .9 and mine[f'unplanted {tol}']['cluster'] <= .05
    add(f'control gate tol {tol}', m[1], 'yes' if ok else 'NO', ln, tol == '12')

variants = (('primary', 'primary'), ('merged clusters', 'merged'), ('sens tol | 7.5', 'tol7.5'),
            ('sens tol | 36.0', 'tol36'))
for name, head in (('ZL3b', '#### ZL3b'), ('IT2a', '#### IT2a')):
    at, _ = find('^' + head)
    for label, key in variants:
        ln, _ = find(r'^\| ' + label.replace('|', r'\|'), at)
        c = cells(text[ln - 1])
        s = reviewed[name][key]
        main = key == 'primary'
        for col, field, value in (
                (2, 'clusters', s['clusters']), (3, 'clusters hit', s['clusters_hit']),
                (4, 'p cluster', f"{s['p_cluster']:.4f}"), (5, 'rings', s['rings']),
                (6, 'rings hit', s['rings_hit']), (7, 'p per ring', f"{s['p_ring']:.4f}")):
            add(f'{name} {key} {field}', c[col], value, ln, main)
    for cluster in reviewed[name]['primary']['per_cluster']:
        ln, _ = find(r'^\| ' + re.escape(cluster['cluster']) + r' \|', at)
        c = cells(text[ln - 1])
        label = f"{name} cluster {cluster['cluster']}"
        add(f'{label} pages', c[1], ', '.join(cluster['pages']), ln, True)
        add(f'{label} ring hits', c[2], yn(cluster['ring_hits']), ln, True)
        add(f'{label} null probability', c[3], f"{cluster['null']:.3f}", ln, True)
        add(f'{label} hit', c[4], yn([cluster['hit']]), ln, True)

at, _ = find('^Observed start offsets')
for r in reviewed['ZL3b']['primary']['per_ring']:
    ln, _ = find(r'^\| ' + r['page'] + r' \|', at)
    add(f"offset {r['page']}", cells(text[ln - 1])[2], f"{r['offset']:g}", ln, True)

e = reviewed['exploratory']
at, _ = find('^Start clock of every group')
for s in e['starts']:
    ln, _ = find(rf"^\| {s['page']} \| {s['group']} \|", at)
    c = cells(text[ln - 1])
    add(f"start {s['page']} group {s['group']}", f'{c[2]} {c[3]} {c[4]}',
        f"{s['size']} {s['clock']} {s['angle']:g}", ln, True)
ln, m = find(r'^(\d+) group starts fall inside an arc of ([\d.]+) .* about (\d+)\)')
add('group starts', m[1], e['n'], ln, True)
add('arc holding all starts (degrees)', m[2], e['arc'], ln, True)
span = reviewed['uniform_span']
t = 3 * span['se'] + .5
add('expected arc of 28 uniform starts', m[3], span['mean'], ln, False, tol=f'{t:.3f}',
    ok=abs(int(m[3]) - span['mean']) <= t)
for tol, value in (('12', e['third_way']['12']), ('7.5', e['third_way']['7.5'])):
    ln, m = find(rf'^Rings starting within {tol} degrees.*: (\d+) of (\d+)')
    add(f'rings within {tol} of 120 or 240', f'{m[1]} of {m[2]}',
        f"{value} of {reviewed['ZL3b']['primary']['rings']}", ln, tol == '12')
ln, m = find(r'^Merged clusters .*: (\d+) clusters, (\d+) hit, p ([\d.]+)\.')
s = reviewed['ZL3b']['merged']
add('exploratory merged line', f'{m[1]} {m[2]} {m[3]}',
    f"{s['clusters']} {s['clusters_hit']} {s['p_cluster']:.4f}", ln, False)
ln, m = find(r'^Verdict: (\w+) \(ZL3b p ([\d.]+), IT2a p ([\d.]+)\)')
add('report verdict', m[1], reviewed['verdict'], ln, True)
add('report verdict ZL3b p', m[2], f"{reviewed['ZL3b']['primary']['p_cluster']:.4f}", ln, True)
add('report verdict IT2a p', m[3], f"{reviewed['IT2a']['primary']['p_cluster']:.4f}", ln, True)

controls = open('results/t495/controls.md').read().rstrip('\n').split('\n')
add('controls.md equals the head of results.md', len(controls),
    sum(a == b for a, b in zip(controls, text)), 'results/t495/controls.md:1', False)

with open('findings.csv', newline='') as f:
    reader = csv.reader(f)
    for record in reader:
        if record[0] == 'F584':
            F = f'findings.csv:{reader.line_num}'
            body = ' | '.join(record)
            break
p, pr = reviewed['ZL3b']['primary'], reviewed['ZL3b']['primary']['p_ring']
c = reviewed['controls']
third = e['third_way']['12']
for name, pattern, mine in (
        ('testable rings', r'of (\d+) testable rings', p['rings']),
        ('layout clusters', r'\((\d+) layout clusters\)', p['clusters']),
        ('clusters hit', r'clusters hit (\d+/\d+)', f"{p['clusters_hit']}/{p['clusters']}"),
        ('ZL3b cluster p', r'\(p (\.\d+) in ZL3b', f"{p['p_cluster']:.3f}"[1:]),
        ('IT2a cluster p', r'\(p (\.\d+) in ZL3b and IT2a', f"{reviewed['IT2a']['primary']['p_cluster']:.3f}"[1:]),
        ('rings hit', r'rings (\d+/\d+)', f"{p['rings_hit']}/{p['rings']}"),
        ('per-ring p', r'rings 2/4, p (\.\d+)', f'{pr:.3f}'[1:]),
        ('pages', r'on the (\d+) zodiac pages', reviewed['zodiac_pages']),
        ('group starts', r'all (\d+) ring starts', e['n']),
        ('earliest start', r'between (\d\d:\d\d)', e['earliest']),
        ('latest start', r'and (\d\d:\d\d) on the clock', e['latest']),
        ('arc', r'an ([\d.]+)-degree arc', e['arc']),
        ('synthetic files', r'(\d+) synthetic files', 200),
        ('10+5 pages untestable', r'(four) 10\+5 pages',
         'four' if len(p['untested']) == 4 else len(p['untested'])),
        ('ring a third of the way round', r'(no) ring starts a third', 'no' if not third else third)):
    add(f'F584 {name}', re.search(pattern, body)[1], mine, F, True)
add('F584 verdict', 'refuted', reviewed['verdict'], F, True)
for name, pattern, mode, scale in (
        ('planted rate', r'controls planted ([\d.]+)', 'planted', 1),
        ('unplanted rate', r'unplanted (\.\d+)', 'unplanted', 1),
        ('planted found', r'found (\d+)%', 'planted', 100),
        ('half planted', r'half planted ([\d.]+)%', 'half', 100),
        ('false alarms', r'false alarms ([\d.]+)%', 'unplanted', 100)):
    theirs = float(re.search(pattern, body)[1]) / scale
    rate(f'F584 {name}', theirs, c[f'{mode} 12']['cluster'],
         blind['controls'][f'{mode} 12']['cluster'], F, True)

with open('results/t1274/checks.csv', 'w', newline='') as f:
    w = csv.writer(f, lineterminator='\n')
    w.writerow(['name', 'T495', 'recount', 'tolerance', 'deciding', 'pass', 'source', 'blind_recount'])
    w.writerows(rows)
fails = [r for r in rows if r[5] == 'no']
decide = [r for r in rows if r[4] == 'yes']
print(f'{len(rows)} rows, {len(decide)} deciding, {sum(r[5] == "no" for r in decide)} deciding failed, '
      f'{len(fails)} failed')
for r in fails:
    print(r)
