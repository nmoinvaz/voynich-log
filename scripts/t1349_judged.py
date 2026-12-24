"""Judged pass of the T1349 recount, under T709's conventions, reimplemented.

Usage: t1349_judged.py IVTFF_DIR OUT_DIR
Writes values.json, checks.csv and unstated.csv. Reads the pooled v101 table (data) from results/t442
and the first pass's learned table from results/t1349/first-pass.
"""
import csv
import json
import math
import os
import re
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1349_first as first
import t1349_lib as lib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMES = ('ZL', 'IT', 'GC')
FILES = {'ZL': 'ZL3b-n.txt', 'IT': 'IT2a-n.txt', 'GC': 'GC2a-n.txt'}
LONG = {'ZL': 'ZL', 'IT': 'IT2a', 'GC': 'GC2a'}
SEEDS = range(368, 378)
SHUFFLES, TOP, ROUNDS = 20, 40, 30
SWITCHES = {
    'fros': 'keep the fRos pages',
    'apostrophe': "drop ' inside words instead of making the word unreadable",
    'tilde': 'split words at <~> in the ending-link reader',
    'gap': 'no neighbor pair across a drawing gap',
    'unreadable': 'no neighbor pair across an unreadable word',
    'gc_table': 'first-pass learned v101 table instead of the pooled T442 table',
    'split': 'first-pass soft EM division with random starts',
    'table': 'every part kept instead of the 40 commonest, others pooled',
    'readable': 'T646 readable counts from ZL3b and GC2a only',
}


def pcg_integers(seed, bound, count):
    """numpy.random.default_rng(seed).integers(bound, size=count) for bound < 2**32."""
    mask32, mask64, mask128 = 2**32 - 1, 2**64 - 1, 2**128 - 1
    constant = [0x43b0d7e5]

    def hashmix(value):
        value ^= constant[0]
        constant[0] = constant[0] * 0x931e8875 & mask32
        value = value * constant[0] & mask32
        return value ^ value >> 16

    pool = [hashmix(seed if i == 0 else 0) for i in range(4)]
    for source in range(4):
        for target in range(4):
            if source != target:
                mixed = (0xca01f9dd * pool[target] - 0x4973f715 * hashmix(pool[source])) & mask32
                pool[target] = mixed ^ mixed >> 16
    words, factor = [], 0x8b51f9dd
    for i in range(8):
        value = pool[i % 4] ^ factor
        factor = factor * 0x58f38ded & mask32
        value = value * factor & mask32
        words.append(value ^ value >> 16)
    state64 = [words[2 * i] | words[2 * i + 1] << 32 for i in range(4)]
    increment = ((state64[2] << 64 | state64[3]) << 1 | 1) & mask128
    multiplier = 0x2360ed051fc65da44385df649fccf645
    state = (increment + (state64[0] << 64 | state64[1])) & mask128
    state = (state * multiplier + increment) & mask128

    def stream():
        nonlocal state
        while True:
            state = (state * multiplier + increment) & mask128
            value = ((state >> 64) ^ state) & mask64
            turn = state >> 122
            value = (value >> turn | value << (64 - turn)) & mask64
            yield value & mask32
            yield value >> 32

    draw = stream()
    out = []
    threshold = (2**32 - bound) % bound
    for _ in range(count):
        product = next(draw) * bound
        while product & mask32 < threshold:
            product = next(draw) * bound
        out.append(product >> 32)
    return out


def numpy_draws(pages, draws):
    n = len(pages)
    flat = pcg_integers(709, n, draws * n)
    out = []
    for d in range(draws):
        row = [0] * n
        for p in flat[d * n:(d + 1) * n]:
            row[p] += 1
        out.append(row)
    return out


def patterns(config):
    page = r'f\w+' if config['fros'] else r'f\d+[rv]\d?'
    return (re.compile(rf'<({page})>\s*<!(.*)>'),
            re.compile(rf'<({page})\.(\d+),([@+*=~&/!]?)([A-Z]\w?)>\s*(.*)'))


