#!/usr/bin/env python3
"""The recount under the reviewed code's conventions, and the checks.
Usage: t1484_judged.py ZL3b-n.txt results_t559.md checks.csv counts.txt"""
import csv
import math
import random
import re
import sys

sys.path.insert(0, sys.path[0] or '.')
import t1484_recount as R  # noqa: E402

DRAWS, FILES, CDRAWS = 200000, 400, 2000
HEADER = re.compile(r'<(f\w+)>\s+<!')


def glyphs(text, loader):
    t = R.CLOCK.sub('', text)
    t = re.sub(r'\[([^:\]]*)(:[^\]]*)?\]', r'\1', t).replace('<->', '.')
    t = re.sub(r'<[^>]*>', '', t)
    t = re.sub(r'\{([^}]*)\}', '' if loader == 'drop' else r'\1', t).replace(',', '.')
    words = [w for w in t.strip().split('.') if w]
    if not words or any(not re.fullmatch(r'[a-z]+', w) for w in words):
        return []  # unreadable
    return [g for w in words for g in R.GLYPH.findall(w)]


def parse(lines, loader, split=True):
    runs, cur = [], None
    for i, line in enumerate(lines):
        if HEADER.match(line):
            cur = None
            continue
        m = R.LOCUS.match(line)
        if not m:
            continue
        page, _, mark, typ, text = m.groups()
        clock = R.CLOCK.match(text)
        angle = (int(clock[1]) % 12 + int(clock[2]) / 60) * 30 if clock else None
        g = glyphs(text, loader)
        if (page, typ) != cur or (split and typ[0] == 'L' and mark == '@'):
            runs.append((page, typ, []))
            cur = (page, typ)
        runs[-1][2].append(dict(line=i, angle=angle, g=g, ok=bool(g)))
    rings = [r for r in runs if r[1][0] in 'LR' and len(r[2]) >= 4
             and all(x['angle'] is not None for x in r[2])]
    return sorted(rings, key=lambda r: r[0])


def order_rank(p):
    order = sorted(range(len(p)), key=lambda k: (p[k], k))
    rank = [0] * len(p)
    for q, k in enumerate(order):
        rank[k] = q
    return rank


def same_order(labels, rule):
    p = R.positions(labels, rule)
    return order_rank(p) == list(range(len(p)))


def synthetic(lines, rings, plant, rng):
    out = list(lines)
    for _, _, labels in rings:
        keep = [k for k, x in enumerate(labels) if x['ok']]
        moved = [labels[k]['g'] for k in keep]
        rng.shuffle(moved)
        if plant:
            rank = order_rank(R.positions(labels, 'first') if plant == 'angle' else R.locus(labels))
            for j, k in enumerate(keep):
                c = 1 - rank[k] / (len(labels) - 1)
                cut = int(c) + (rng.random() < c - int(c))
                moved[j] = moved[j][:max(1, len(moved[j]) - cut)]
        for k, g in zip(keep, moved):
            head = out[labels[k]['line']]
            out[labels[k]['line']] = head[:R.CLOCK.search(head).end()] + ''.join(g)
    return out


