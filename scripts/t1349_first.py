"""First pass of the T1349 recount, from T709's plan, report and tables only.

Usage: t1349_first.py IVTFF_DIR OUT.json
"""
import json
import math
import os
import random
import re
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1349_lib as lib

FILES = {'ZL': 'ZL3b-n.txt', 'IT': 'IT2a-n.txt', 'GC': 'GC2a-n.txt'}
PAIRS = [('ZL', 'IT'), ('ZL', 'GC'), ('IT', 'GC')]
SEEDS = range(368, 378)
SHUFFLES = 20
DRAWS = 2000
REPLICATES = 10


def read(path):
    languages, lines = {}, {}
    with open(path, encoding='latin-1') as handle:
        for row in handle:
            header = re.match(r'<(f\w+)>\s+<!(.*)>', row)
            if header:
                found = re.search(r'\$L=(\w)', header[2])
                languages[header[1]] = found[1] if found else None
                continue
            locus = re.match(r'<(f\w+)\.(\d+),.(\w)\w*>\s*(.*)', row)
            if not locus or locus[3] != 'P':
                continue
            text = re.sub(r'<![^>]*>|<%>|<\$>|<@[^>]*>', '', locus[4].strip())
            text = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', text)
            text = re.sub(r"[{}']", '', text)
            tokens, gaps = [], []
            for part in re.split(r'<->|<~>', text):
                words = [w for w in re.split(r'[.,]', part) if w]
                tokens += words
                gaps += [i == 0 for i in range(len(words))]
            lines[locus[1], int(locus[2])] = (tokens, gaps)
    return languages, lines


def units(token):
    return re.findall(r'@\d+;|.', token)


def learn(pairs):
    """One EVA string per v101 unit, by repeated best monotone alignment."""
    segment = []
    for gc, eva in pairs:
        n, m = len(gc), len(eva)
        segment.append([eva[round(i * m / n):round((i + 1) * m / n)] for i in range(n)])
    previous = None
    for _ in range(20):
        counts = defaultdict(Counter)
        for ((gc, _), chunks), times in zip(zip(pairs, segment), pairs.values()):
            for unit, chunk in zip(gc, chunks):
                counts[unit][chunk] += times
        table = {u: {k: math.log(v / sum(c.values())) for k, v in c.items()} for u, c in counts.items()}
        mapping = {u: c.most_common(1)[0][0] for u, c in counts.items()}
        if mapping == previous:
            break
        previous = mapping
        segment = [align(gc, eva, table) for gc, eva in pairs]
    return mapping


def align(gc, eva, table):
    m = len(eva)
    best = {0: (0.0, [])}
    for unit in gc:
        step = {}
        for start, (score, path) in best.items():
            for length in range(min(4, m - start) + 1):
                chunk = eva[start:start + length]
                value = score + table[unit].get(chunk, -15.0 - length)
                if start + length not in step or value > step[start + length][0]:
                    step[start + length] = (value, path + [chunk])
        best = step
    return best[m][1] if m in best else [''] * (len(gc) - 1) + [eva]


def glyphs(word):
    return tuple(re.findall(r'cth|ckh|cph|cfh|ch|sh|.', word))


def readings(folder):
    raw = {name: read(os.path.join(folder, path)) for name, path in FILES.items()}
    languages = raw['ZL'][0]
    lines = {name: data[1] for name, data in raw.items()}
    training = Counter()
    for other in ('ZL', 'IT'):
        for key, (tokens, _) in lines['GC'].items():
            target = lines[other].get(key)
            if not target or len(target[0]) != len(tokens):
                continue
            for gc, eva in zip(tokens, target[0]):
                if re.fullmatch('[a-z]+', eva) and not set('?*') & set(gc):
                    training[tuple(units(gc)), eva] += 1
    mapping = learn(training)

    def convert(token, name):
        if name == 'GC':
            parts = units(token)
            if any(u in '?*' or u not in mapping for u in parts):
                return None
            token = ''.join(mapping[u] for u in parts)
        return glyphs(token) if re.fullmatch('[a-z]+', token) else None

    out = {name: {key: ([convert(t, name) for t in tokens], gaps)
                  for key, (tokens, gaps) in data.items()}
           for name, data in lines.items()}
    return languages, out, mapping


