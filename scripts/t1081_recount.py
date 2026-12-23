"""Check detection of a simulated opening excess in B continuing lines."""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import io
import json
import math
import os
from pathlib import Path
from random import Random
import re
from statistics import fmean

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'results/t1081'
INITIAL = re.compile(r'c[tkpf]h|[cs]h|[a-z]')
TAIL = re.compile(r'(?:[ao]?i*[nrlmsg]|y)$')


def candidates(lines, mutate=False):
    counts = Counter(INITIAL.match(words[0])[0] for _, words in lines)
    for page, words in lines:
        group = INITIAL.match(words[0])[0]
        if counts[group] < 30:
            continue
        endings = []
        for word in words:
            first = INITIAL.match(word)[0]
            if first == group or mutate:
                suffix = TAIL.search(word[len(first):])
                endings.append(suffix[0] if suffix else '-')
        if len(endings) > 1:
            yield page, group, tuple(x == 'aiin' for x in sorted(endings))


def quotas(rows):
    totals = defaultdict(float)
    for _, glyph, slots in rows:
        totals[glyph] += sum(slots)/len(slots)
    return sum(totals.values()), {g: math.floor((e+1)/2) for g, e in totals.items()}


def promote(rows, choices, needed, rng):
    # Index the chosen slot instead of exchanging the underlying words.
    available = defaultdict(list)
    for i, ((_, glyph, slots), chosen) in enumerate(zip(rows, choices, strict=True)):
        if not slots[chosen] and any(slots):
            available[glyph].append(i)
    selection = choices.copy()
    for glyph, n in sorted(needed.items()):
        if len(available[glyph]) < n:
            return None
        for i in rng.sample(available[glyph], n):
            flags = rows[i][2]
            # After a virtual swap, a target at zero moves to the chosen position.
            positions = [j for j in range(1, len(flags)) if flags[0 if j == choices[i] else j]]
            j = rng.choice(positions)
            selection[i] = 0 if j == choices[i] else j
    return selection


def products(rows):
    pages = list(dict.fromkeys(p for p, _, _ in rows))
    ids = {page: k for k, page in enumerate(pages)}
    index = [ids[p] for p, _, _ in rows]
    masses = [0.] * len(pages)
    for key, (_, _, slots) in zip(index, rows, strict=True):
        masses[key] += sum(slots)/len(slots)
    gen = Random(733)
    indices = range(len(pages))
    draws = []
    for _ in range(2000):
        multiplicity = Counter(gen.choices(indices, k=len(pages)))
        den = sum(masses[i]*n for i, n in multiplicity.items())
        if den <= 0:
            raise ValueError('Empty bootstrap expectation')
        draws.append((tuple(multiplicity.items()), den))
    return index, masses, draws


def measure(rows, chosen, bootstrap):
    index, masses, draws = bootstrap
    hits = [0]*len(masses)
    for k, (_, _, slots), j in zip(index, rows, chosen, strict=True):
        hits[k] += slots[j]
    values = sorted(sum(hits[i]*n for i, n in weights)/den for weights, den in draws)

    def percentile(q):
        pos = (len(values)-1)*q
        left = int(pos)
        return values[left]+(pos-left)*(values[left+1]-values[left])

    return sum(hits)/sum(masses), percentile(.025), percentile(.975)


def toy(mutate):
    lines = [('one', ('daiin', 'dor', 'saiin', 'chaiin'))]*30
    lines += [('two', ('chaiin', 'chor', 'da', 'do'))]*29
    lines += [('three', ('da', 'chor', 'saiin', 'or'))]
    rows = list(candidates(lines, mutate))
    if len(rows) != 30 or any(s != (True, False) for _, _, s in rows):
        raise SystemExit('Toy failed: first-glyph eligibility')
    expected, plan = quotas(rows)
    chosen = [0, 1]*15
    plant = promote(rows, chosen, plan, Random(733))
    bounds = products(rows)
    before = measure(rows, chosen, bounds)
    after = measure(rows, plant, bounds)
    pair = [('one', 'd', (True, False)), ('two', 'd', (True, True))]
    tests = {
        'first-glyph eligibility': len(list(candidates(lines[:29]))) == 0,
        'split compound': INITIAL.match('cthaiin')[0] == 'cth',
        'allocation': expected == 15 and plan == {'d': 8},
        'unplanted': before == (1., 1., 1.),
        'recovery': after == (23/15,)*3 and chosen == [0, 1]*15,
        'impossible': promote(rows, [0]*30, plan, Random(733)) is None,
        'whole pages': measure(pair, [1, 1], products(pair)) == (2/3, 0., 1.),
    }
    if not all(tests.values()):
        raise SystemExit('Toy failed: '+str([k for k in tests if not tests[k]]))
    return [('test', 'status')] + [(k, 'pass') for k in tests]


def emit(name, rows, verify):
    buf = io.StringIO()
    csv.writer(buf, lineterminator='\n').writerows(rows)
    data = buf.getvalue().encode()
    path = OUT/(name+'.csv')
    if verify:
        if path.read_bytes() != data:
            raise SystemExit('Mismatch in '+name)
    else:
        path.write_bytes(data)