def render(row, table):
    """One v101 locus text in EVA letters."""
    out = []
    for piece in re.split(r'(<[^>]*>|[.,])', row):
        if not piece or piece.startswith('<') or piece in '.,':
            out.append(piece)
            continue
        piece = re.sub(r'\[([^:\]]*)(:[^\]]*)?\]', r'\1', piece)
        piece = re.sub(r'\{([^}]*)\}', r'\1', piece)
        out.append(''.join(table.get(u, '?') for u in re.findall(r'@\d{3};|.', piece) if not u.isspace()))
    return ''.join(out)


def tokens(text):
    """Every word slot of a locus, as the alignment counts them."""
    text = re.sub(r'\[([^:\]]*)(:[^\]]*)?\]', r'\1', text)
    text = re.sub(r'<!.*?>|<@[^>]*>', '', text)
    text = re.sub(r'\{([^}]*)\}', r'\1', text).replace('<%>', '').replace('<$>', '')
    text = text.replace('<->', '.').replace('<~>', '.')
    text = re.sub(r'<[^>]*>', '', text)
    return [w for w in (re.sub(r'\s', '', part) for part in re.split(r'[.,]', text)) if w]


def word(token, config):
    if config['apostrophe']:
        token = token.replace("'", '')
    return first.glyphs(token) if re.fullmatch('[a-z]+', token) else None


def slots(text, config):
    """(word or None, follows a drawing gap) per piece, as the ending-link reader sees them."""
    text = re.sub(r'\[([^:\]]*)(:[^\]]*)?\]', r'\1', text).replace('<->', '\x01')
    if config['tilde']:
        text = text.replace('<~>', '.')
    text = re.sub(r'\{([^}]*)\}', r'\1', re.sub(r'<[^>]*>', '', text)).replace(',', '.')
    out = []
    for part, stretch in enumerate(text.split('\x01')):
        gap = part > 0
        for token in stretch.split('.'):
            if token:
                out.append((word(token, config), gap))
                gap = False
    return out


def readings(folder, config):
    with open(os.path.join(ROOT, 'results/t442/t442b_tables.json')) as handle:
        table = json.load(handle)['GC']
    if config['gc_table']:
        with open(os.path.join(ROOT, 'results/t1349/first-pass/first.json')) as handle:
            table = json.load(handle)['mapping']
    head, locus = patterns(config)
    out = {}
    for name in NAMES:
        language, lines = {}, {}
        with open(os.path.join(folder, FILES[name]), encoding='utf-8') as handle:
            for raw in handle:
                header = head.match(raw)
                if header:
                    language[header[1]] = dict(re.findall(r'\$(\w)=(\w+)', header[2])).get('L')
                    continue
                m = locus.match(raw.rstrip('\n'))
                if not m or not m[4].startswith('P'):
                    continue
                key = m[1], int(m[2])
                assert key not in lines, key
                text = render(m[5], table) if name == 'GC' else m[5]
                lines[key] = dict(all=[word(t, config) for t in tokens(text)], slots=slots(text, config))
        out[name] = language, lines
    return out


def inventory(data, config):
    language = data['ZL'][0]
    lines = {name: data[name][1] for name in NAMES}
    counted = ('ZL', 'GC') if config['readable'] else NAMES
    rows, groups = {}, {}
    for section in 'AB':
        zl = [k for k in lines['ZL'] if language.get(k[0]) == section]
        common = [k for k in zl if k in lines['IT'] and k in lines['GC']]
        same = [k for k in common
                if lines['ZL'][k]['all'] and len({len(lines[n][k]['all']) for n in NAMES}) == 1]
        differ = sorted(set(common) - set(same))
        equal = {k for k in common
                 if len({sum(w is not None for w, _ in lines[n][k]['slots']) for n in counted}) == 1}
        rows[section] = [len(zl), len(zl) - len(common), len(same), len(differ),
                         len(set(same) - equal), len(set(differ) & equal)]
        groups[section, 'agree'] = sorted(same)
        groups[section, 'differ'] = differ
    return rows, groups