def measure(lines, loader, say):
    v = {}
    rings = parse(lines, loader)
    other = parse(lines, loader, split=False)
    say(f"== loader {loader}")
    v['rings'] = len(rings)
    v['labels'] = sum(len(r[2]) for r in rings)
    v['unreadable'] = sum(not x['ok'] for r in rings for x in r[2])
    v['tied'] = sum(len(R.gap_mids([x['angle'] for x in r[2]])) > 1 for r in rings)
    say(f"layout_same_without_at_split {[len(r[2]) for r in rings] == [len(r[2]) for r in other]}")
    pos = {rule: [R.positions(r[2], rule) for r in rings] for rule in ('first', 'last', 'default')}
    same = {rule: [same_order(r[2], rule) for r in rings] for rule in pos}
    for rule in pos:
        v[f'equal_{rule}'] = sum(same[rule])
    w = n = 0
    for r, p in zip(rings, pos['first']):
        w += len(r[2]) * math.sumprod(R.unit(p), R.unit(R.locus(r[2])))
        n += len(r[2])
    v['angle_locus_rho'] = w / n
    lp = [R.locus(r[2]) for r in rings]
    tests = [('first', rings, pos['first']), ('last', rings, pos['last']), ('default', rings, pos['default']),
             ('locus', rings, lp)]
    for rule in ('default', 'first'):
        sub = [r for r, s in zip(rings, same[rule]) if not s]
        tests.append((f'locus_differ_{rule}', sub, [R.locus(r[2]) for r in sub]))
        tests.append((f'angle_differ_{rule}', sub, [p for p, s in zip(pos['first'], same[rule]) if not s]))
        tests.append((f'angle_equal_{rule}', [r for r, s in zip(rings, same[rule]) if s],
                      [p for p, s in zip(pos['first'], same[rule]) if s]))
    for i, (name, sub, p) in enumerate(tests):
        prep = R.prepare(sub, p)
        hits, sd = R.perm(prep, DRAWS, random.Random(R.SEED + i))
        v[name] = dict(rings=len(sub), labels=sum(len(r[2]) for r in sub), rho=R.stat(prep),
                       p=(hits + 1) / (DRAWS + 1), sd=sd, hits=hits)
        say(f"test {name} " + ' '.join(f'{k} {x:.6f}' if isinstance(x, float) else f'{k} {x}'
                                       for k, x in v[name].items()))
    v['per_ring'] = []
    for r, p in zip(rings, pos['first']):
        k, x, y = R.prepare([r], [p])[0]
        v['per_ring'].append((r[0], r[1], len(r[2]), math.sumprod(x, y)))
        say(f"ring {r[0]} {r[1]} labels {len(r[2])} readable {k} rho {v['per_ring'][-1][3]:+.6f}")
    stop = next(h for h in range(CDRAWS + 1) if (h + 1) / (CDRAWS + 1) >= .01)
    for t, plant in enumerate((None, 'angle', 'locus')):
        found = {'angle': 0, 'locus': 0}
        for f in range(FILES):
            rng = random.Random(R.SEED * 100000 + t * 10000 + f)
            got = parse(synthetic(lines, rings, plant, rng), loader)
            assert [len(r[2]) for r in got] == [len(r[2]) for r in rings]
            if not plant:
                assert [sorted(len(x['g']) for x in r[2]) for r in got] == \
                    [sorted(len(x['g']) for x in r[2]) for r in rings]
            for test in found:
                p = [R.positions(r[2], 'first') if test == 'angle' else R.locus(r[2]) for r in got]
                found[test] += R.perm(R.prepare(got, p), CDRAWS, rng, stop)[0] < stop
        for test, k in found.items():
            v[f'ctl_{plant or "none"}_{test}'] = k / FILES
            say(f"control plant {plant or 'none'} test {test} found {k} of {FILES} share {k / FILES:.4f}")
    return v


def places(s):
    return len(s.split('.')[1]) if '.' in s else 0


def number(s):
    return float(s if not s.lstrip('+-').startswith('.') else s.replace('.', '0.', 1))


def exact(printed, own):
    return abs(round(own, places(printed)) - number(printed)) < 1e-9


def drawn(printed, own, kind, n_target, n_own):
    """(tolerance, pass) for a p, a control share or a null sd."""
    t = number(printed)
    half = .5 * 10 ** -places(printed)
    if kind == 'sd':
        se_t, se_o = own / math.sqrt(2 * n_target), own / math.sqrt(2 * n_own)
    else:
        floor_t = 1 / (n_target + 1) if kind == 'p' else 0
        floor_o = 1 / (n_own + 1) if kind == 'p' else 0
        if t <= floor_t or t >= 1 or own <= floor_o or own >= 1:
            h_t = round(t * (n_target + 1) - 1) if kind == 'p' else round(t * n_target)
            h_o = round(own * (n_own + 1) - 1) if kind == 'p' else round(own * n_own)
            pbar = (h_t + h_o + 1) / (n_target + n_own + 2)
            se_t, se_o = (math.sqrt(pbar * (1 - pbar) / n) for n in (n_target, n_own))
        else:
            se_t, se_o = (math.sqrt(own * (1 - own) / n) for n in (n_target, n_own))
    tol = 4 * math.hypot(se_t, se_o) + half
    return tol, abs(own - t) <= tol


