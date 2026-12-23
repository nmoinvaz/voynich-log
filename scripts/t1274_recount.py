"""Recount of the zodiac ten-label ring starts. Angles are whole half-degrees (720 per turn)."""
import json
import os
import random
import re
import sys
import tempfile
from fractions import Fraction

TURN = 720
TOLS = {'12': 24, '7.5': 15, '36': 72}
TARGETS = (0, 240, 480)
SEED = 1274
FILES = 200
PAGE = re.compile(r'^<(f[0-9]+[rv][0-9]*)>\s+<!(.*)>')
LOCUS = re.compile(r'^<(f[0-9]+[rv][0-9]*)\.([0-9]+),(.)([A-Z].)>\s+(.*)')
CLOCK = re.compile(r'^<!([0-9]{2}):([0-9]{2})>')


def angle(text):
    m = CLOCK.match(text)
    return None if not m else (int(m[1]) % 12 * 60 + int(m[2])) % TURN


def parse(path):
    pages, zodiac = {}, []
    with open(path, encoding='utf-8', errors='replace') as f:
        for line in f:
            m = PAGE.match(line)
            if m:
                if '$I=Z' in m[2]:
                    zodiac.append(m[1])
                    pages[m[1]] = []
                continue
            m = LOCUS.match(line)
            if m and m[1] in pages:
                pages[m[1]].append((f'{m[1]}.{m[2]}', m[3], m[4], angle(m[5])))
    return zodiac, pages


def groups(loci):
    out, inside = [], False
    for name, mark, kind, ang in loci:
        if kind != 'Lz':
            inside = False
            continue
        if mark == '@' or not inside:
            out.append([])
        out[-1].append((name, ang))
        inside = True
    return out


def layout(path, clocks=None):
    zodiac, pages = parse(path)
    out = {p: groups(pages[p]) for p in zodiac}
    if clocks is not None:
        out = {p: [[(n, clocks.get(n)) for n, _ in g] for g in gs] for p, gs in out.items()}
    return out


def dist(a, b):
    d = (a - b) % TURN
    return min(d, TURN - d)


def hit(offset, tol):
    return any(dist(offset, t) <= tol for t in TARGETS)


def poisson_binomial(probs):
    d = [Fraction(1)]
    for q in probs:
        n = [Fraction(0)] * (len(d) + 1)
        for k, v in enumerate(d):
            n[k] += v * (1 - q)
            n[k + 1] += v * q
        d = n
    return d


def tail(probs, h):
    return sum(poisson_binomial(probs)[h:], Fraction(0))


def key(sizes, merged):
    if not merged:
        return '+'.join(map(str, sizes))
    s = '+'.join(str(n) for n in sizes if n != 1)
    return {'19+10': '20+10', '5+16+10': '4+16+10'}.get(s, s)


def score(data, tol, merged=False):
    rings, untested = [], []
    for page, gs in data.items():
        if not gs:
            continue
        ref = gs[0][0][1]
        cluster = key([len(g) for g in gs], merged)
        for i, g in enumerate(gs):
            if len(g) != 10:
                continue
            if i == 0 or ref is None or any(a is None for _, a in g):
                untested.append(f'{page} group {i + 1}')
                continue
            off = (g[0][1] - ref) % TURN
            q = Fraction(sum(hit((a - ref) % TURN, tol) for _, a in g), 10)
            rings.append({'page': page, 'group': i + 1, 'cluster': cluster, 'offset': off / 2,
                          'hit': hit(off, tol), 'q': q})
    clusters = {}
    for r in rings:
        clusters.setdefault(r['cluster'], []).append(r)
    rows = []
    for name, rs in clusters.items():
        need = len(rs) // 2 + 1
        rows.append({'cluster': name, 'pages': [r['page'] for r in rs],
                     'ring_hits': [r['hit'] for r in rs],
                     'null': tail([r['q'] for r in rs], need),
                     'hit': sum(r['hit'] for r in rs) >= need})
    h = sum(c['hit'] for c in rows)
    rh = sum(r['hit'] for r in rings)
    return {'clusters': len(rows), 'clusters_hit': h,
            'p_cluster': tail([c['null'] for c in rows], h),
            'rings': len(rings), 'rings_hit': rh,
            'p_ring': tail([r['q'] for r in rings], rh),
            'per_cluster': rows, 'per_ring': rings, 'untested': untested}