def boundaries(data, groups):
    rows, ends = {}, Counter()
    for section in 'AB':
        for one, two in first.PAIRS:
            row = Counter()
            for key in groups[section, 'differ']:
                left, right = data[one][1][key]['all'], data[two][1][key]['all']
                if not left or not right or None in left or None in right:
                    continue
                if [g for w in left for g in w] != [g for w in right for g in w]:
                    continue
                found = first.events(left, right)
                row['exact'] += 1
                row['changed'] += bool(found)
                for kind, internal, last in found:
                    row[kind] += 1
                    if kind != 'complex':
                        ends[section, LONG[one], LONG[two], kind, 'internal', internal] += 1
                        ends[section, LONG[one], LONG[two], kind, 'last', last] += 1
            rows[section, LONG[one], LONG[two]] = [len(groups[section, 'differ'])] + [
                row[k] for k in ('exact', 'changed', 'split', 'merge', 'complex')]
    return rows, ends


def pooled(data, section):
    count = Counter()
    for name in NAMES:
        language, lines = data[name]
        for key, line in lines.items():
            if language.get(key[0]) == section:
                count.update(w for w, _ in line['slots'] if w is not None)
    return count


def split_parts(count):
    """T362's hard EM over one cut per word type."""
    cuts = {w: [(w[:i], w[i:]) for i in range(1, len(w))] or [(w, ())] for w in count}
    heads, tails = Counter(), Counter()
    for w, n in count.items():
        for a, b in cuts[w]:
            heads[a] += n / len(cuts[w])
            tails[b] += n / len(cuts[w])
    pick = {}
    for _ in range(ROUNDS):
        new = {w: max(cuts[w], key=lambda c: (math.log(heads[c[0]] + .1) + math.log(tails[c[1]] + .1), -len(c[0])))
               for w in count}
        if new == pick:
            break
        pick = new
        heads, tails = Counter(), Counter()
        for w, n in count.items():
            heads[pick[w][0]] += n
            tails[pick[w][1]] += n
    return pick


def symbols(count, config, seed):
    """word -> (initial symbol, ending symbol)."""
    if config['split']:
        return first.divide(count, seed)
    split = split_parts(count)
    if config['table']:
        return split
    heads, tails = Counter(), Counter()
    for w, n in count.items():
        heads[split[w][0]] += n
        tails[split[w][1]] += n
    rows = {p for p, _ in heads.most_common(TOP)}
    cols = set([s for s, _ in tails.most_common(TOP + 1) if s][:TOP])
    return {w: (a if a in rows else 'OTHER', b if b in cols else ('EMPTY' if not b else 'OTHER'))
            for w, (a, b) in split.items()}


def cell(data, name, section, keys, config):
    """Per page in file order: word lists of each line, and neighbor pairs that are not near copies."""
    language, lines = data[name]
    wanted = set(keys)
    pages, used, total = {}, 0, 0
    for key, line in lines.items():
        if key not in wanted or language.get(key[0]) != section:
            continue
        kept = [(i, w) for i, (w, _) in enumerate(line['slots']) if w is not None]
        if not kept:
            continue
        used += 1
        total += len(kept)
        words, pairs = pages.setdefault(key[0], ([], []))
        words += [w for _, w in kept]
        for (i, a), (j, b) in zip(kept, kept[1:]):
            if config['unreadable'] and j != i + 1:
                continue
            if config['gap'] and any(gap for _, gap in line['slots'][i + 1:j + 1]):
                continue
            if a != b and not first.one_edit(a, b):
                pairs.append((a, b))
    return pages, used, total


def ratios(pages, order, split, seed, packed, draws):
    """R per draw for one seed, pairs shuffled first and words second from one generator."""
    rng = first.random.Random(seed)
    tops = []
    for part in ('link', 'within'):
        table = [[(split[a][1], split[b][1]) for a, b in pairs] if part == 'link'
                 else [split[w] for w in words] for words, pairs in pages.values()]
        obs = [Counter() for _ in order]
        for page, rows in zip(pages, table):
            obs[order[page]] = Counter(rows)
        shuffles = []
        for _ in range(SHUFFLES):
            one = [Counter() for _ in order]
            for page, rows in zip(pages, table):
                second = [y for _, y in rows]
                rng.shuffle(second)
                one[order[page]] = Counter((x, y) for (x, _), y in zip(rows, second))
            shuffles.append(one)
        tops.append(lib.excess(obs, shuffles, packed, draws))
    return [a / b for a, b in zip(*tops)]


