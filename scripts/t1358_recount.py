#!/usr/bin/env python3
"""First pass of the T171 recount, under results/t1358/plan.md. Usage: <dl> <out.json> [reps]"""
import json
import math
import random
import re
import statistics
import sys
from collections import Counter
from pathlib import Path

SHARES = (0, .10, .25, .50, .75, 1.0)
DRAWS = 20
MARKS = 1500
BREAK = '|'

LOCUS = re.compile(r'^<(f[^.>,]+\.\d+[a-z]?),[^>]*>(.*)$')


def parse_text(text):
    """Segments of (glyphs, seps); a glyph is None when unreadable, seps[i] follows glyphs[i]."""
    text = re.sub(r'<![^>]*>', '', text)
    text = re.sub(r'<[%$]>|<@[^>]*>', '', text)
    text = re.sub(r'<[-~]>', BREAK, text)
    text = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', text)
    text = text.replace('{', '').replace('}', '').strip()
    if '<' in text or '[' in text:
        raise ValueError('unhandled markup: ' + text)
    segments = []
    for part in text.split(BREAK):
        glyphs, seps, pending = [], [], ''
        for token in re.findall(r'@\d+;|.', part):
            if token in '.,':
                pending += token
                continue
            if token.isspace():
                continue
            if glyphs:
                seps.append(None if not pending else ',' if set(pending) == {','} else '.')
            pending = ''
            glyphs.append(token.lower() if token.isascii() and token.isalpha() else None)
        if glyphs:
            segments.append((glyphs, seps))
    return segments


def read_ivtff(path):
    loci = {}
    for line in path.read_text(encoding='latin-1').splitlines():
        found = LOCUS.match(line)
        if found:
            if found[1] in loci:
                raise ValueError('repeated locus ' + found[1])
            loci[found[1]] = parse_text(found[2])
    return loci


def positions(segments):
    for glyphs, seps in segments:
        for i, sep in enumerate(seps):
            yield glyphs[i], glyphs[i + 1], sep


def uncertain_classes(zl):
    classes = {'mark': [], 'space': [], 'within': []}
    names = {',': 'mark', '.': 'space', None: 'within'}
    for segments in zl.values():
        for a, b, sep in positions(segments):
            if a and b:
                classes[names[sep]].append((a, b))
    return classes


def disputed_classes(zl, it):
    classes = {'mark': [], 'space': [], 'within': []}
    matched = 0
    for locus, segments in zl.items():
        other = it.get(locus)
        if other is None or [g for g, _ in segments] != [g for g, _ in other]:
            continue
        matched += 1
        for (a, b, z), (_, _, i) in zip(positions(segments), positions(other)):
            if not (a and b):
                continue
            if z == '.' and i == '.':
                classes['space'].append((a, b))
            elif (z is None) != (i is None):
                classes['mark'].append((a, b))
            elif z is None and i is None:
                classes['within'].append((a, b))
    return classes, matched


def latin_pairs(path):
    space, within = [], []
    for seg in re.findall(r'<seg[^>]*>(.*?)</seg>', path.read_text(encoding='utf-8'), re.S):
        words = re.findall(r'[a-z]+', seg.lower())
        for n, word in enumerate(words):
            within.extend(zip(word, word[1:]))
            if n:
                space.append((words[n - 1][-1], word[0]))
    return space, within


CLOGC = [0.0] + [c * math.log2(c) for c in range(1, 20000)]


def excess(pairs, rng):
    """MI minus MI with shuffled right glyphs; the marginals cancel."""
    right = [b for _, b in pairs]
    rng.shuffle(right)
    real = math.fsum(map(CLOGC.__getitem__, Counter(pairs).values()))
    shuffled = math.fsum(map(CLOGC.__getitem__, Counter(zip([a for a, _ in pairs], right)).values()))
    return (real - shuffled) / len(pairs)


def ratio(mark, space, within):
    return (mark - space) / (within - space)


def measure(classes, rng):
    n = min(map(len, classes.values()))
    drawn = {k: [] for k in classes}
    for _ in range(DRAWS):
        for name, pool in classes.items():
            drawn[name].append(excess(rng.sample(pool, n), rng))
    means = {k: statistics.fmean(v) for k, v in drawn.items()}
    return ratio(means['mark'], means['space'], means['within']), means, n