def structure(data):
    return {p: {'groups': key([len(g) for g in gs], False),
                'clocked': sum(a is not None for g in gs for _, a in g),
                'labels': sum(len(g) for g in gs)} for p, gs in data.items()}


def clock_name(a):
    h, m = divmod(a, 60)
    return f'{h or 12:02d}:{m:02d}'


def exploratory(data):
    starts, third = [], {'12': 0, '7.5': 0}
    for page, gs in data.items():
        for i, g in enumerate(gs):
            if len(g) >= 4:
                a = g[0][1]
                starts.append({'page': page, 'group': i + 1, 'size': len(g),
                               'clock': None if a is None else clock_name(a),
                               'angle': None if a is None else a / 2})
    for r in score(data, TOLS['12'])['per_ring']:
        for t in third:
            third[t] += any(dist(int(r['offset'] * 2), x) <= TOLS[t] for x in (240, 480))
    angles = sorted(int(s['angle'] * 2) for s in starts if s['angle'] is not None)
    gaps = [(b - a, a, b) for a, b in zip(angles, angles[1:])]
    gaps.append((angles[0] + TURN - angles[-1], angles[-1], angles[0]))
    gap, last, first = max(gaps)
    return {'starts': starts, 'n': len(angles), 'arc': (TURN - gap) / 2,
            'earliest': clock_name(first), 'latest': clock_name(last), 'third_way': third}


def uniform_span(draws=100000, n=28):
    rng = random.Random(SEED)
    total = square = 0.0
    for _ in range(draws):
        a = sorted(rng.random() * 360 for _ in range(n))
        gap = max(max(y - x for x, y in zip(a, a[1:])), a[0] + 360 - a[-1])
        total += 360 - gap
        square += (360 - gap) ** 2
    mean = total / draws
    return {'mean': round(mean, 3), 'se': round(((square / draws - mean ** 2) / draws) ** .5, 4)}


def synthetic(real, mode, rng, path):
    names = {}
    for p, gs in real.items():
        names.setdefault(key([len(g) for g in gs], False), []).append(p)
    base = {}
    for c in names:
        planted = mode == 'planted' or (mode == 'half' and rng.random() < .5)
        base[c] = (rng.choice(TARGETS), True) if planted else (rng.randrange(TURN), False)
    lines = []
    for p, gs in real.items():
        lines.append(f'<{p}>      <! $I=Z>')
        c = key([len(g) for g in gs], False)
        ref = rng.randrange(TURN)
        number = 0
        for i, g in enumerate(gs):
            start = ref if i == 0 else rng.randrange(TURN)
            if i and len(g) == 10:
                start = (ref + base[c][0] + round(rng.uniform(-15, 15))) % TURN
            for j in range(len(g)):
                number += 1
                a = (start + round(j * TURN / len(g))) % TURN
                lines.append(f'<{p}.{number},{"@" if j == 0 else "&"}Lz>     '
                             f'<!{a // 60:02d}:{a % 60:02d}>x')
    with open(path, 'w') as f:
        f.write('\n'.join(lines) + '\n')


def on_grid(deg):
    return round(deg / 7.5) * 15 % TURN


