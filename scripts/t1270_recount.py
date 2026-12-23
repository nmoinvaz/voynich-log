"""Recount of the line-final pair test. Usage: t1270_recount.py OUT.json [--blind] [--quick]"""
import json
import math
import random
import re
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

CLASSES = ['q', 'C', 'H', 'o', 'd', 'y', 's', 't', 'k', 'p', 'f', 'X']
PAIRS = [('y', 'o'), ('y', 'd'), ('o', 'q'), ('d', 'q'), ('s', 'q'), ('q', 'C'), ('q', 'H')]
PAIRSET = set(PAIRS)
READINGS = {'ZL3b': 'ZL3b-n.txt', 'IT2a': 'IT2a-n.txt'}
LOCUS = re.compile(r'^<(f[0-9a-zA-Z]+)\.(\d+[a-z]?),(.)([A-Z])([0-9a-z])>\s*(.*)$')


# parse steps the T759 plan leaves open, as the reviewed code (t328 loader, t658 classes) takes them
CODE = {'language_pages_only': True, 'bridge_empty_lines': True, 'at_starts_paragraph': True,
        'tilde_joins': True, 'bench_is_gallows': True,
        'numbered_folios_only': True}
BLIND = {k: False for k in CODE}
GLYPH = re.compile('cth|ckh|cph|cfh|ch|sh|[a-z]')
BENCH = {'ckh': 'k', 'cth': 't', 'cph': 'p', 'cfh': 'f', 'ch': 'C', 'sh': 'H'}


def readable_words(text, rule):
    text = re.sub(r'<!.*?>', '', text)
    text = re.sub(r'<->' if rule['tilde_joins'] else r'<->|<~>', '.', text)
    text = re.sub(r'<.*?>', '', text)
    text = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', text)
    text = text.replace('{', '').replace('}', '').strip()
    return [w for w in re.split(r'[.,]', text) if re.fullmatch('[a-z]+', w)]


def load(path, rule):
    lines, language = [], set()
    for raw in path.read_text(encoding='latin-1').splitlines():
        head = re.match(r'<(f[0-9a-zA-Z]+)>\s.*\$L=[AB]', raw)
        if head:
            language.add(head.group(1))
        m = LOCUS.match(raw)
        if m and m.group(4) == 'P':
            page, text = m.group(1), m.group(6)
            words = readable_words(text, rule)
            if rule['numbered_folios_only'] and not re.fullmatch(r'f\d+[rv]\d?', page):
                continue
            if rule['language_pages_only'] and page not in language:
                continue
            if rule['bridge_empty_lines'] and not words:
                continue
            start = '<%>' in text or (rule['at_starts_paragraph'] and m.group(3) == '@')
            lines.append((page, words, start, '<$>' in text))
    return lines


def classify(glyph, rule):
    if glyph in ('ch', 'sh') or (rule['bench_is_gallows'] and glyph in BENCH):
        return BENCH[glyph]
    return glyph if glyph in set('qodystkpf') else 'X'


def unit_sets(lines, rule):
    sets = {'primary': {}, 'lastglyph': {}, 'near': {}, 'far': {}}
    for up, low in zip(lines, lines[1:]):
        if up[0] != low[0] or up[3] or low[2] or not up[1] or not low[1]:
            continue
        glyphs = [GLYPH.findall(x[1][-1]) for x in (up, low)]
        first = tuple(classify(g[0], rule) for g in glyphs)
        last = tuple(classify(g[-1], rule) for g in glyphs)
        near = 'near' if abs(len(up[1]) - len(low[1])) <= 1 else 'far'
        for name, unit in (('primary', first), (near, first), ('lastglyph', last)):
            sets[name].setdefault(up[0], []).append(unit)
    return sets


def percentile(ordered, q):
    pos = (len(ordered) - 1) * q / 100
    lo = math.floor(pos)
    hi = min(lo + 1, len(ordered) - 1)
    return ordered[lo] + (ordered[hi] - ordered[lo]) * (pos - lo)


def mean_sd(values):
    m = sum(values) / len(values)
    return m, math.sqrt(sum((v - m) ** 2 for v in values) / (len(values) - 1))


class Table:
    def __init__(self, pages):
        self.pages = list(pages.values())
        self.n = sum(len(u) for u in self.pages)
        pair_e = {p: Fraction(0) for p in PAIRS}
        same_e = {c: Fraction(0) for c in CLASSES}
        self.page_oe = []
        for units in self.pages:
            up = Counter(a for a, _ in units)
            low = Counter(b for _, b in units)
            k = len(units)
            for p in PAIRS:
                pair_e[p] += Fraction(up[p[0]] * low[p[1]], k)
            for c in CLASSES:
                same_e[c] += Fraction(up[c] * low[c], k)
            self.page_oe.append((sum(u in PAIRSET for u in units),
                                 float(sum(Fraction(up[a] * low[b], k) for a, b in PAIRS))))
        every = Counter(u for units in self.pages for u in units)
        self.pair_o = {p: every[p] for p in PAIRS}
        self.pair_e = pair_e
        self.same_o = {c: every[(c, c)] for c in CLASSES}
        self.same_e = same_e
        self.o = sum(self.pair_o.values())
        self.e = sum(pair_e.values())
        self.split = [([a for a, _ in u], [b for _, b in u]) for u in self.pages]

    def null(self, draws, rng):
        key = lambda _: rng.random()
        good = {a: frozenset(b for x, b in PAIRS if x == a) for a in CLASSES}
        pages = [([good[a] for a in up], list(low)) for up, low in self.split]
        out = []
        for _ in range(draws):
            total = 0
            for wanted, low in pages:
                low.sort(key=key)
                for w, b in zip(wanted, low):
                    if b in w:
                        total += 1
            out.append(total)
        return out

    def bootstrap(self, draws, rng):
        k = len(self.page_oe)
        out = []
        for _ in range(draws):
            picked = rng.choices(self.page_oe, k=k)
            e = sum(x[1] for x in picked)
            out.append(sum(x[0] for x in picked) / e if e else 0.0)
        return sorted(out)


