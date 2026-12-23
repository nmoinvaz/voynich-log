"""T1304: recount of T680's uncertain spaces by gap position, standard library only.

t1304_recount.py DL WT OUT [--quick]

The parse conventions that T680's write-up leaves unstated are keys of BASE, taken from the
reviewed code, so each one can be switched off and its effect measured (--quick skips that).
"""
import collections
import csv
import ctypes
import itertools
import json
import math
import pathlib
import random
import re
import sys
from fractions import Fraction

HEAD = re.compile(r'<(f\d+[rv]\d?)>\s*<!(.*)>')
LOCUS = re.compile(r'<(f\d+[rv]\d?)\.(\d+),([@+*=~&/!]?)([A-Z]\w?)>\s*(.*)')
UNIT = re.compile(r'@\d{3};|.')
GLYPH = re.compile(r'cth|ckh|cph|cfh|ch|sh|[a-z]')
CLASSES = ('o', 'closer', 'other')
READINGS = ('ZL3b', 'GC2a')
DRAWS = 10000
BASE = {
    'split_first': True,   # drop a line's first word when it looks like the previous word's tail
    'next_first': True,    # a continuing line needs a readable, kept first word on the next line
    'min_words': 4,
    'drawing': False,      # count gaps across drawing breaks
    'unlabelled': False,   # use pages with no $L
    'alternative': 0,      # which reading of [a:b]
    'marks': True,         # <%>, @ and <$> bound paragraphs, not only the page
    'vocab_pooled': False,  # one split-rule vocabulary for both languages, not one each
    'vocab_all': False,     # count a line's first and last words in that vocabulary too
}


def read(path):
    pages, loci = {}, []
    for number, line in enumerate(path.read_text(encoding='utf-8').splitlines(), 1):
        head = HEAD.match(line)
        if head:
            pages[head[1]] = dict(re.findall(r'\$(\w)=(\w+)', head[2]))
            continue
        m = LOCUS.match(line)
        if m:
            loci.append(dict(page=m[1], num=int(m[2]), at=m[3], kind=m[4], raw=m[5], line=number))
    return pages, loci


DRAWING = chr(1)  # v101 uses every printable mark, '|' included, as a glyph


def tokens(raw, alternative=0):
    """Words as unit lists, and the separator before each: '' '.' ',' or DRAWING."""
    def pick(m):
        options = m[1].split(':')
        return options[min(alternative, len(options) - 1)]

    text = re.sub(r'\[([^\]]*)\]', pick, raw)
    text = re.sub(r'<!.*?>|<@[^>]*>', '', text)
    text = re.sub(r'\{([^}]*)\}', r'\1', text).replace('<%>', '').replace('<$>', '')
    text = re.sub(r'<[^>]*>', '', text.replace('<->', DRAWING).replace('<~>', DRAWING))
    words, seps, current, sep = [], [], '', ''
    for ch in text + '.':
        if ch in ('.', ',', DRAWING):
            if current:
                words.append(UNIT.findall(current))
                seps.append(sep)
                current, sep = '', ''
            sep = ch if not sep or ch == DRAWING else sep
        elif not ch.isspace():
            current += ch
    return words, seps


def word(units, table):
    text = ''.join(table.get(u, '?') for u in units) if table else ''.join(units)
    return text if re.fullmatch('[a-z]+', text) else None


