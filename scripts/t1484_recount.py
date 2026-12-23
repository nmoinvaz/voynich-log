#!/usr/bin/env python3
"""Recount of the ring angle test. Usage: t1484_recount.py ZL3b-n.txt [draws files control_draws]"""
import math
import random
import re
import sys

SEED = 1484
ORIGIN = (10 + 3 / 60) * 30
LOCUS = re.compile(r'^<(f[^.>]+)\.(\d+),([@+&=*~/!])([A-Z][A-Za-z0-9])[^>]*>\s*(.*)$')
CLOCK = re.compile(r'<!(\d\d):(\d\d)>')
GLYPH = re.compile(r'@\d+;|cth|ckh|cph|cfh|ch|sh|.')


def glyphs(text, loader):
    t = re.sub(r'<[^>]*>', '', text)
    t = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', t)
    t = re.sub(r'\{[^}]*\}', '', t) if loader == 'drop' else t.replace('{', '').replace('}', '')
    t = re.sub(r"[\s.,']", '', re.sub(r'(@\d+);', r'\1;', t))
    return GLYPH.findall(t)


def parse(lines, loader):
    runs, prev = [], None
    for i, line in enumerate(lines):
        m = LOCUS.match(line)
        if not m:
            continue
        page, _, _, typ, text = m.groups()
        clock = CLOCK.search(text)
        angle = (int(clock[1]) % 12 + int(clock[2]) / 60) * 30 if clock else None
        g = glyphs(text, loader)
        lab = dict(line=i, angle=angle, g=g, ok=bool(g) and '?' not in ''.join(g))
        if (page, typ) != prev:
            runs.append((page, typ, []))
            prev = (page, typ)
        runs[-1][2].append(lab)
    return [r for r in runs if r[1][0] in 'LR' and len(r[2]) >= 4
            and all(x['angle'] is not None for x in r[2])]


def midranks(v):
    s = sorted(v)
    first = {}
    for i, x in enumerate(s):
        first.setdefault(x, []).append(i + 1)
    return [sum(first[x]) / len(first[x]) for x in v]


def unit(v):
    r = midranks(v)
    m = sum(r) / len(r)
    c = [x - m for x in r]
    n = math.sqrt(sum(x * x for x in c))
    return [x / n for x in c] if n > 0 else [0.0] * len(c)


def gap_mids(angles):
    a = sorted(angles)
    gaps = [(a[(i + 1) % len(a)] - a[i] + (360 if i == len(a) - 1 else 0), a[i]) for i in range(len(a))]
    big = max(g for g, _ in gaps)
    return [(s + g / 2) % 360 for g, s in gaps if g >= big - 1 - 1e-9]


def positions(labels, rule):
    angles = [x['angle'] for x in labels]
    mids = gap_mids(angles)
    if rule == 'first':
        mid = mids[0]
    elif rule == 'last':
        mid = mids[-1]
    else:
        mid = min(mids, key=lambda m: min((m - ORIGIN) % 360, (ORIGIN - m) % 360))
    return midranks([round((a - mid) % 360, 6) for a in angles])


def prepare(rings, pos):
    """(weight, unit x ranks, unit y ranks) per ring"""
    out = []
    for (_, _, labels), p in zip(rings, pos):
        keep = [k for k, x in enumerate(labels) if x['ok']]
        out.append((len(keep), unit([p[k] for k in keep]), unit([len(labels[k]['g']) for k in keep])))
    return out


def stat(prep):
    return sum(n * math.sumprod(x, y) for n, x, y in prep) / sum(n for n, _, _ in prep)


def perm(prep, draws, rng, stop=None):
    obs = abs(stat(prep)) - 1e-12
    total = sum(n for n, _, _ in prep)
    work = [(n, x, list(y)) for n, x, y in prep]
    hits, s1, s2 = 0, 0.0, 0.0
    shuffle, dot = rng.shuffle, math.sumprod
    for _ in range(draws):
        acc = 0.0
        for n, x, y in work:
            shuffle(y)
            acc += n * dot(x, y)
        v = acc / total
        s1 += v
        s2 += v * v
        if abs(v) >= obs:
            hits += 1
            if stop is not None and hits >= stop:
                break
    return hits, math.sqrt(max(s2 / draws - (s1 / draws) ** 2, 0))


def locus(labels):
    return [k + 1 for k in range(len(labels))]


def structure(rings, rule):
    pos = [positions(r[2], rule) for r in rings]
    same = [p == locus(r[2]) for r, p in zip(rings, pos)]
    w = n = 0
    for r, p in zip(rings, pos):
        k = sum(x['ok'] for x in r[2])
        w += k * math.sumprod(unit(p), unit(locus(r[2])))
        n += k
    return pos, same, w / n