ROWS = {'Angle, tie to last tied gap': 'last',
        'Angle, T542 default tie (nearest 10:03)': 'default',
        'Locus order, all rings (T527)': 'locus',
        'Locus order, rings where angle differs from locus order (T542 default rule)': 'locus_differ_default',
        'Angle (first), same rings (T542 default rule)': 'angle_differ_default',
        'Angle (first), rings where angle equals locus order (T542 default rule)': 'angle_equal_default',
        'Locus order, rings where angle differs from locus order (fixed rule)': 'locus_differ_first',
        'Angle (first), same rings (fixed rule)': 'angle_differ_first',
        'Angle (first), rings where angle equals locus order (fixed rule)': 'angle_equal_first'}
CONTROLS = {('R1', 'angle'): 'ctl_angle_angle', ('R2', 'angle'): 'ctl_none_angle',
            ('R3 planted by locus order', 'angle'): 'ctl_locus_angle',
            ('R3 planted by angle', 'locus order'): 'ctl_angle_locus',
            ('R3 planted by locus order', 'locus order'): 'ctl_locus_locus',
            ('R3 unplanted', 'locus order'): 'ctl_none_locus'}


def verdict(rho, p, ok):
    if not ok:
        return 'control-failed'
    return 'favored' if rho > 0 and p < .01 else 'refuted' if p > .2 else 'undecided'


