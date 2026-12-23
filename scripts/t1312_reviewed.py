import csv, hashlib, os, random, re, statistics, sys
from collections import defaultdict

UNIT = re.compile(r'cth|ckh|cph|cfh|ch|sh|@\d+;|.')
GLYPH = re.compile(r'cth|ckh|cph|cfh|ch|sh|[a-z]')
LOCUS = re.compile(r'<(f\d+[rv]\d?)\.\d+,([@+*=~&]?)P(\w?)>\s*(.*)')
ANYLOCUS = re.compile(r'<([^.>]+)\.[^,>]+,(.)P(.)[^>]*>\s*(.*)')
DRAWS = 5000


def clean_opening(t):
    t = re.sub(r'\[([^:\]]*)(:[^\]]*)?\]', r'\1', t)
    t = re.sub(r'\{([^}]*)\}', r'\1', re.sub(r'<[^>]*>', '', t)).replace(',', '.')
    for w in t.split('.'):
        if re.fullmatch('[a-z]+', w):
            return GLYPH.findall(w)[0]
    return None


def raw_opening(t):
    t = re.sub(r'<[^>]*>', '', t)
    t = re.sub(r'\[([^:\]]*)[^\]]*\]', r'\1', t).replace('{', '').replace('}', '').lstrip('., ')
    m = UNIT.match(t)
    return None if not m or m[0] == '?' else m[0]


def build(path, c):
    lines = []
    for raw in open(path, encoding='utf-8'):
        m = (LOCUS if c['pages'] else ANYLOCUS).match(raw.rstrip('\n'))
        if not m:
            continue
        page, link, kind, text = m.groups()
        if c['split']:
            text = text.replace('<->', '.')
        g = (clean_opening if c['words'] else raw_opening)(text)
        if g is None and c['words']:
            continue
        start = '<%>' in text or (c['at'] and link == '@')
        lines.append((page, g, kind, start, '<$>' in text))
    pairs, inside = [], False
    for i, b in enumerate(lines):
        a = lines[i - 1] if i else None
        if c['inside']:
            if b[3] or (a and a[0] != b[0]):
                inside = b[3]
            ok = inside and a and a[0] == b[0] and not b[3] and not a[4]
            if b[4]:
                inside = False
        else:
            ok = a and a[0] == b[0] and not b[3] and not a[4]
        if ok and a[1] and b[1]:
            cls = i % 2 if c['parity'] else b[2]
            pairs.append(((b[0], cls), a[1], b[1], a[2], b[2], i))
    return pairs, lines


def expectations(pairs, noself):
    pool = defaultdict(list)
    for p in pairs:
        pool[p[0]].append(p)
    out, selfmeet = [], 0
    for p in pairs:
        g = pool[p[0]]
        selfmeet += any(q[5] == p[5] - 1 for q in g)
        if noself:
            g = [q for q in g if q[5] != p[5] - 1]
        out.append(sum(q[2] == p[1] for q in g) / len(g) if g else 0.0)
    return out, selfmeet


def stats(path, c, boot=True):
    pairs, lines = build(path, c)
    exp, selfmeet = expectations(pairs, c['noself'])
    rows = [(p[1] == p[2], e, p[3], p[4]) for p, e in zip(pairs, exp)]
    sets = {'stacked': [r for r in rows if r[2] == r[3] == '0'],
            'displaced': [r for r in rows if r[3] == '1'], 'all': rows}
    out = {}
    for k, s in sets.items():
        o, e = sum(r[0] for r in s), sum(r[1] for r in s)
        out.update({f'{k} n': len(s), f'{k} observed': o, f'{k} expected': e, f'{k} O/E': o / e})
    rng = random.Random(1312)
    draws = []
    for _ in range(DRAWS):
        s = rng.sample(sets['stacked'], len(sets['displaced']))
        draws.append(sum(r[0] for r in s) / sum(r[1] for r in s))
    draws.sort()
    at = lambda v, p: v[int(p / 100 * DRAWS)]
    for p in (5, 50, 95):
        out[f'p{p}'] = statistics.median(draws) if p == 50 else at(draws, p)
    if boot:
        rb = random.Random(13120)
        acc = defaultdict(list)
        for _ in range(2000):
            b = sorted(rb.choices(draws, k=DRAWS))
            for p in (5, 50, 95):
                acc[p].append(statistics.median(b) if p == 50 else at(b, p))
        for p in (5, 50, 95):
            out[f'p{p} se'] = statistics.stdev(acc[p])
    d = out['displaced O/E']
    out['verdict'] = 'supported' if d >= out['p95'] else 'refuted' if d <= out['p50'] else 'undecided'
    out['selfmeet'] = selfmeet
    out['P1 lines'] = sum(1 for raw in open(path, encoding='utf-8') if re.match(r'<[^>]+P1>', raw))
    out['P1 pair upper'] = dict(sorted({u: sum(p[3] == u and p[4] == '1' for p in pairs) for u in {p[3] for p in pairs if p[4] == '1'}}.items()))
    return out