def build(reading, table, conv):
    """Eligible lines in the order the exchange draws them: language, then file order."""
    pages, loci = reading
    records = []
    langs = ('A', 'B', '') if conv['unlabelled'] else ('A', 'B')
    part = slice(None) if conv['vocab_all'] else slice(1, -1)
    pooled = collections.Counter()
    for loc in loci:
        if pages[loc['page']].get('L', '') in langs and loc['kind'][0] == 'P':
            units, _ = tokens(loc['raw'], conv['alternative'])
            pooled.update(filter(None, [word(u, table) for u in units][part]))
    for lang in langs:
        vocab, blocks, previous = collections.Counter(), [], None
        for loc in loci:
            if pages[loc['page']].get('L', '') != lang or loc['kind'][0] != 'P':
                continue
            start = conv['marks'] and ('<%>' in loc['raw'] or loc['at'] == '@')
            if loc['page'] != previous or start:
                blocks.append([])
            units, seps = tokens(loc['raw'], conv['alternative'])
            words = [word(u, table) for u in units]
            vocab.update(filter(None, words[part]))
            blocks[-1].append((loc, words, seps))
            previous = None if conv['marks'] and '<$>' in loc['raw'] else loc['page']
        if conv['vocab_pooled']:
            vocab = pooled
        for block in blocks:
            drop = [False] * len(block)
            for i in range(1, len(block)):
                words, before = block[i][1], block[i - 1][1]
                if conv['split_first'] and words and words[0] and before and before[-1]:
                    drop[i] = vocab[before[-1] + words[0]] > vocab[words[0]] or not vocab[words[0]]
            for i, (loc, words, seps) in enumerate(block):
                final = i == len(block) - 1
                if not words or not words[-1] or sum(map(bool, words[drop[i]:])) < conv['min_words']:
                    continue
                if not final and conv['next_first']:
                    after = block[i + 1][1]
                    if drop[i + 1] or not after or not after[0]:
                        continue
                gaps = []
                for j in range(drop[i] + 1, len(words)):
                    sep = seps[j]
                    if not (words[j - 1] and words[j]) or (sep == DRAWING and not conv['drawing']):
                        continue
                    last = GLYPH.findall(words[j - 1])[-1]
                    cls = 0 if last == 'o' else 1 if last in set('ynrlmsg') else 2
                    gaps.append((len(words) - j, cls, sep == ','))
                records.append(dict(lang=lang, final=final, gaps=gaps, loc=loc))
    return records


def inventory(reading, path):
    pages, loci = reading
    out = collections.Counter()
    for loc in loci:
        _, seps = tokens(loc['raw'])
        out['Raw-locus'] += loc['raw'].count(',')
        out['All-separators'] += seps.count(',')
        if loc['kind'][0] == 'P':
            out['P-separators'] += seps.count(',')
    for line in path.read_text(encoding='utf-8').splitlines():
        if line.startswith('<fRos.'):
            out['Rosette'] += line.partition('>')[2].count(',')
    out['File-text'] = out['Raw-locus'] + out['Rosette']
    return out