def cut_of(null):
    above = 0
    hist = Counter(null)
    cut = max(null) + 1
    for t in range(max(null), -1, -1):
        above += hist[t]
        if (1 + above) / (len(null) + 1) >= .05:
            break
        cut = t
    return cut


def score(table, seed, batches):
    null = table.null(10000, random.Random(seed))
    p = (1 + sum(v >= table.o for v in null)) / 10001
    mean, sd = mean_sd(null)
    boot = table.bootstrap(2000, random.Random(seed))
    rng = random.Random(seed * 1000 + 1)
    many = [table.bootstrap(2000, rng) for _ in range(batches)]
    bounds = {}
    for name, q in (('low', 2.5), ('high', 97.5)):
        m, s = mean_sd([percentile(b, q) for b in many])
        bounds[name] = {'first': percentile(boot, q), 'centre': m, 'se': s}
    e = float(table.e)
    return {
        'pairs': table.n, 'pages': len(table.pages), 'o': table.o, 'e': e,
        'oe': table.o / e, 'p': p, 'p_se': math.sqrt(p * (1 - p) / 10000),
        'null_mean': mean, 'null_sd': sd, 'mean_within_4se': abs(mean - e) <= 4 * sd / 100,
        'interval': bounds,
        'pair': {a + '>' + b: [table.pair_o[a, b], float(table.pair_e[a, b])] for a, b in PAIRS},
        'same': {c: [table.same_o[c], float(table.same_e[c])] for c in CLASSES},
        'same_total': [sum(table.same_o.values()), float(sum(table.same_e.values()))],
    }


def plant(table, goal, rng):
    pages = [(up, list(low)) for up, low in table.split]
    for _, low in pages:
        rng.shuffle(low)
    total = sum((a, b) in PAIRSET for up, low in pages for a, b in zip(up, low))
    where = [(i, j) for i, (up, _) in enumerate(pages) for j in range(len(up))]

    def gain(up, low, j, k):
        return (((up[j], low[k]) in PAIRSET) + ((up[k], low[j]) in PAIRSET)
                - ((up[j], low[j]) in PAIRSET) - ((up[k], low[k]) in PAIRSET))

    misses = 0
    while total < goal:
        i, j = rng.choice(where)
        up, low = pages[i]
        k = rng.randrange(len(up))
        g = gain(up, low, j, k)
        if 0 < g <= goal - total:
            low[j], low[k] = low[k], low[j]
            total += g
            misses = 0
        else:
            misses += 1
            if misses > 20000:
                if not any(0 < gain(u, l, a, b) <= goal - total for u, l in pages
                           for a in range(len(u)) for b in range(a)):
                    return total, False
                misses = 0
    return total, True


def gate(table, reps, cut_batches, seed):
    null = table.null(10000, random.Random(seed))
    cut = cut_of(null)
    rng = random.Random(seed * 1000 + 2)
    cuts = [cut_of(table.null(10000, rng)) for _ in range(cut_batches)]
    prob = 1.37 * float(table.e) / table.n
    rng = random.Random(seed * 1000 + 3)
    detected = completed = false = 0
    first = {}
    for i in range(reps):
        goal = sum(rng.random() < prob for _ in range(table.n))
        total, done = plant(table, goal, rng)
        completed += done
        detected += done and total >= cut
        base = table.null(1, rng)[0]
        false += base >= cut
        if i == 19:
            first = {'detected': detected, 'completed': completed, 'false': false}
    mean, sd = mean_sd(null)
    return {
        'pairs': table.n, 'pages': len(table.pages), 'e': float(table.e), 'null_sd': sd,
        'null_sd_se': sd / math.sqrt(20000), 'cut': cut, 'cut_se': mean_sd(cuts)[1],
        'probability': prob, 'reps': reps, 'first20': first,
        'detect_rate': detected / reps, 'completed_rate': completed / reps,
        'false_rate': false / reps,
    }


def main():
    out = Path(sys.argv[1])
    data = Path.home() / 'Source/voynich-log/dl/ivtff'
    quick = '--quick' in sys.argv
    rule = BLIND if '--blind' in sys.argv else CODE
    result = {}
    for name, filename in READINGS.items():
        sets = {k: Table(v) for k, v in unit_sets(load(data / filename, rule), rule).items()}
        if quick:
            result[name] = {k: {'pairs': t.n, 'pages': len(t.pages), 'o': t.o, 'e': float(t.e)}
                            for k, t in sets.items()}
            continue
        result[name] = {k: score(t, 759, 50) for k, t in sets.items()}
        result[name]['gate'] = gate(sets['primary'], 2000, 20, 759)
    out.write_text(json.dumps(result, indent=1, sort_keys=True) + '\n')


if __name__ == '__main__':
    main()