def average(rows):
    out = rows[0]
    for row in rows[1:]:
        out = [a + b for a, b in zip(out, row)]
    return [a / len(rows) for a in out]


def splits_for(data, config, replicates, offset):
    out = {}
    for section in 'AB':
        count = pooled(data, section)
        fixed = None if config['split'] else symbols(count, config, 0)
        for r in range(replicates):
            for seed in SEEDS:
                s = seed + offset + 10 * r
                out[section, s] = fixed or symbols(count, config, s)
    return out


def links(data, groups, config, draws, sampler, replicates=1, offset=0):
    """Point values per replicate and bootstrap values for each section, class and reading."""
    splits = splits_for(data, config, replicates, offset)
    out = {}
    for section in 'AB':
        for kind in ('agree', 'differ'):
            keys = groups[section, kind]
            names = sorted({k[0] for k in keys})
            order = {p: i for i, p in enumerate(names)}
            packed = lib.pack(sampler(names, draws))
            unit = lib.pack([[1] * len(names)])
            for name in NAMES:
                pages, used, total = cell(data, name, section, keys, config)
                points = [average([ratios(pages, order, splits[section, s + offset + 10 * r],
                                          s + offset + 10 * r, unit, 1) for s in SEEDS])[0]
                          for r in range(replicates)]
                values = average([ratios(pages, order, splits[section, s + offset], s + offset,
                                         packed, draws) for s in SEEDS])
                out[section, kind, name] = dict(pages=len(names), lines=used, words=total,
                                                points=points, draws=values)
    return out


def summarize(points, draws, spread):
    low, high = lib.interval(draws)
    out = dict(value=points[0], low=low, high=high)
    if spread:
        boot = lib.bound_se(draws)
        perm = lib.sd(points)
        out['se'] = dict(value=perm, low=math.hypot(boot[0], perm), high=math.hypot(boot[1], perm))
    return out


def differences(cells, spread):
    out = {}
    for section in 'AB':
        for kind in ('agree', 'differ'):
            for name in ('IT', 'GC'):
                one, zl = cells[section, kind, name], cells[section, kind, 'ZL']
                out[section, kind, LONG[name]] = summarize(
                    [a - b for a, b in zip(one['points'], zl['points'])],
                    [a - b for a, b in zip(one['draws'], zl['draws'])], spread)
    return out


def two_readers(data, config):
    """T646's ZL3b and GC2a ratios on lines with equal and unequal readable counts."""
    def readable(name, key):
        return sum(w is not None for w, _ in data[name][1][key]['slots'])

    common = [k for k in data['ZL'][1] if k in data['GC'][1]]
    groups = dict(equal=[k for k in common if readable('ZL', k) == readable('GC', k)])
    groups['unequal'] = sorted(set(common) - set(groups['equal']))
    splits = splits_for(data, config, 1, 0)
    out = {}
    for section in 'AB':
        for kind, keys in groups.items():
            names = sorted({k[0] for k in keys})
            order = {p: i for i, p in enumerate(names)}
            unit = lib.pack([[1] * len(names)])
            for name in ('ZL', 'GC'):
                pages = cell(data, name, section, keys, config)[0]
                out[section, kind, LONG[name]] = average(
                    [ratios(pages, order, splits[section, s], s, unit, 1) for s in SEEDS])[0]
    return out, {k: len(v) for k, v in groups.items()}


def reading_flags(diffs):
    flags = {}
    for section in 'AB':
        for name in ('IT2a', 'GC2a'):
            d = diffs[section, 'agree', name]
            flags[f'{section} agree {name}-ZL includes 0'] = d['low'] <= 0 <= d['high']
        flags[f'{section} differ GC2a-ZL above 0'] = diffs[section, 'differ', 'GC2a']['low'] > 0
    d = diffs['A', 'differ', 'IT2a']
    flags['A differ IT2a-ZL includes 0'] = d['low'] <= 0 <= d['high']

    def crosses(kind):
        return all(diffs['A', kind, n]['low'] <= 0 <= diffs['A', kind, n]['high'] for n in ('IT2a', 'GC2a'))

    decision = ('reader-independent' if crosses('differ') else 'spacing-dependent') if crosses('agree') else 'mixed'
    flags['A rule gives spacing-dependent'] = decision == 'spacing-dependent'
    return flags