REVIEWED = dict(pages=True, words=True, at=True, inside=False, parity=True, noself=False, split=False)
TOGGLES = {'locus_filter': 'pages', 'opening_glyph': 'words', 'paragraph_start_at': 'at',
           'paragraph_bounds': 'inside', 'null_class': 'parity', 'self_exclusion': 'noself',
           'drawing_marker_split': 'split'}
T322 = {
    'ZL3b-n': dict(zip(['stacked', 'displaced', 'all'], [(3184, 228, '415.7', '.55'), (65, 7, '12.8', '.55'), (3378, 251, '447.2', '.56')])),
    'IT2a-n': dict(zip(['stacked', 'displaced', 'all'], [(3174, 216, '413.1', '.52'), (66, 8, '14.1', '.57'), (3343, 239, '442.7', '.54')])),
}
PCT = {'ZL3b-n': ('.20', '.54', '.96'), 'IT2a-n': ('.16', '.51', '.92')}

datadir, outdir = sys.argv[1], sys.argv[2]
checks = [('source', 'name', 'T322', 'recount', 'tolerance', 'deciding', 'pass')]


def add(source, name, t, v, tol, deciding, ok):
    checks.append((source, name, t, v, tol, deciding, 'yes' if ok else 'no'))


def fmt(x, d):
    return f'{x:.{d}f}'.removeprefix('0')


results = {}
for tag in ('ZL3b-n', 'IT2a-n'):
    path = os.path.join(datadir, tag + '.txt')
    r = results[tag] = stats(path, REVIEWED)
    print(tag, hashlib.sha256(open(path, 'rb').read()).hexdigest())
    for k, v in r.items():
        print(f'  {k} = {v:.4f}' if isinstance(v, float) else f'  {k} = {v}')
    rep = f'results/t322_{tag}.md'
    for k, (n, o, e, oe) in T322[tag].items():
        dec = 'no' if k == 'all' else 'yes'
        add(rep, f'{tag} {k} n', n, r[f'{k} n'], 'exact', dec, n == r[f'{k} n'])
        add(rep, f'{tag} {k} observed', o, r[f'{k} observed'], 'exact', dec, o == r[f'{k} observed'])
        for what, t, d in (('expected', e, 1), ('O/E', oe, 2)):
            v = fmt(r[f'{k} {what}'], d)
            add(rep, f'{tag} {k} {what}', t, v, f'exact at {d} dp', dec, v == t)
    for p, t in zip((5, 50, 95), PCT[tag]):
        tol = 3 * r[f'p{p} se'] + 0.005
        add(rep, f'{tag} subset p{p}', t, f"{r[f'p{p}']:.4f}", f'{tol:.4f}', 'yes', abs(float(t) - r[f'p{p}']) <= tol)
    add(rep, f'{tag} verdict', 'undecided', r['verdict'], 'exact', 'yes', r['verdict'] == 'undecided')

zl, it = results['ZL3b-n'], results['IT2a-n']
F = 'findings.csv F355'
for name, t, v in [('ZL stacked pairs', '3184', zl['stacked n']), ('ZL stacked observed', '228', zl['stacked observed']),
                   ('ZL stacked expected', '415.7', fmt(zl['stacked expected'], 1)), ('ZL stacked O/E', '.55', fmt(zl['stacked O/E'], 2)),
                   ('ZL displaced pairs', '65', zl['displaced n']), ('ZL displaced observed', '7', zl['displaced observed']),
                   ('ZL displaced expected', '12.8', fmt(zl['displaced expected'], 1)), ('ZL displaced O/E', '.55', fmt(zl['displaced O/E'], 2)),
                   ('IT2a stacked O/E', '.52', fmt(it['stacked O/E'], 2)), ('IT2a displaced O/E', '.57', fmt(it['displaced O/E'], 2)),
                   ('IT2a displaced n', '66', it['displaced n'])]:
    add(F, name, t, v, 'exact', 'yes', str(v) == t)
