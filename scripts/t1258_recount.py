#!/usr/bin/env python3
"""Recount of the seven opening pairs by hand and section, from IVTFF files."""
import hashlib
import json
import math
import random
import re
import sys
from pathlib import Path

DATA = Path.home() / 'Source/voynich-log/dl/ivtff'
FILES = {'ZL3b': 'ZL3b-n.txt', 'IT2a': 'IT2a-n.txt'}
PAIRS = [('y', 'o'), ('y', 'd'), ('o', 'q'), ('d', 'q'), ('s', 'q'), ('q', 'ch'), ('q', 'sh')]
NAMES = [a + '>' + b for a, b in PAIRS]
SYM = ['other', 'y', 'o', 'd', 's', 'q', 'ch', 'sh']
CODE = {s: i for i, s in enumerate(SYM)}
HIT = [[0] * len(SYM) for _ in SYM]
for k, (a, b) in enumerate(PAIRS):
    HIT[CODE[a]][CODE[b]] = 1
DRAWS = 10000
SEED = 1258
RATIO = 1.3701
REPLICATES = 1000


def first_class(text):
    text = re.sub(r'<![^>]*>', '', text)
    text = text.replace('<%>', '').replace('<$>', '')
    text = text.replace('<->', '.').replace('<~>', '.')
    text = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', text)
    text = text.replace('{', '').replace('}', '')
    text = re.sub(r'@\d+;', '*', text)
    text = text.lstrip('., \t')
    if text[:2] in ('ch', 'sh'):
        return CODE[text[:2]]
    return CODE.get(text[:1], 0)


def load(name):
    """Return page headers and paragraphs as (page, [class codes])."""
    pages, paragraphs, open_par, page = {}, [], None, None
    for raw in (DATA / FILES[name]).read_text(encoding='latin-1').splitlines():
        if raw.startswith('#') or not raw.startswith('<'):
            continue
        head = re.match(r'<(f\w+)>\s*(.*)$', raw)
        if head:
            page, open_par = head.group(1), None
            pages[page] = dict(re.findall(r'\$(\w)=(\w+)', head.group(2)))
            continue
        locus = re.match(r'<f\w+\.\w+,.(\w)\w*(?:;\w)?>\s*(.*)$', raw)
        if not locus or locus.group(1) != 'P':
            continue
        text = locus.group(2)
        if '<%>' in text or open_par is None:
            open_par = []
            paragraphs.append((page, open_par))
        open_par.append(first_class(text))
        if '<$>' in text:
            open_par = None
    return pages, paragraphs


def load_reviewed(name):
    """The reviewed code's convention, found after the first pass; see unstated.csv."""
    pages, lang, rows = {}, {}, []
    for raw in (DATA / FILES[name]).read_text(encoding='utf-8').splitlines():
        head = re.match(r'<(f\d+[rv]\d?)>\s*<!(.*)>', raw)
        if head:
            pages[head.group(1)] = dict(re.findall(r'\$(\w)=(\w+)', head.group(2)))
            lang[head.group(1)] = pages[head.group(1)].get('L')
            continue
        locus = re.match(r'<(f\d+[rv]\d?)\.\d+,([@+*=~&]?)P\w?>\s*(.*)', raw)
        if not locus:
            continue
        page, mark = locus.group(1), locus.group(2)
        text = re.sub(r'\[([^:\]]*)(:[^\]]*)?\]', r'\1', locus.group(3)).replace('<->', '.')
        start = '<%>' in text or mark == '@'
        text = re.sub(r'\{([^}]*)\}', r'\1', re.sub(r'<[^>]*>', '', text)).replace(',', '.')
        words = [w for w in text.split('.') if re.fullmatch('[a-z]+', w)]
        if words:
            rows.append((lang.get(page), page, first_class(words[0]), start))
    paragraphs = []
    for wanted in 'AB':
        current = None
        for language, page, code, start in rows:
            if language != wanted:
                continue
            if start or current is None or current[0] != page:
                current = (page, [])
                paragraphs.append(current)
            current[1].append(code)
    return pages, paragraphs


def total(paragraphs):
    return sum(HIT[a][b] for p in paragraphs for a, b in zip(p, p[1:]))