class Exchange:
    """One comparison: the target gap at a position against every other gap, by left class."""

    def __init__(self, records, position):
        self.n, self.marked, self.targets = [0] * 3, [0] * 3, [0] * 3
        self.observed, self.fixed, self.mobile, self.local = [0] * 3, [0] * 3, [], []
        for record in records:
            size, flags, target = [0] * 3, [0] * 3, None
            for pos, k, flag in record['gaps']:
                size[k] += 1
                flags[k] += flag
                if pos == position:
                    target = k
                    self.observed[k] += flag
            for k in range(3):
                self.n[k] += size[k]
                self.marked[k] += flags[k]
            if target is None:
                continue
            k = target
            self.targets[k] += 1
            self.local.append((k, flags[k], size[k]))
            if 0 < flags[k] < size[k]:
                self.mobile.append((k, flags[k], size[k]))
            else:
                self.fixed[k] += flags[k] > 0

    def cells(self, hits):
        return [(a, t - a, m - a, n - t - m + a)
                for n, m, t, a in zip(self.n, self.marked, self.targets, hits)]

    def parts(self, hits):
        """Numerator and denominator of the Mantel-Haenszel ratio as exact integers."""
        sizes = [max(n, 1) for n in self.n]
        scale = math.prod(sizes)
        top = bottom = 0
        for (a, b, c, d), n in zip(self.cells(hits), sizes):
            top += a * d * (scale // n)
            bottom += b * c * (scale // n)
        return top, bottom

    def odds(self, hits):
        top, bottom = self.parts(hits)
        return top / bottom if bottom else math.inf

    def draws(self, seed):
        rng = random.Random(seed)
        out = []
        for _ in range(DRAWS):
            hits = self.fixed.copy()
            for k, m, n in self.mobile:
                if rng.randrange(n) < m:
                    hits[k] += 1
            out.append(hits)
        return out

    def monte_carlo(self, seed):
        top, bottom = self.parts(self.observed)
        values, above = [], 0
        for hits in self.draws(seed):
            a, b = self.parts(hits)
            values.append(a / b if b else math.inf)
            above += a * bottom >= top * b
        values.sort()
        mean = math.fsum(values) / DRAWS
        sd = math.sqrt(math.fsum((v - mean) ** 2 for v in values) / (DRAWS - 1))
        p = (above + 1) / (DRAWS + 1)
        out = {'mean': (mean, 3 * sd / math.sqrt(DRAWS)),
               'p': (p, 3 * math.sqrt(p * (1 - p) / DRAWS))}
        for name, q in (('low', .025), ('high', .975)):
            rank = q * (DRAWS - 1)
            below = math.floor(rank)
            value = values[below] + (values[below + 1] - values[below]) * (rank - below)
            h = math.sqrt(DRAWS * q * (1 - q))
            spread = values[math.ceil(rank + h)] - values[math.floor(rank - h)]
            out[name] = (value, 3 * spread / 2)
        return out

    def exact(self):
        """The exchange null without draws: three independent Poisson-binomial class counts."""
        ways = []
        for k in range(3):
            counts, total = [1], 1
            for cls, m, n in self.mobile:
                if cls != k:
                    continue
                new = [c * (n - m) for c in counts] + [0]
                for i, c in enumerate(counts):
                    new[i + 1] += c * m
                counts, total = new, total * n
            ways.append((self.fixed[k], counts, total))
        top, bottom = self.parts(self.observed)
        above, points = 0, []
        (f0, c0, t0), (f1, c1, t1), (f2, c2, t2) = ways
        floats = [[c / t for c in cs] for _, cs, t in ways]
        for i, x in enumerate(c0):
            for j, y in enumerate(c1):
                xy = x * y
                for l, z in enumerate(c2):
                    a, b = self.parts([f0 + i, f1 + j, f2 + l])
                    if a * bottom >= top * b:
                        above += xy * z
                    points.append((a / b if b else math.inf,
                                   floats[0][i] * floats[1][j] * floats[2][l]))
        points.sort()
        mean = math.fsum(v * w for v, w in points if w)
        out = {'mean': mean, 'p': above / (t0 * t1 * t2)}
        for name, q in (('low', .025), ('high', .975)):
            total = 0.
            for value, weight in points:
                total += weight
                if total >= q:
                    out[name] = value
                    break
        return out


GROUPS = [(False, 'AB'), (False, 'A'), (False, 'B'), (True, 'AB'), (True, 'A'), (True, 'B')]


def select(records, final, group):
    return [r for r in records if r['lang'] in (group if group != 'AB' else ('A', 'B', ''))
            and r['final'] == final]


def verdict(odds, p):
    if odds >= 1.5 and p < .01:
        return 'replicates'
    if odds < 1.2 or p > .05:
        return 'no crowding'
    return 'undecided'


def legacy(path, lengths=(2, 4), alternative=0, first_gap=False, drawing_lines=False):
    """T418d2's gap records: the F452 comparison of the last gap with middle gaps."""
    pages, lines = {}, []
    for raw in path.read_text(encoding='utf-8').splitlines():
        head = re.match(r'<(f\d+[rv]\d?)>\s.*\$L=([AB])', raw)
        if head:
            pages[head[1]] = head[2]
            continue
        m = re.match(r'<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)', raw)
        if not m or m[1] not in pages:
            continue
        units, seps = tokens(m[4].replace('<~>', ''), alternative)
        if units:
            words = [word(u, None) for u in units]
            lines.append(dict(page=m[1], words=[GLYPH.findall(w) if w else None for w in words],
                              seps=seps, start='<%>' in m[4] or m[3] == '@', end='<$>' in m[4]))
    records = []
    for i, line in enumerate(lines):
        last = (line['end'] or i == len(lines) - 1 or lines[i + 1]['page'] != line['page']
                or lines[i + 1]['start'])
        if last or (DRAWING in line['seps'] and not drawing_lines):
            continue
        words, seps = line['words'], line['seps']
        for j in range(1 if first_gap else 2, len(words)):
            a, b = words[j - 1], words[j]
            if a is None or b is None or seps[j] not in ('.', ','):
                continue
            position = 'k1' if j == len(words) - 1 else 'k2' if j == len(words) - 2 else 'mid'
            size = 0 if len(b) <= lengths[0] else 1 if len(b) <= lengths[1] else 2
            records.append((position, (line['page'], a[-1], b[0], size), seps[j] == ','))
    return records


def mh(cells):
    top = sum(Fraction(a * d, a + b + c + d) for a, b, c, d in cells if a + b + c + d)
    bottom = sum(Fraction(b * c, a + b + c + d) for a, b, c, d in cells if a + b + c + d)
    return top / bottom


def original(records):
    cells = collections.defaultdict(lambda: [0] * 4)
    for position, context, marked in records:
        if position != 'k2':
            cells[context][2 * (position == 'mid') + (not marked)] += 1
    total = [sum(column) for column in zip(*cells.values())]
    return {'Gaps': len(records), 'Strata': len(cells), 'Last-marked': total[0],
            'Last-plain': total[1], 'Mid-marked': total[2], 'Mid-plain': total[3],
            'Crude': f'{float(mh([total])):.6f}',
            'Adjusted': f'{float(mh(cells.values())):.6f}'}


def filed(path):
    """Rows of the reviewed tables as (section, header, values, line number)."""
    section, header, out = '', None, []
    for number, line in enumerate(path.read_text(encoding='utf-8').splitlines(), 1):
        if line.startswith('## '):
            section, header = line[3:], None
        elif line.startswith('| '):
            values = [v.strip() for v in line.strip('|').split('|')]
            if header is None:
                header = values
            elif set(values) != {'---'}:
                out.append((section, header, dict(zip(header, values)), number))
    return out


DECIDING = {
    ('inventory', 'GC2a', 'File-text'): 'E1', ('inventory', 'GC2a', 'P-separators'): 'E1',
    ('original', 'Gaps'): 'E5', ('original', 'Strata'): 'E5',
    ('original', 'Last-marked'): 'E5', ('original', 'Last-plain'): 'E5',
    ('original', 'Mid-marked'): 'E5', ('original', 'Mid-plain'): 'E5',
    ('original', 'Crude'): 'E6', ('original', 'Adjusted'): 'E6',
}


def deciding_position(tag, field):
    reading, lines, section, position = tag
    if lines != 'continuing':
        return ''
    if reading == 'ZL3b':
        return 'E7' if (section, position, field) == ('AB', '1', 'OR') else ''
    if field == 'OR':
        return 'E4' if (section, position) == ('AB', '2') else 'E3' if position == '1' else ''
    if section != 'AB':
        return ''
    if position == '1':
        return {'Null-mean': 'D1', 'P2.5': 'D2', 'P97.5': 'D3', 'Upper-p': 'D4'}.get(field, '')
    return 'D5' if field == 'Upper-p' else ''


class Checks:
    def __init__(self):
        self.rows = []

    def add(self, row, source, field, expected, got, tolerance=None):
        if tolerance is None:
            good = str(expected) == str(got)
            tolerance = 'exact'
        else:
            # the filed figure carries six decimals
            good = abs(float(expected) - got) <= tolerance + 5e-7
            got, tolerance = f'{got:.6f}', f'{tolerance:.6f}'
        self.rows.append(dict(row=row, deciding='yes' if row[:1] in ('E', 'D') else 'no',
                              case=source, field=field, filed=expected, recomputed=got,
                              tolerance=tolerance, result='match' if good else 'FAIL'))


def position_row(exchange):
    cells = exchange.cells(exchange.observed)
    a, b, c, d = map(sum, zip(*cells))
    return cells, {'Target': a + b, 'Marked': a, 'Others': c + d, 'Marked2': c,
                   'Mobile': len(exchange.mobile), 'OR': f'{exchange.odds(exchange.observed):.6f}'}


def compare(wt, data, records):
    checks = Checks()
    source = 'results/t680/tables.md'
    rows = filed(wt / source)
    ledger = {}
    report = ['# T1304 recount', '']

    old = original(legacy(data / 'ZL3b-n.txt'))
    report += ['## T418d2 selection', '', ' '.join(f'{k}={v}' for k, v in old.items()), '']
    inventories = {name: inventory(read(data / f'{name}-n.txt'), data / f'{name}-n.txt')
                   for name in READINGS}
    for name in READINGS:
        for lang in 'AB':
            for final, suffix in ((False, ''), (True, '-final')):
                inventories[name][lang + suffix] = len(select(records[name], final, lang))
        report += [f'{name} inventory: '
                   + ' '.join(f'{k}={v}' for k, v in sorted(inventories[name].items()))]

    exchanges = {}
    for name in READINGS:
        for final, group in GROUPS:
            for j in (1, 2):
                tag = (name, 'final' if final else 'continuing', group, str(j))
                exchanges[tag] = Exchange(select(records[name], final, group), j)

    report += ['', '## Position tests: judged draws Random(1304), exact null, Random(680)', '',
               '| Comparison | OR | Mean | 2.5% | 97.5% | Upper p | Exact mean | Exact 2.5% | '
               'Exact 97.5% | Exact p | Replay mean | Replay 2.5% | Replay 97.5% | Replay p |',
               '|---|' + '---:|' * 13]
    results = {}
    for tag, exchange in exchanges.items():
        judged, exact = exchange.monte_carlo(1304), exchange.exact()
        replay = exchange.monte_carlo(680)
        results[tag] = judged, replay
        report.append('| ' + ' | '.join(
            [' '.join(tag), f'{exchange.odds(exchange.observed):.6f}']
            + [f'{judged[k][0]:.6f}' for k in ('mean', 'low', 'high', 'p')]
            + [f'{exact[k]:.6f}' for k in ('mean', 'low', 'high')] + [f'{exact["p"]:.4g}']
            + [f'{replay[k][0]:.6f}' for k in ('mean', 'low', 'high', 'p')]) + ' |')
        print('done', *tag, file=sys.stderr, flush=True)

    replayed = collections.Counter()
    for section, header, values, number in rows:
        where = f'{source}:{number}'
        if section == 'Original ZL3b selection':
            for field, got in old.items():
                checks.add(DECIDING.get(('original', field), '-'), where, field, values[field], got)
        elif section == 'Native comma inventory and retained lines':
            name = values['Reading']
            for field in header[1:]:
                key = {'A-final': 'A-final', 'B-final': 'B-final'}.get(field, field)
                checks.add(DECIDING.get(('inventory', name, field), '-'), where,
                           f'{name} {field}', values[field], inventories[name][key])
        elif section == 'Position tests':
            tag = tuple(values[k] for k in ('Reading', 'Lines', 'Section', 'Position'))
            exchange = exchanges[tag]
            cells, got = position_row(exchange)
            # "Marked" heads two columns: the target's and the others'
            raw = (wt / source).read_text(encoding='utf-8').splitlines()[number - 1]
            fields = [v.strip() for v in raw.strip('|').split('|')]
            for index, key in ((4, 'Target'), (5, 'Marked'), (7, 'Others'), (8, 'Marked2'),
                               (10, 'Mobile'), (11, 'OR')):
                row = deciding_position(tag, key) or '-'
                checks.add(row, where, f'{" ".join(tag)} {key}', fields[index], got[key])
            judged, replay = results[tag]
            for index, key, label in ((12, 'mean', 'Null-mean'), (13, 'low', 'P2.5'),
                                      (14, 'high', 'P97.5'), (15, 'p', 'Upper-p')):
                row = deciding_position(tag, label) or '-'
                checks.add(row, where, f'{" ".join(tag)} {label}', fields[index], *judged[key])
                replayed[f'{replay[key][0]:.6f}' == fields[index]] += 1
        elif section == 'Counts by left class':
            tag = tuple(values[k] for k in ('Reading', 'Lines', 'Section', 'Position'))
            exchange = exchanges[tag]
            cells = exchange.cells(exchange.observed)[CLASSES.index(values['Class'])]
            row = 'E2' if tag == ('GC2a', 'continuing', 'AB', '1') else '-'
            for field, got in zip(header[5:], cells):
                checks.add(row, where, f'{" ".join(tag)} {values["Class"]} {field}',
                           values[field], got)
        ledger[section] = ledger.get(section, 0) + 1

    primary = ('GC2a', 'continuing', 'AB', '1')
    label = verdict(exchanges[primary].odds(exchanges[primary].observed),
                    results[primary][0]['p'][0])
    line = next(i for i, text in enumerate((wt / source).read_text().splitlines(), 1)
                if text.startswith('GC2a continuing lines, final gap'))
    checks.add('E8', f'{source}:{line}', 'label', 'undecided', label)
    report += ['', f'Draw-based values reproduced to 6 decimals by the Random(680) replay: '
                   f'{replayed[True]} of {sum(replayed.values())}.']
    center(checks, wt, exchanges, report)
    return checks, exchanges, results, report


def center(checks, wt, exchanges, report):
    """The reviewed post hoc audit of why the shuffled ratio sits below one."""
    source = 'results/t680/center.md'
    values = {}
    for name in READINGS:
        x = exchanges[name, 'continuing', 'AB', '1']
        expected = math.fsum(m / n for _, m, n in x.local)
        variance = math.fsum(m / n * (1 - m / n) for _, m, n in x.local)
        marked = sum(x.observed)
        sd = math.sqrt(variance)
        within = [math.fsum(m / n for k, m, n in x.local if k == c) for c in range(3)]
        class_wide = [x.targets[c] * x.marked[c] / x.n[c] for c in range(3)]
        values[name] = dict(score=[str(marked), f'{expected:.4f}', f'{marked - expected:+.4f}',
                                   f'{sd:.4f}', f'{(marked - expected) / sd:+.4f}'],
                            ratios=[f'{x.odds(class_wide):.6f}', f'{x.odds(within):.6f}'],
                            within=within, class_wide=class_wide, x=x)
        report.append(f'{name} centered score {values[name]["score"][-1]}, odds of expected '
                      f'tables {" / ".join(values[name]["ratios"])}')
    for section, header, row, number in filed(wt / source):
        name = row.get('Reading')
        where = f'{source}:{number}'
        if section == 'Descriptive centered score':
            for field, got in zip(header[1:], values[name]['score']):
                checks.add('-', where, f'{name} {field}', row[field], got)
        elif section == 'Odds ratios from expected tables':
            for field, got in zip(header[1:], values[name]['ratios']):
                checks.add('-', where, f'{name} {field}', row[field], got)
        elif section == 'Expected marks at final gaps':
            v, k = values[name], CLASSES.index(row['Class'])
            for field, got in (('Targets', v['x'].targets[k]), ('Hits', v['x'].observed[k]),
                               ('Class-E', f'{v["class_wide"][k]:.4f}'),
                               ('Within-E', f'{v["within"][k]:.4f}')):
                checks.add('-', where, f'{name} {row["Class"]} {field}', row[field], got)


def toggles(data, table):
    """Deciding point values with one convention changed at a time."""
    changes = [('as reviewed', {}), ('keep split first words', {'split_first': False}),
               ('no next-line test', {'next_first': False}),
               ('no four-word minimum', {'min_words': 0}),
               ('count drawing gaps', {'drawing': True}),
               ('add unlabelled pages', {'unlabelled': True}),
               ('second alternative reading', {'alternative': 1}),
               ('page breaks only', {'marks': False}),
               ('one vocabulary for A and B', {'vocab_pooled': True}),
               ('vocabulary counts edge words', {'vocab_all': True})]
    out = []
    for label, change in changes:
        conv = dict(BASE, **change)
        records = {n: build(read(data / f'{n}-n.txt'), table if n == 'GC2a' else None, conv)
                   for n in READINGS}
        row = {'convention': label}
        for name, group, j, key in (('GC2a', 'AB', 1, 'last'), ('GC2a', 'AB', 2, 'earlier'),
                                    ('GC2a', 'A', 1, 'A'), ('GC2a', 'B', 1, 'B'),
                                    ('ZL3b', 'AB', 1, 'ZL')):
            x = Exchange(select(records[name], False, group), j)
            row[key] = f'{x.odds(x.observed):.6f}'
            if key == 'last':
                row['lines'] = len(select(records[name], False, group))
                exact = x.exact()
                row.update(mean=f'{exact["mean"]:.6f}', low=f'{exact["low"]:.6f}',
                           high=f'{exact["high"]:.6f}', p=f'{exact["p"]:.3g}')
        out.append(row)
        print('toggle', label, file=sys.stderr, flush=True)
    for label, change in (('T418d2: length bins 1-3, 4-5, 6+', {'lengths': (3, 5)}),
                          ('T418d2: keep the first gap', {'first_gap': True}),
                          ('T418d2: second alternative reading', {'alternative': 1}),
                          ('T418d2: keep lines with drawing gaps', {'drawing_lines': True})):
        old = original(legacy(data / 'ZL3b-n.txt', **change))
        out.append({'convention': label, 'ZL': old['Adjusted'], 'lines': old['Gaps']})
    return out


def seeds(exchanges, checks):
    """Would each draw-based deciding row still match under other draw streams?"""
    filed_values = {r['row']: float(r['filed']) for r in checks.rows if r['row'][0] == 'D'}
    picks = {'D1': ('1', 'mean'), 'D2': ('1', 'low'), 'D3': ('1', 'high'), 'D4': ('1', 'p'),
             'D5': ('2', 'p')}
    out = []
    for seed in range(1, 21):
        runs = {j: exchanges['GC2a', 'continuing', 'AB', j].monte_carlo(seed) for j in '12'}
        row = {'seed': seed}
        for name, (j, key) in picks.items():
            value, tolerance = runs[j][key]
            row[name] = f'{value:.6f}'
            row[name + '-match'] = int(abs(value - filed_values[name]) <= tolerance + 5e-7)
        out.append(row)
        print('seed', seed, file=sys.stderr, flush=True)
    return out


def fixture():
    """The parse and the exact null against cases small enough to do by hand."""
    words, seps = tokens('a|b.c<->d,[e:f]')
    assert words == [['a', '|', 'b'], ['c'], ['d'], ['e']], words
    assert seps == ['', '.', DRAWING, ','], seps
    lines = [dict(gaps=[(1, 1, True), (2, 1, False), (3, 1, False), (4, 0, True)]),
             dict(gaps=[(1, 0, False), (2, 0, True)]), dict(gaps=[(2, 2, True), (3, 2, False)])]
    x = Exchange(lines, 1)
    values = [x.odds([a, b, 0]) for a, b in itertools.product(
        [int(i < m) for _, m, n in x.mobile[1:] for i in range(n)],
        [int(i < m) for _, m, n in x.mobile[:1] for i in range(n)])]
    assert [k for k, _, _ in x.mobile] == [1, 0]
    observed = x.odds(x.observed)
    exact = x.exact()
    assert math.isclose(exact['mean'], sum(values) / len(values)), (exact['mean'], values)
    assert math.isclose(exact['p'], sum(v >= observed for v in values) / len(values))


def write(path, rows):
    with path.open('w', encoding='utf-8', newline='') as handle:
        writer = csv.DictWriter(handle, list(rows[0]), restval='', lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def main():
    if sys.platform == 'win32':
        kernel = ctypes.windll.kernel32
        kernel.GetCurrentProcess.restype = ctypes.c_void_p
        kernel.SetPriorityClass.argtypes = (ctypes.c_void_p, ctypes.c_uint)
        kernel.SetPriorityClass(kernel.GetCurrentProcess(), 0x4000)
    dl, wt, out = (pathlib.Path(a) for a in sys.argv[1:4])
    data = dl / 'ivtff'
    fixture()
    table = json.loads((wt / 'results/t442/t442b_tables.json').read_text(encoding='utf-8'))['GC']
    out.mkdir(parents=True, exist_ok=True)
    records = {n: build(read(data / f'{n}-n.txt'), table if n == 'GC2a' else None, BASE)
               for n in READINGS}
    checks, exchanges, results, report = compare(wt, data, records)
    write(out / 'checks.csv', checks.rows)
    (out / 'recount.md').write_bytes(('\n'.join(report) + '\n').encode())
    if '--quick' not in sys.argv:
        write(out / 'toggles.csv', toggles(data, table))
        spread = seeds(exchanges, checks)
        write(out / 'seeds.csv', spread)
        print('seeds 1-20 matching: ' + ' '.join(
            f'D{i}={sum(r[f"D{i}-match"] for r in spread)}' for i in range(1, 6)))
    bad = [r for r in checks.rows if r['result'] != 'match']
    print(f'{len(checks.rows)} checks, {len(bad)} fail, '
          f'{sum(r["deciding"] == "yes" for r in checks.rows)} deciding, '
          f'{sum(r["deciding"] == "yes" for r in bad)} deciding fail')
    for r in bad:
        print(r['row'], r['case'], r['field'], r['filed'], r['recomputed'], r['tolerance'])
    for row, (value, tolerance) in results['GC2a', 'continuing', 'AB', '1'][0].items():
        print('GC2a last', row, f'{value:.6f} +- {tolerance:.6f}')


if __name__ == '__main__':
    main()