def checks(v, report):
    out = []

    def add(name, printed, own, ok, tol='exact', deciding='yes'):
        out.append([name, printed, own, tol, deciding, 'pass' if ok else 'FAIL'])

    def ex(name, printed, own, deciding='yes'):
        add(name, printed, f'{own:.{places(printed) + 2}f}' if places(printed) else str(own),
            exact(printed, own), deciding=deciding)

    def dr(name, printed, own, kind, n_target, deciding='yes'):
        tol, ok = drawn(printed, own, kind, n_target, FILES if kind == 'share' else DRAWS)
        add(name, printed, f'{own:.6f}', ok, f'{tol:.6f}', deciding)

    f = v['first']
    for name, pat in (('rings', r'Rings: (\d+);'), ('labels', r'; labels (\d+);'), ('unreadable', r'unreadable (\d+)\.'),
                      ('tied', r'within 1 degree\): (\d+)\.'), ('equal_default', r'pos (\d+) of'),
                      ('equal_first', r'pos_first (\d+) of'), ('equal_last', r'pos_last (\d+) of')):
        ex(name, re.search(pat, report)[1], v[name])
    ex('angle_locus_rho', re.search(r'with locus position: ([-+.\d]+\d)', report)[1], v['angle_locus_rho'])
    ex('C0_locus_rho', re.search(r'on the real rings ([-+.\d]+\d)', report)[1], v['locus']['rho'])
    seen = set()
    for row, scored, share in re.findall(r'^\| (R[123][^|]*?) \| (angle|locus order) \| ([\d.]+) \|', report, re.M):
        key = CONTROLS[(row.split()[0] if row[:2] in ('R1', 'R2') else row, scored)]
        seen.add(key)
        dr(key, share, v[key], 'share', 400)
    assert len(seen) == 6
    ok = v['ctl_angle_angle'] >= .9 and v['ctl_none_angle'] <= .02
    add('control_pass', 'yes', 'yes' if ok else 'NO', ok, 'gate')
    m = re.search(r'tie to first \| ([-+.\d]+) \| ([\d.]+) \| ([\d.]+) \|', report)
    ex('registered_rho', m[1], f['rho'])
    dr('registered_null_sd', m[2], f['sd'], 'sd', 200000)
    dr('registered_p', m[3], f['p'], 'p', 200000)
    call = verdict(f['rho'], f['p'], ok)
    add('verdict', 'refuted', call, call == 'refuted', 'call')
    table = re.findall(r'^\| (f\w+) \| (\w+) \| (\d+) \| ([-+.\d]+) \|$', report, re.M)
    assert len(table) == len(v['per_ring']) == 32
    for i, (a, b) in enumerate(zip(table, v['per_ring']), 1):
        same = a[:2] == b[:2] and int(a[2]) == b[2]
        add(f'ring{i:02d}_{a[0]}_{a[1]}_n{a[2]}', a[3], f'{b[3]:+.4f}', same and exact(a[3], b[3]))
    rows = re.findall(r'^\| ([^|]+?) \| (\d+) \| (\d+) \| ([-+.\d]+) \| ([\d.]+) \|$', report, re.M)
    assert [r[0] for r in rows] == list(ROWS)
    for name, rings, labels, rho, p in rows:
        k = ROWS[name]
        ex(f'{k}_rings', rings, v[k]['rings'])
        ex(f'{k}_labels', labels, v[k]['labels'])
        ex(f'{k}_rho', rho, v[k]['rho'])
        dr(f'{k}_p', p, v[k]['p'], 'p', 100000)
    for name, printed, own in (('F638_rings', '32', v['rings']), ('F638_labels', '363', v['labels']),
                               ('F638_unreadable', '8', v['unreadable']), ('F638_tied', '18', v['tied']),
                               ('F638_registered_rho', '-.002', f['rho']), ('F638_last_rho', '+.115', v['last']['rho']),
                               ('F638_T527_rho', '+.165', v['locus']['rho']),
                               ('F638_equal_low', '4', min(v[f'equal_{r}'] for r in ('first', 'last', 'default'))),
                               ('F638_equal_high', '10', max(v[f'equal_{r}'] for r in ('first', 'last', 'default'))),
                               ('F638_differ_rho_low', '+.15', v['locus_differ_first']['rho']),
                               ('F638_differ_rho_high', '+.17', v['locus_differ_default']['rho'])):
        ex(name, printed, own)
    dr('F638_registered_p', '.971', f['p'], 'p', 200000)
    dr('F638_last_p', '.039', v['last']['p'], 'p', 100000)
    dr('F638_differ_p_default', '.011', v['locus_differ_default']['p'], 'p', 100000)
    dr('F638_differ_p_fixed', '.011', v['locus_differ_first']['p'], 'p', 100000)
    dr('T559plan_T527_p', '.003', v['locus']['p'], 'p', 200000, 'no')
    return out


def main():
    zl, report, checks_path, counts_path = sys.argv[1:]
    with open(zl, encoding='utf-8', errors='replace') as fh:
        lines = fh.read().split('\n')
    with open(report, encoding='utf-8') as fh:
        text = fh.read()
    with open(counts_path, 'w') as out:
        def say(s):
            print(s, file=out, flush=True)
        v = measure(lines, 'keep', say)
        d = measure(lines, 'drop', say)
    rows, dropped = checks(v, text), checks(d, text)
    with open(checks_path, 'w', newline='') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(['name', 'T559', 'recount', 'tolerance', 'deciding', 'pass', 'brace_drop', 'brace_drop_pass'])
        for a, b in zip(rows, dropped):
            w.writerow(a + [b[2], b[5]])
    for label, rs in (('keep', rows), ('drop', dropped)):
        dec = [r for r in rs if r[4] == 'yes']
        print(f"{label}: deciding {sum(r[5] == 'pass' for r in dec)}/{len(dec)} pass, "
              f"failing {[r[0] for r in rs if r[5] == 'FAIL']}")


if __name__ == '__main__':
    main()