def synthetic_reviewed(real, mode, rng, path):
    """Each label jittered then snapped to 7.5 degrees; 'half' plants every other sorted layout."""
    layouts = sorted({tuple(len(g) for g in gs) for gs in real.values()})
    base = {}
    for i, c in enumerate(layouts):
        planted = mode == 'planted' or (mode == 'half' and i % 2 == 0)
        base[c] = rng.choice((0, 120, 240)) if planted else rng.uniform(0, 360)
    lines = []
    for p, gs in sorted(real.items()):
        lines.append(f'<{p}>      <! $I=Z>')
        c = tuple(len(g) for g in gs)
        ref = rng.uniform(0, 360)
        number = 0
        for i, g in enumerate(gs):
            start = ref
            if i:
                start = ref + (base[c] if len(g) == 10 else rng.uniform(0, 360))
            for j in range(len(g)):
                number += 1
                if i or j:
                    a = on_grid(start + j * 360 / len(g) + rng.uniform(-7.5, 7.5))
                else:
                    a = on_grid(ref)
                lines.append(f'<{p}.{number},{"@" if j == 0 else "&"}Lz>     '
                             f'<!{a // 60:02d}:{a % 60:02d}>x')
            number += 1
            lines.append(f'<{p}.{number},@Cc>     <!09:00>x')
    with open(path, 'w') as f:
        f.write('\n'.join(lines) + '\n')


def controls(real, make):
    out = {}
    with tempfile.TemporaryDirectory() as tmp:
        for mode in ('unplanted', 'planted', 'half'):
            rng = random.Random(f'{SEED} {mode}')
            files = []
            for i in range(FILES):
                path = os.path.join(tmp, f'{mode}{i}.txt')
                make(real, mode, rng, path)
                files.append(layout(path))
            for tol, units in TOLS.items():
                s = [score(d, units) for d in files]
                out[f'{mode} {tol}'] = {
                    'cluster': sum(x['p_cluster'] < Fraction(1, 20) for x in s) / FILES,
                    'ring': sum(x['p_ring'] < Fraction(1, 20) for x in s) / FILES,
                    'mean_clusters': sum(x['clusters'] for x in s) / FILES}
    return out


def plain(v):
    if isinstance(v, Fraction):
        return round(float(v), 6)
    if isinstance(v, dict):
        return {k: plain(x) for k, x in v.items()}
    if isinstance(v, list):
        return [plain(x) for x in v]
    return v


def main(folder, out, convention='blind'):
    zl = os.path.join(folder, 'ZL3b-n.txt')
    real = layout(zl)
    clocks = {n: a for gs in real.values() for g in gs for n, a in g}
    other = layout(os.path.join(folder, 'IT2a-n.txt'), clocks)
    result = {'zodiac_pages': len(real), 'controls': controls(real, {'blind': synthetic,
                                                               'reviewed': synthetic_reviewed}[convention])}
    for name, data in (('ZL3b', real), ('IT2a', other)):
        result[name] = {'pages_with_labels': sum(bool(g) for g in data.values()),
                        'structure': structure(data),
                        'primary': score(data, TOLS['12']),
                        'merged': score(data, TOLS['12'], True),
                        'tol7.5': score(data, TOLS['7.5']),
                        'tol36': score(data, TOLS['36'])}
    result['exploratory'] = exploratory(real)
    result['uniform_span'] = uniform_span()
    c = result['controls']
    p = [result[n]['primary']['p_cluster'] for n in ('ZL3b', 'IT2a')]
    if c['planted 12']['cluster'] < .9 or c['unplanted 12']['cluster'] > .05:
        verdict = 'control-failed'
    elif result['ZL3b']['primary']['clusters'] < 3:
        verdict = 'untestable'
    elif all(x < .05 for x in p):
        verdict = 'favored'
    elif all(x > .2 for x in p):
        verdict = 'refuted'
    else:
        verdict = 'undecided'
    result['verdict'] = verdict
    with open(out, 'w') as f:
        json.dump(plain(result), f, indent=1)
        f.write('\n')


if __name__ == '__main__':
    main(*sys.argv[1:4])