for tag, vals in [('ZL3b-n', ('.20', '.54', '.96')), ('IT2a-n', ('.16', '.51', '.92'))]:
    r = results[tag]
    for p, t in zip((5, 50, 95), vals):
        tol = 3 * r[f'p{p} se'] + 0.005
        add(F, f'{tag} subset p{p}', t, f"{r[f'p{p}']:.4f}", f'{tol:.4f}', 'yes', abs(float(t) - r[f'p{p}']) <= tol)
add(F, 'ZL subset range low', '.20', f"{zl['p5']:.4f}", f"{3 * zl['p5 se'] + .005:.4f}", 'yes', abs(.20 - zl['p5']) <= 3 * zl['p5 se'] + .005)
add(F, 'ZL subset range high', '.96', f"{zl['p95']:.4f}", f"{3 * zl['p95 se'] + .005:.4f}", 'yes', abs(.96 - zl['p95']) <= 3 * zl['p95 se'] + .005)
add(F, 'P1 lower lines in the manuscript (ZL)', '65', zl['P1 lines'], 'exact', 'no', zl['P1 lines'] == 65)
split = {t: stats(os.path.join(datadir, t + '.txt'), REVIEWED | {'split': True}, boot=False) for t in results}
for name, t, v in [('T866 note: ZL stacked observed with drawing markers split', '227', split['ZL3b-n']['stacked observed']),
                   ('T866 note: ZL stacked O/E', '.55', fmt(split['ZL3b-n']['stacked O/E'], 2)),
                   ('T866 note: ZL displaced O/E', '.55', fmt(split['ZL3b-n']['displaced O/E'], 2)),
                   ('T866 note: IT2a stacked observed unchanged', '216', split['IT2a-n']['stacked observed']),
                   ('T866 note: IT2a stacked O/E unchanged', '.52', fmt(split['IT2a-n']['stacked O/E'], 2)),
                   ('T866 note: IT2a displaced O/E unchanged', '.57', fmt(split['IT2a-n']['displaced O/E'], 2))]:
    add(F, name, t, v, 'exact', 'no', str(v) == t)

with open(os.path.join(outdir, 'checks.csv'), 'w', newline='') as f:
    csv.writer(f, lineterminator='\n').writerows(checks)

# one step at a time moved from the reviewed convention to the blind reading
with open(os.path.join(outdir, 'variants.csv'), 'w', newline='') as f:
    w = csv.writer(f, lineterminator='\n')
    cols = ['stacked n', 'stacked observed', 'stacked expected', 'stacked O/E', 'displaced n', 'displaced observed',
            'displaced expected', 'displaced O/E', 'p5', 'p50', 'p95', 'verdict']
    w.writerow(['step_changed', 'file'] + cols)
    extra = [('null_class+self_exclusion', ('parity', 'noself')), ('all_blind_readings', tuple(TOGGLES.values())[:-1])]
    steps = [('none', ())] + [(s, (k,)) for s, k in TOGGLES.items()] + extra
    for step, keys in steps:
        for tag in results:
            c = dict(REVIEWED)
            for key in keys:
                c[key] = not c[key]
            r = stats(os.path.join(datadir, tag + '.txt'), c, boot=False)
            w.writerow([step, tag] + [f'{r[x]:.4f}' if isinstance(r[x], float) else r[x] for x in cols])
# exploratory, added after the counts
for tag in results:
    path = os.path.join(datadir, tag + '.txt')
    pairs, lines = build(path, REVIEWED)
    total = skipped = 0
    moved = []
    for raw in open(path, encoding='utf-8'):
        m = LOCUS.match(raw.rstrip('\n'))
        if m:
            total += 1
            a, b = clean_opening(m[4]), raw_opening(m[4])
            skipped += a is None
            if a != b and a is not None:
                moved.append((raw.split('>')[0] + '>', m[3], b, a))
    disp = [p for p in pairs if p[4] == '1']
    print(f'{tag} exploratory: P lines {total}, dropped for no clean word {skipped}, opening differs from first glyph {len(moved)}'
          f' (P1: {sum(x[1] == "1" for x in moved)})')
    for x in [x for x in moved if x[1] == '1'][:3]:
        print(f'  {x[0]} first glyph {x[2]}, counted {x[3]}')
    print(f'  displaced pairs on {len({p[0][0] for p in disp})} pages; upper also P1 in {sum(p[3] == "1" for p in disp)} of {len(disp)}')
fails = [c for c in checks[1:] if c[6] == 'no']
print('checks', len(checks) - 1, 'deciding', sum(c[5] == 'yes' for c in checks[1:]), 'failing', len(fails))
for c in fails:
    print('  FAIL', c)