def per_pair(paragraphs):
    out = [0] * len(PAIRS)
    index = {(CODE[a], CODE[b]): k for k, (a, b) in enumerate(PAIRS)}
    for p in paragraphs:
        for pair in zip(p, p[1:]):
            if pair in index:
                out[index[pair]] += 1
    return out


def middle(p):
    return range(2, len(p) - 1)


def expectation(paragraphs):
    """Exact expected count of each pair when middle lines are shuffled."""
    out = [0.0] * len(PAIRS)
    for p in paragraphs:
        mid = [p[i] for i in middle(p)]
        m = len(mid)
        moving = set(middle(p))
        count = [mid.count(c) for c in range(len(SYM))]
        for i in range(len(p) - 1):
            for k, (a, b) in enumerate(PAIRS):
                a, b = CODE[a], CODE[b]
                if i in moving and i + 1 in moving:
                    out[k] += count[a] * count[b] / (m * (m - 1))
                elif i in moving:
                    out[k] += count[a] / m * (p[i + 1] == b)
                elif i + 1 in moving:
                    out[k] += (p[i] == a) * count[b] / m
                else:
                    out[k] += p[i] == a and p[i + 1] == b
    return out


class Shuffler:
    def __init__(self, paragraphs):
        self.fixed = 0
        self.moving = []
        for p in paragraphs:
            if len(p) - 3 >= 2:
                self.moving.append(p)
            else:
                self.fixed += total([p])

    def draw(self, rng):
        t, out = self.fixed, []
        for p in self.moving:
            mid = p[2:-1]
            rng.shuffle(mid)
            q = p[:2] + mid + p[-1:]
            out.append(q)
            prev = q[0]
            for c in q[1:]:
                t += HIT[prev][c]
                prev = c
        return t, out


def around(q, i, j):
    edges = {i - 1, i, j - 1, j}
    return sum(HIT[q[e]][q[e + 1]] for e in edges if 0 <= e < len(q) - 1)


def plant(shuffler, target, rng):
    t, paragraphs = shuffler.draw(rng)
    swaps = [(n, i, j) for n, p in enumerate(paragraphs)
             for i in middle(p) for j in middle(p) if i < j]
    for _ in range(200000):
        if t >= target:
            break
        n, i, j = swaps[rng.randrange(len(swaps))]
        q = paragraphs[n]
        if q[i] == q[j]:
            continue
        before = around(q, i, j)
        q[i], q[j] = q[j], q[i]
        gain = around(q, i, j) - before
        if gain > 0:
            t += gain
        else:
            q[i], q[j] = q[j], q[i]
    return t


def greedy_swaps(q):
    out = []
    for i in range(2, len(q) - 2):
        for j in range(i + 1, len(q) - 1):
            if q[i] != q[j]:
                before = around(q, i, j)
                q[i], q[j] = q[j], q[i]
                gain = around(q, i, j) - before
                q[i], q[j] = q[j], q[i]
                if gain > 0:
                    out.append((i, j, gain))
    return out


def plant_reviewed(shuffler, target, rng):
    """Apply one swap at a time, uniform over all gaining swaps that do not overshoot."""
    t, paragraphs = shuffler.draw(rng)
    cache = [greedy_swaps(q) for q in paragraphs]
    while t < target:
        room = target - t
        choices = [(n, i, j, g) for n, c in enumerate(cache) for i, j, g in c if g <= room]
        if not choices:
            break
        n, i, j, gain = choices[rng.randrange(len(choices))]
        q = paragraphs[n]
        q[i], q[j] = q[j], q[i]
        cache[n] = greedy_swaps(q)
        t += gain
    return t