def table_rows(path, title):
    """(line number, cells) of the table under a heading, or with a given header row."""
    with open(os.path.join(ROOT, path), encoding='utf-8') as handle:
        lines = handle.read().splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith(title))
    out, seen = [], 0
    for i in range(start + (not title.startswith('|')), len(lines)):
        if lines[i].startswith('|'):
            seen += 1
            if seen > 2:
                out.append((i + 1, [c.strip() for c in lines[i].strip('|').split('|')]))
        elif seen:
            break
    return out


def line_of(path, start):
    with open(os.path.join(ROOT, path), encoding='utf-8') as handle:
        return next(i for i, line in enumerate(handle, 1) if line.startswith(start))


class Checks:
    def __init__(self):
        self.rows = []

    def add(self, name, source, target, got, tolerance=0.0, deciding=False, other=''):
        def passes(value):
            if isinstance(target, float):
                return abs(value - target) <= tolerance + 1e-12
            return value == target

        self.rows.append(dict(
            name=name, t709=target, recount=f'{got:.6f}' if isinstance(got, float) else got,
            tolerance=f'{tolerance:.6f}' if isinstance(target, float) else 'exact',
            pass_=passes(got), deciding=deciding, source=source,
            independent='' if other == '' else f'{other:.6f}' if isinstance(other, float) else other,
            independent_pass='' if other == '' else passes(other)))


def tolerance(se, half):
    return 4 * math.sqrt(2) * se + half


F797 = [
    ('A', 'agree', 'GC2a', (.011, -.009, .032)),
    ('A', 'differ', 'GC2a', (.040, .021, .079)),
    ('A', 'differ', 'IT2a', (-.018, -.043, .016)),
    ('B', 'agree', 'GC2a', (.003, -.003, .009)),
    ('B', 'differ', 'GC2a', (.024, .016, .035)),
]