def inventory(languages, data):
    counts, classes = {}, {}
    for section in 'AB':
        zl = sorted(k for k in data['ZL'] if languages.get(k[0]) == section)
        row = Counter()
        for key in zl:
            row['ZL'] += 1
            if key not in data['IT'] or key not in data['GC']:
                row['missing'] += 1
                continue
            lengths = {len(data[name][key][0]) for name in FILES}
            same = len(lengths) == 1
            readable = {sum(w is not None for w in data[name][key][0]) for name in ('ZL', 'GC')}
            was_same = len(readable) == 1
            row['same' if same else 'differ'] += 1
            row['same_to_differ'] += was_same and not same
            row['differ_to_same'] += same and not was_same
            classes[key] = (section, 'agree' if same else 'differ')
        counts[section] = dict(row)
    return counts, classes


def events(left, right):
    """Boundary events between two segmentations of one glyph string."""
    def cuts(words):
        at, out = 0, []
        for word in words:
            at += len(word)
            out.append(at)
        return out

    a, b = cuts(left), cuts(right)
    start = 0
    out = []
    for stop in sorted(set(a) & set(b)):
        x = [w for w, end in zip(left, a) if start < end <= stop]
        y = [w for w, end in zip(right, b) if start < end <= stop]
        start = stop
        if len(x) == 1 and len(y) == 1:
            continue
        if len(x) == 1 and len(y) == 2:
            out.append(('split', y[0][-1], y[1][-1]))
        elif len(x) == 2 and len(y) == 1:
            out.append(('merge', x[0][-1], x[1][-1]))
        else:
            out.append(('complex', None, None))
    return out


def boundaries(data, classes):
    table, ends = {}, Counter()
    for section in 'AB':
        for first, second in PAIRS:
            row = Counter(total=0, exact=0, changed=0, split=0, merge=0, complex=0)
            for key, cell in classes.items():
                if cell != (section, 'differ'):
                    continue
                row['total'] += 1
                left, right = data[first][key][0], data[second][key][0]
                if None in left or None in right:
                    continue
                if [g for w in left for g in w] != [g for w in right for g in w]:
                    continue
                row['exact'] += 1
                found = events(left, right)
                row['changed'] += bool(found)
                for kind, internal, last in found:
                    row[kind] += 1
                    if kind != 'complex':
                        ends[section, first, second, kind, 'internal', internal] += 1
                        ends[section, first, second, kind, 'last', last] += 1
            table[f'{section} {first} {second}'] = dict(row)
    return table, {' '.join(k): v for k, v in sorted(ends.items())}


def one_edit(a, b):
    if a == b:
        return True
    if abs(len(a) - len(b)) > 1:
        return False
    if len(a) > len(b):
        a, b = b, a
    i = 0
    while i < len(a) and a[i] == b[i]:
        i += 1
    return a[i + (len(a) == len(b)):] == b[i + 1:]


def divide(words, seed, rounds=30):
    """Soft EM over one cut point per word type; returns each type's best (initial, ending)."""
    rng = random.Random(seed)
    types = sorted(words)
    cuts = {w: [(w, ())] if len(w) == 1 else [(w[:k], w[k:]) for k in range(1, len(w))] for w in types}
    share = []
    for w in types:
        raw = [rng.random() for _ in cuts[w]]
        share.append([r / sum(raw) for r in raw])
    for _ in range(rounds):
        first, second = defaultdict(float), defaultdict(float)
        for w, s in zip(types, share):
            for (a, b), p in zip(cuts[w], s):
                first[a] += words[w] * p
                second[b] += words[w] * p
        share = []
        for w in types:
            raw = [first[a] * second[b] for a, b in cuts[w]]
            total = sum(raw)
            share.append([r / total for r in raw] if total else [1 / len(raw)] * len(raw))
    return {w: cuts[w][max(range(len(s)), key=s.__getitem__)] for w, s in zip(types, share)}


def cell_words(data, name, keys, pages):
    """Per page: readable words, and neighbor pairs that are not near copies."""
    words = [[] for _ in pages]
    pairs = [[] for _ in pages]
    used = 0
    index = {p: i for i, p in enumerate(pages)}
    for key in keys:
        tokens, gaps = data[name][key]
        page = index[key[0]]
        readable = [w for w in tokens if w is not None]
        used += bool(readable)
        words[page] += readable
        for i in range(1, len(tokens)):
            a, b = tokens[i - 1], tokens[i]
            if a is None or b is None or gaps[i] or one_edit(a, b):
                continue
            pairs[page].append((a, b))
    return words, pairs, used