REFERENCE = {
    'ZL3b': (610, 60.72, 31, 18, 18, 1.515, 0),
    'IT2a': (618, 58.00, 28, 19, 19, 1.475, 0),
    'GC2a': (575, 52.94, 26, 19, 19, 1.504, 1),
}
FIELDS = ('kept', 'expected', 'added', 'complete', 'found', 'mean', 'noisy', 'testable')


def pieces(text, table):
    text = re.sub(r'\[([^]]*)\]', lambda m: m[1].partition(':')[0], text)
    text = re.sub(r'<[!@][^>]*>', '', text)
    text = re.sub(r'\{([^}]*)\}', r'\1', text)
    text = re.sub(r'<[-~]>', '.', text)
    for token in re.split('[.,]+', re.sub(r'<[^>]*>|\s', '', text)):
        if not token:
            continue
        if table is not None:
            token = ''.join(table.get(x, '?') for x in re.findall(r'@\d{3};|.', token))
        yield token if re.fullmatch('[a-z]+', token) else None


def continuing(raw, table):
    pages = set()
    blocks = []
    seen = set()
    last = None
    vocab = Counter()
    for line in raw.decode('utf8').splitlines():
        header = re.match(r'<(f\d+[rv]\d?)>\s*<!(.*)>', line)
        if header:
            if re.search(r'\$L=B\b', header[2]):
                pages.add(header[1])
            continue
        entry = re.match(r'<(f\d+[rv]\d?)\.(\d+),([@+*=~&/!]?)P\w?>\s*(.*)', line)
        if not entry or entry[1] not in pages:
            continue
        page, number, mark, text = entry.groups()
        key = page, int(number)
        if key in seen:
            raise ValueError(f'Duplicate locator {key}')
        seen.add(key)
        if page != last or mark == '@' or '<%>' in text:
            blocks.append((page, []))
        words = tuple(pieces(text, table))
        blocks[-1][1].append(words)
        vocab.update(x for x in words[1:-1] if x)
        last = None if '<$>' in text else page

    for page, block in blocks:
        trim = False
        for line, following in zip(block, block[1:]):
            left = line[-1] if line else None
            right = following[0] if following else None
            split = bool(left and right and
                         (not vocab[right] or vocab[left+right] > vocab[right]))
            body = line[int(trim):]
            trim = split
            if left and right and not split and body and body[0]:
                readable = tuple(filter(None, body))
                if len(readable) >= 4:
                    yield page, readable


def simulate(name, rows, trials):
    expected, plan = quotas(rows)
    bootstrap = products(rows)
    rng = Random(733)
    points = []
    noisy = found = 0
    for trial in range(1, 21):
        choices = [rng.randrange(len(flags)) for _, _, flags in rows]
        base = measure(rows, choices, bootstrap)
        noisy += base[1] > 1
        changed = promote(rows, choices, plan, rng)
        result = ('', '', '')
        if changed is not None:
            changes = Counter()
            for (_, group, flags), old, new in zip(rows, choices, changed, strict=True):
                if old != new:
                    if flags[old] or not flags[new]:
                        raise ValueError('Invalid exchange')
                    changes[group] += 1
            if changes != Counter(plan):
                raise ValueError('Allocation mismatch')
            result = measure(rows, changed, bootstrap)
            points.append(result[0])
            found += result[1] > 1
        trials.append((name, trial, *base, int(changed is not None), *result))
    return (len(rows), expected, sum(plan.values()), len(points), found,
            fmean(points) if points else 0., noisy, int(found >= 16))


def run(verify):
    folder = Path(os.environ.get('DATA', ROOT/'dl'))
    mapping = Path('results/t442/t442b_tables.json')
    raw_map = (ROOT/mapping).read_bytes()
    gc = json.loads(raw_map)['GC']
    hashes = [('path', 'sha256'), (str(mapping), hashlib.sha256(raw_map).hexdigest())]
    checks = [('reading', 'metric', 'published', 'recount', 'tolerance', 'status')]
    controls = [('reading', *FIELDS)]
    trials = [('reading', 'trial', 'plain', 'plain_lo', 'plain_hi', 'complete',
               'planted', 'planted_lo', 'planted_hi')]
    for name, target in REFERENCE.items():
        path = Path('ivtff')/(name+'-n.txt')
        raw = (folder/path).read_bytes()
        hashes.append(('$DATA/'+str(path), hashlib.sha256(raw).hexdigest()))
        lines = list(continuing(raw, gc if name == 'GC2a' else None))
        result = simulate(name, list(candidates(lines)), trials)
        print(name, result, flush=True)
        controls.append((name, *result))
        for field, wanted, got in zip(FIELDS, (*target, 1), result, strict=True):
            tol = {'expected': .005, 'mean': .0005}.get(field, 0)
            status = 'pass' if abs(wanted-got) <= tol else 'fail'
            checks.append((name, field, wanted, got, tol, status))
    for file, table in [('inputs', hashes), ('controls', controls),
                        ('trials', trials), ('checks', checks)]:
        emit(file, table, verify)
    if len(checks) != 25 or any(row[-1] != 'pass' for row in checks[1:]):
        raise SystemExit('Refuted. See checks.csv')
    print('Supported')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--toy', action='store_true')
    parser.add_argument('--mutate', action='store_true')
    parser.add_argument('--verify', action='store_true')
    args = parser.parse_args()
    emit('toy', toy(args.mutate), True)
    if not args.toy:
        run(args.verify)