def share_of(r, curve):
    for (s0, r0), (s1, r1) in zip(curve, curve[1:]):
        if min(r0, r1) <= r <= max(r0, r1) and r0 != r1:
            return s0 + (s1 - s0) * (r - r0) / (r1 - r0)
    return 0.0 if r < curve[0][1] else 1.0


def latin_draw(pool, marked, n, rng):
    """n unmarked pairs of the pool, without replacement."""
    picked = rng.sample(range(len(pool)), n + len(marked))
    return [pool[i] for i in picked if i not in marked][:n]


def latin_point(space, within, share, rng):
    inside = round(MARKS * share)
    in_at = set(rng.sample(range(len(within)), inside))
    on_at = set(rng.sample(range(len(space)), MARKS - inside))
    mark = [within[i] for i in sorted(in_at)] + [space[i] for i in sorted(on_at)]
    drawn = {'mark': [], 'space': [], 'within': []}
    for _ in range(DRAWS):
        drawn['mark'].append(excess(rng.sample(mark, MARKS), rng))
        drawn['space'].append(excess(latin_draw(space, on_at, MARKS, rng), rng))
        drawn['within'].append(excess(latin_draw(within, in_at, MARKS, rng), rng))
    means = {k: statistics.fmean(v) for k, v in drawn.items()}
    return ratio(means['mark'], means['space'], means['within']), means


def bootstrap(classes, curve, rng):
    n = min(map(len, classes.values()))
    shares = []
    for _ in range(DRAWS):
        mark = excess(rng.choices(classes['mark'], k=len(classes['mark'])), rng)
        space = excess(rng.sample(classes['space'], n), rng)
        within = excess(rng.sample(classes['within'], n), rng)
        shares.append(share_of(ratio(mark, space, within), curve))
    return min(shares), max(shares)


def one_repetition(seed, comma, one, space, within):
    out = {}
    curve = []
    for share in SHARES:
        r, means = latin_point(space, within, share, random.Random(f'latin {seed} {share}'))
        curve.append((share, r))
        out[f'curve_{round(share * 100)}'] = r
        for name, value in means.items():
            out[f'latin_{round(share * 100)}_{name}'] = value
    for label, classes in (('comma', comma), ('one', one)):
        r, means, _ = measure(classes, random.Random(f'{label} {seed}'))
        out[f'{label}_r'] = r
        out[f'{label}_share'] = share_of(r, curve)
        for name, value in means.items():
            out[f'{label}_{name}'] = value
    out['boot_lo'], out['boot_hi'] = bootstrap(comma, curve, random.Random(f'boot {seed}'))
    return out


def main():
    dl, target = Path(sys.argv[1]), Path(sys.argv[2])
    reps = int(sys.argv[3]) if len(sys.argv) > 3 else 40
    zl = read_ivtff(dl / 'ivtff' / 'ZL3b-n.txt')
    it = read_ivtff(dl / 'ivtff' / 'IT2a-n.txt')
    comma = uncertain_classes(zl)
    one, matched = disputed_classes(zl, it)
    space, within = latin_pairs(dl / 'bible' / 'Latin.xml')
    counts = {'zl_loci': len(zl), 'it_loci': len(it), 'matched_loci': matched,
              'comma': {k: len(v) for k, v in comma.items()},
              'one': {k: len(v) for k, v in one.items()},
              'latin': {'space': len(space), 'within': len(within)}}
    print(json.dumps(counts))
    runs = [one_repetition(seed, comma, one, space, within) for seed in range(reps)]
    values = {k: {'mean': statistics.fmean(r[k] for r in runs),
                  'sd': statistics.stdev(r[k] for r in runs) if reps > 1 else 0.0}
              for k in runs[0]}
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps({'reps': reps, 'counts': counts, 'values': values}, indent=1) + '\n')
    for key, value in values.items():
        print(f"{key:22s} {value['mean']:+.4f} {value['sd']:.4f}")


if __name__ == '__main__':
    main()