def shuffled(table, rng, times):
    out = []
    for _ in range(times):
        one = []
        for page in table:
            second = [y for _, y in page]
            rng.shuffle(second)
            one.append(Counter((x, y) for (x, _), y in zip(page, second)))
        out.append(one)
    return out


def ratios(words, pairs, split, seed, packed, draws):
    """R per draw for one split seed."""
    link = [[(split[a][1], split[b][1]) for a, b in page] for page in pairs]
    within = [[split[w] for w in page] for page in words]
    rng = random.Random(seed * 1000 + 1)
    top = lib.excess([Counter(p) for p in link], shuffled(link, rng, SHUFFLES), packed, draws)
    bottom = lib.excess([Counter(p) for p in within], shuffled(within, rng, SHUFFLES), packed, draws)
    return [t / b for t, b in zip(top, bottom)]


def mean_rows(rows):
    return [sum(column) / len(rows) for column in zip(*rows)]


def links(languages, data, classes):
    splits = {}
    for section in 'AB':
        pool = Counter()
        for name in FILES:
            for key, (tokens, _) in data[name].items():
                if key in classes and classes[key][0] == section:
                    pool.update(w for w in tokens if w is not None)
        for replicate in range(REPLICATES):
            for seed in SEEDS:
                splits[section, seed + 10 * replicate] = divide(pool, seed + 10 * replicate)
        print('divided', section, flush=True)
    cells, differences = {}, {}
    for section in 'AB':
        for kind in ('agree', 'differ'):
            keys = sorted(k for k, c in classes.items() if c == (section, kind))
            pages = sorted({k[0] for k in keys})
            weights = lib.page_draws(pages, DRAWS, 709)
            packed, unit = lib.pack(weights), lib.pack([[1] * len(pages)])
            point, draw = {}, {}
            for name in FILES:
                words, pairs, used = cell_words(data, name, keys, pages)
                point[name] = [
                    sum(ratios(words, pairs, splits[section, s + 10 * r], s + 10 * r, unit, 1)[0]
                        for s in SEEDS) / len(SEEDS)
                    for r in range(REPLICATES)]
                draw[name] = mean_rows([ratios(words, pairs, splits[section, s], s, packed, DRAWS)
                                        for s in SEEDS])
                cells[f'{section} {kind} {name}'] = dict(
                    pages=len(pages), lines=used, words=sum(map(len, words)),
                    R=summary(point[name], draw[name]))
                print(section, kind, name, round(point[name][0], 4), flush=True)
            for name in ('IT', 'GC'):
                differences[f'{section} {kind} {name}-ZL'] = summary(
                    [a - b for a, b in zip(point[name], point['ZL'])],
                    [a - b for a, b in zip(draw[name], draw['ZL'])])
    return cells, differences


def summary(points, draws):
    low, high = lib.interval(draws)
    se_low, se_high = lib.bound_se(draws)
    return dict(value=points[0], low=low, high=high, se_perm=lib.sd(points),
                se_boot_low=se_low, se_boot_high=se_high)


def self_check():
    lib.check_excess()
    w = [('a', 'b'), ('c',), ('d', 'e')]
    v = [('a',), ('b',), ('c', 'd', 'e')]
    assert events(w, v) == [('split', 'a', 'b'), ('merge', 'c', 'e')]
    assert one_edit(('a', 'b'), ('a',)) and one_edit(('a',), ('b',)) and not one_edit(('a',), ('b', 'c'))


def main(folder, out):
    self_check()
    languages, data, mapping = readings(folder)
    counts, classes = inventory(languages, data)
    table, ends = boundaries(data, classes)
    cells, differences = links(languages, data, classes)
    with open(out, 'w') as handle:
        json.dump(dict(mapping=mapping, counts=counts, boundaries=table, glyphs=ends, cells=cells,
                       differences=differences), handle, indent=1, sort_keys=True)
        handle.write('\n')


if __name__ == '__main__':
    main(*sys.argv[1:])