def manuscript(rings, draws, say):
    say(f"rings {len(rings)} labels {sum(len(r[2]) for r in rings)} "
        f"unreadable {sum(not x['ok'] for r in rings for x in r[2])}")
    say(f"tied {sum(len(gap_mids([x['angle'] for x in r[2]])) > 1 for r in rings)}")
    S = {rule: structure(rings, rule) for rule in ('first', 'last', 'default')}
    for rule, (_, same, rho) in S.items():
        say(f"equal_{rule} {sum(same)} angle_locus_rho_{rule} {rho:+.6f}")
    lp = [locus(r[2]) for r in rings]
    tests = [('angle_first', rings, S['first'][0]), ('angle_last', rings, S['last'][0]),
             ('angle_default', rings, S['default'][0]), ('locus_all', rings, lp)]
    for rule, name in (('default', 'default'), ('first', 'fixed')):
        same = S[rule][1]
        for flag, kind in ((False, 'differ'), (True, 'equal')):
            sub = [r for r, s in zip(rings, same) if s == flag]
            if kind == 'differ':
                tests.append((f'locus_{kind}_{name}', sub, [locus(r[2]) for r in sub]))
            tests.append((f'angle_{kind}_{name}', sub, [p for p, s in zip(S['first'][0], same) if s == flag]))
    for i, (name, sub, pos) in enumerate(tests):
        prep = prepare(sub, pos)
        hits, sd = perm(prep, draws, random.Random(SEED + i))
        say(f"test {name} rings {len(sub)} labels {sum(len(r[2]) for r in sub)} rho {stat(prep):+.6f} "
            f"sd {sd:.6f} hits {hits} p {(hits + 1) / (draws + 1):.6f}")
    for k, (page, typ, labels) in enumerate(rings):
        n, x, y = prepare([rings[k]], [S['first'][0][k]])[0]
        say(f"ring {page} {typ} {n} {len(labels)} {math.sumprod(x, y):+.6f}")


def synthetic(lines, rings, plant, rng):
    out = list(lines)
    for _, _, labels in rings:
        keep = [k for k, x in enumerate(labels) if x['ok']]
        perm_g = [labels[k]['g'] for k in keep]
        rng.shuffle(perm_g)
        if plant:
            p = positions(labels, 'first') if plant == 'angle' else locus(labels)
            for j, k in enumerate(keep):
                c = 1 - (p[k] - 1) / (len(labels) - 1)
                cut = int(c) + (rng.random() < c - int(c))
                perm_g[j] = perm_g[j][:max(1, len(perm_g[j]) - cut)]
        for k, g in zip(keep, perm_g):
            head = out[labels[k]['line']]
            end = CLOCK.search(head).end()
            out[labels[k]['line']] = head[:end] + ''.join(g)
    return out


def controls(lines, rings, loader, files, draws, say):
    stop = next(h for h in range(draws + 1) if (h + 1) / (draws + 1) >= .01)
    for t, plant in enumerate((None, 'angle', 'locus')):
        found = {'angle': 0, 'locus': 0}
        for f in range(files):
            rng = random.Random(SEED * 100000 + t * 10000 + f)
            got = parse(synthetic(lines, rings, plant, rng), loader)
            assert len(got) == len(rings)
            for test in found:
                pos = [positions(r[2], 'first') if test == 'angle' else locus(r[2]) for r in got]
                found[test] += perm(prepare(got, pos), draws, rng, stop)[0] < stop
        for test, k in found.items():
            say(f"control plant {plant or 'none'} test {test} found {k} of {files} share {k / files:.4f}")


def main():
    path = sys.argv[1]
    draws, files, cdraws = (int(a) for a in sys.argv[2:5]) if len(sys.argv) > 2 else (200000, 400, 2000)
    with open(path, encoding='utf-8', errors='replace') as fh:
        lines = fh.read().split('\n')

    def say(s):
        print(s, flush=True)

    for loader in ('keep', 'drop'):
        rings = parse(lines, loader)
        say(f"== loader {loader} draws {draws} files {files} control_draws {cdraws}")
        manuscript(rings, draws, say)
        if loader == 'keep':
            controls(lines, rings, loader, files, cdraws, say)
        else:
            a, b = parse(lines, 'keep'), rings
            diff = [(r[0], x['line'] + 1) for r, s in zip(a, b) for x, y in zip(r[2], s[2])
                    if (x['ok'], len(x['g'])) != (y['ok'], len(y['g']))]
            say(f"labels_differing_from_keep {len(diff)} {diff}")
            controls(lines, rings, loader, files, cdraws, say)


if __name__ == '__main__':
    main()