def gate(paragraphs, ratio, planter):
    shuffler = Shuffler(paragraphs)
    rng = random.Random(SEED)
    null = sorted(shuffler.draw(rng)[0] for _ in range(DRAWS))
    exact = expectation(paragraphs)
    target = int(ratio * sum(exact) + .5)

    def p_value(t):
        return (1 + sum(x >= t for x in null)) / (DRAWS + 1)

    cut = next(t for t in range(int(sum(exact)), null[-1] + 2) if p_value(t) < .01)
    spread = math.sqrt(.99 * .01 / DRAWS)
    low, high = (null[int((.99 + s * spread) * DRAWS)] for s in (-1, 1))

    def plants(rng, n):
        totals = [planter(shuffler, target, rng) for _ in range(n)]
        completed = sum(t >= target for t in totals)
        return completed, sum(t >= target and p_value(t) < .01 for t in totals)

    completed, detected = plants(random.Random(SEED + 1), 20)
    completed_r, detected_r = plants(random.Random(SEED + 2), REPLICATES)
    rng = random.Random(SEED + 3)
    false = sum(p_value(shuffler.draw(rng)[0]) < .01 for _ in range(20))
    return null, {
        'exact': sum(exact), 'exact_pairs': exact, 'planted': target, 'cut': cut,
        'cut_se': max(.5, (high - low) / 2), 'completed': completed, 'detected': detected,
        'completed_q': (completed_r + .5) / (REPLICATES + 1),
        'detected_q': (detected_r + .5) / (REPLICATES + 1),
        'false': false, 'false_f': sum(x >= cut for x in null) / DRAWS,
        'null_mean': sum(null) / DRAWS, 'testable': detected >= 16}


def run(name, sections, loader, ratio, planter):
    pages, paragraphs = loader(name)
    members = {}
    for page, p in paragraphs:
        hand = pages[page].get('H')
        if hand is None:
            continue
        sec = sections[page]
        members.setdefault((hand + '|' + sec, 'hand'), []).append(p)
        members.setdefault(('*|' + sec, 'pooled'), []).append(p)
        if sec == 'H' and pages[page].get('L') == 'B' and hand in ('2', '3'):
            members.setdefault(('2+3|H-B', 'pooled'), []).append(p)
    groups = {}
    for (key, kind), ps in sorted(members.items(), key=lambda kv: (kv[0][1], kv[0][0])):
        g = {'kind': kind, 'paragraphs': len(ps), 'lines': sum(map(len, ps))}
        groups[key] = g
        if len(ps) < 30 or g['lines'] < 50:
            continue
        null, result = gate(ps, ratio, planter)
        g.update(result)
        g['observed'] = total(ps)
        g['observed_pairs'] = per_pair(ps)
        g['ratio'] = g['observed'] / g['exact']
        g['p'] = (1 + sum(x >= g['observed'] for x in null)) / (DRAWS + 1)
        print(name, key, g['paragraphs'], g['lines'], g['observed'], round(g['exact'], 1),
              round(g['p'], 4), file=sys.stderr, flush=True)
    verdicts = {}
    for hand in sorted({k.split('|')[0] for k, g in groups.items() if g['kind'] == 'hand'}):
        ps = [g['p'] for k, g in groups.items()
              if g['kind'] == 'hand' and k.split('|')[0] == hand and g.get('testable')]
        if len(ps) < 2:
            verdicts[hand] = 'untestable'
        elif all(p < .01 for p in ps):
            verdicts[hand] = 'across sections'
        elif any(p < .01 for p in ps) and any(p > .05 for p in ps):
            verdicts[hand] = 'section-bound'
        else:
            verdicts[hand] = 'mixed'
    everything = [p for _, p in paragraphs]
    hands = {}
    for key, g in groups.items():
        if g['kind'] == 'hand':
            h = hands.setdefault(key.split('|')[0], [0, 0, 0])
            h[0] += g['paragraphs']
            h[1] += g['lines']
    for page, p in paragraphs:
        if pages[page].get('H') is not None:
            hands[pages[page]['H']][2] += total([p])
    return {'hand_sums': hands, 'groups': groups, 'verdicts': verdicts,
            'all': {'paragraphs': len(everything), 'lines': sum(map(len, everything)),
                    'observed': total(everything), 'pairs': per_pair(everything), 'exact': sum(expectation(everything))}}


def main():
    reviewed = sys.argv[2:] == ['reviewed']
    loader, planter = (load_reviewed, plant_reviewed) if reviewed else (load, plant)
    zl_pages, zl = loader('ZL3b')
    ratio = RATIO
    if reviewed:
        ratio = 647 / sum(expectation([p for _, p in zl]))
    sections = {page: h.get('I') for page, h in zl_pages.items()}
    out = {'sha256': {f: hashlib.sha256((DATA / f).read_bytes()).hexdigest()
                      for f in FILES.values()}, 'ratio': ratio}
    for name in FILES:
        out[name] = run(name, sections, loader, ratio, planter)
    Path(sys.argv[1]).write_text(json.dumps(out, indent=1, sort_keys=True) + '\n')


if __name__ == '__main__':
    main()