def compare(results, independent):
    checks = Checks()
    diffs, other = results['differences'], independent['differences']
    finding = f"findings.csv:{line_of('findings.csv', 'F797,')}"
    for section, kind, name, values in F797:
        for field, target in zip(('value', 'low', 'high'), values):
            got = diffs[section, kind, name]
            checks.add(f'F797 {section} {kind} {name}-ZL {field}', finding, target, got[field],
                       tolerance(got['se'][field], .0005), True, other[section, kind, name][field])
    for index, label, target in ((3, 'splits', 693), (4, 'merges', 62)):
        got = results['boundaries']['B', 'ZL', 'GC2a'][index]
        checks.add(f'F797 B differ ZL to GC2a {label}', finding, target, got, deciding=True)
    flags, others = reading_flags(diffs), reading_flags(other)
    for name, got in flags.items():
        checks.add(f'reading: {name}', 'results/t709/tables.md', True, got, deciding=True, other=others[name])

    path = 'results/t709/tables.md'
    for n, c in table_rows(path, '## Two-reader reproduction'):
        for name, target in zip(('ZL', 'GC2a'), c[2:]):
            checks.add(f'two readers {c[0]} {c[1]} {name}', f'{path}:{n}', float(target),
                       results['two_readers'][c[0], c[1], name], .0005)
    for n, c in table_rows(path, '## Three-way counts'):
        for label, target, got in zip(('ZL', 'missing', 'same', 'differ', 'same-to-differ', 'differ-to-same'),
                                      c[1:], results['counts'][c[0]]):
            checks.add(f'counts {c[0]} {label}', f'{path}:{n}', int(target), got)
    for n, c in table_rows(path, '## Paired page estimates'):
        section, kind, name = c[0], c[1], c[3]
        key = section, kind, {'ZL': 'ZL', 'IT2a': 'IT', 'GC2a': 'GC'}[name]
        got = results['cells'][key]
        for label, target in (('pages', c[2]), ('lines', c[4]), ('words', c[5])):
            checks.add(f'{section} {kind} {name} {label}', f'{path}:{n}', int(target), got[label])
        for field, target in zip(('value', 'low', 'high'), c[6:]):
            checks.add(f'{section} {kind} {name} R {field}', f'{path}:{n}', float(target), got[field],
                       tolerance(got['se'][field], .0000005), other=independent['cells'][key][field])
    for n, c in table_rows(path, '## Paired differences'):
        key = c[0], c[1], c[2].split('−')[0]
        for field, target in zip(('value', 'low', 'high'), c[3:]):
            checks.add(f'{key[0]} {key[1]} {key[2]}-ZL {field}', f'{path}:{n}', float(target), diffs[key][field],
                       tolerance(diffs[key]['se'][field], .0000005), other=other[key][field])
    for n, c in table_rows(path, '## Differing lines'):
        for label, target, got in zip(('total', 'exact', 'changed', 'split', 'merge', 'complex'),
                                      c[3:], results['boundaries'][c[0], c[1], c[2]]):
            checks.add(f'{c[0]} {c[1]} to {c[2]} {label}', f'{path}:{n}', int(target), got)
    listed = set()
    for n, c in table_rows(path, '## Final glyphs'):
        key = tuple(c[:6])
        listed.add(key)
        checks.add('glyph ' + ' '.join(key), f'{path}:{n}', int(c[6]), results['glyphs'].get(key, 0))
    for key, got in sorted(results['glyphs'].items()):
        if key not in listed:
            checks.add('glyph ' + ' '.join(key), path, 0, got)

    path = 'results/t709/README.md'
    for n, c in table_rows(path, '| Section | Counts | IT2a'):
        for name, text in zip(('IT2a', 'GC2a'), c[2:]):
            key = c[0], c[1].lower(), name
            values = [float(v.replace('−', '-')) for v in re.findall(r'[+−]\d\.\d+', text)]
            for field, target in zip(('value', 'low', 'high'), values):
                checks.add(f'README {key[0]} {key[1]} {name}-ZL {field}', f'{path}:{n}', target,
                           diffs[key][field], tolerance(diffs[key]['se'][field], .00005))
    for n, c in table_rows(path, '| Section | Counts agree'):
        zl, missing, same, differ, to_differ, to_same = results['counts'][c[0]]
        for label, target, got in zip(('agree', 'differ', 'missing', 'agree to differ', 'differ to agree'),
                                      c[1:], (same, differ, missing, to_differ, to_same)):
            checks.add(f'README {c[0]} {label}', f'{path}:{n}', int(target.replace(',', '')), got)
    for n, c in table_rows(path, '| Section | Pair'):
        one, two = c[1].split(' to ')
        longer = {'ZL': 'ZL', 'IT': 'IT2a', 'GC': 'GC2a'}
        row = results['boundaries'][c[0], longer[one], longer[two]]
        for label, target, got in zip(('matching', 'splits', 'merges', 'complex'), c[2:],
                                      (row[1], row[3], row[4], row[5])):
            checks.add(f'README {c[0]} {c[1]} {label}', f'{path}:{n}', int(target), got)
    return checks.rows, flags


def run(folder, config, draws, sampler, replicates=1, offset=0, spread=False):
    data = readings(folder, config)
    counts, groups = inventory(data, config)
    rows, ends = boundaries(data, groups)
    cells = links(data, groups, config, draws, sampler, replicates, offset)
    diffs = differences(cells, spread)
    for key, value in cells.items():
        cells[key] = dict(pages=value['pages'], lines=value['lines'], words=value['words'],
                          **summarize(value['points'], value['draws'], spread))
    return data, dict(counts=counts, boundaries=rows, glyphs=ends, cells=cells, differences=diffs)


def flat(table):
    return {' '.join(k) if isinstance(k, tuple) else k: v for k, v in table.items()}


def effects(folder, base):
    """Each switch alone against the reviewed convention, intervals from the first 200 draws."""
    reference = run(folder, base, 200, numpy_draws)[1]
    reference_flags = reading_flags(reference['differences'])
    out = []
    for switch, meaning in SWITCHES.items():
        result = run(folder, dict(base, **{switch: True}), 200, numpy_draws)[1]
        flags = reading_flags(result['differences'])
        moved = []
        for section, row in result['counts'].items():
            if row != reference['counts'][section]:
                moved.append(f"counts {section} {reference['counts'][section]} to {row}".replace(',', ''))
        row, old = result['boundaries']['B', 'ZL', 'GC2a'], reference['boundaries']['B', 'ZL', 'GC2a']
        if row != old:
            moved.append(f'B ZL to GC2a splits/merges {old[3]}/{old[4]} to {row[3]}/{row[4]}')
        for section, kind, name, _ in F797:
            a, b = reference['differences'][section, kind, name], result['differences'][section, kind, name]
            if any(abs(a[f] - b[f]) >= .0005 for f in ('value', 'low', 'high')):
                moved.append(f"{section} {kind} {name}-ZL {a['value']:+.4f} [{a['low']:+.4f} {a['high']:+.4f}]"
                             f" to {b['value']:+.4f} [{b['low']:+.4f} {b['high']:+.4f}]")
        broken = [name for name in flags if flags[name] != reference_flags[name]]
        out.append(dict(step=switch, first_pass_choice=meaning, deciding_values_moved='; '.join(moved) or 'none',
                        reading_flags_changed='; '.join(broken) or 'none'))
        print('effect', switch, flush=True)
    return out


def generators(reviewed, independent):
    """2,000 draws from other shuffle and page-draw generators against T709's streams."""
    moved = []
    for section, kind, name, _ in F797:
        a, b = reviewed['differences'][section, kind, name], independent['differences'][section, kind, name]
        if any(abs(a[f] - b[f]) >= .0005 for f in ('value', 'low', 'high')):
            moved.append(f"{section} {kind} {name}-ZL {a['value']:+.4f} [{a['low']:+.4f} {a['high']:+.4f}]"
                         f" to {b['value']:+.4f} [{b['low']:+.4f} {b['high']:+.4f}]")
    before, after = reading_flags(reviewed['differences']), reading_flags(independent['differences'])
    return dict(step='generators', first_pass_choice='own shuffle seeds and random.Random page draws',
                deciding_values_moved='; '.join(moved) or 'none',
                reading_flags_changed='; '.join(n for n in before if before[n] != after[n]) or 'none')


def write_csv(path, rows):
    with open(path, 'w', newline='', encoding='utf-8') as handle:
        writer = csv.DictWriter(handle, [k.rstrip('_') for k in rows[0]], lineterminator='\n')
        writer.writeheader()
        for row in rows:
            writer.writerow({k.rstrip('_'): v for k, v in row.items()})


def main(folder, out):
    first.self_check()
    base = dict.fromkeys(SWITCHES, False)
    data, results = run(folder, base, 2000, numpy_draws, replicates=10, spread=True)
    results['two_readers'], results['two_reader_counts'] = two_readers(data, base)
    print('reviewed convention done', flush=True)
    independent = run(folder, base, 2000, lambda names, draws: lib.page_draws(names, draws, 709),
                      offset=1000)[1]
    print('independent draws done', flush=True)
    rows, flags = compare(results, independent)
    unstated = effects(folder, base)
    unstated.append(generators(results, independent))
    deciding = [r for r in rows if r['deciding']]
    summary = dict(
        deciding=len(deciding), deciding_passed=sum(r['pass_'] for r in deciding),
        beside=len(rows) - len(deciding), beside_passed=sum(r['pass_'] for r in rows if not r['deciding']),
        independent=sum(r['independent_pass'] != '' for r in rows),
        independent_passed=sum(r['independent_pass'] is True for r in rows),
        failed=[r['name'] for r in rows if not r['pass_']],
        independent_failed=[r['name'] for r in rows if r['independent_pass'] is False])
    os.makedirs(out, exist_ok=True)
    values = dict(summary=summary, flags=flags)
    for label, result in (('reviewed', results), ('independent', independent)):
        values[label] = {k: flat(v) for k, v in result.items()}
    with open(os.path.join(out, 'values.json'), 'w') as handle:
        json.dump(values, handle, indent=1, sort_keys=True)
        handle.write('\n')
    write_csv(os.path.join(out, 'checks.csv'), rows)
    write_csv(os.path.join(out, 'unstated.csv'), unstated)
    print(json.dumps(summary, indent=1))


if __name__ == '__main__':
    main(*sys.argv[1:])
