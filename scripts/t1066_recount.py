"""Reproduce control counts for lengths near drawing breaks."""
import argparse
from collections import Counter, defaultdict
import csv
import io
import os
from pathlib import Path
from random import Random
import re
from statistics import fmean, pstdev

OUT = Path(__file__).resolve().parents[1]/'results'/'t1066'
GLYPH = re.compile('c[tkpf]h|[cs]h|[a-z]')


def resolve(text):
    return re.sub(r'\[([^]]*)\]', lambda m: m[1].split(':', 1)[0], text)


def raw_parts(text):
    bits = []
    for chunk in resolve(text).split('<->'):
        chunk = re.sub('<[^>]*>', '', chunk)
        chunk = re.sub(r'\{([^}]*)\}', r'\1', chunk)
        words = [len(GLYPH.findall(w)) if re.fullmatch('[a-z]+', w) else None
                 for w in re.split('[.,]', chunk) if w]
        if words:
            bits.append(words)
    live = [i for i, words in enumerate(bits) if any(words)]
    if not live:
        return []
    first, last = live[0], live[-1]
    parts = bits[first:last+1]
    parts[0] = [x for row in bits[:first] for x in row] + parts[0]
    parts[-1] += [x for row in bits[last+1:] for x in row]
    return parts


def targets(text, mutate=False):
    parts = raw_parts(text)
    for j, words in enumerate(parts):
        if mutate and j == 1:
            continue
        sizes = sorted(filter(None, words))
        if len(sizes) < 3:
            continue
        if j and words[0]:
            yield 'First', sizes
        if j+1 < len(parts) and words[-1]:
            yield 'Last', sizes


def contrast(values, at, sd):
    target = values[at]
    return (len(values)*target - sum(values))/((len(values)-1)*sd)


def detected(lo, hi, trait):
    return lo > 0 if trait > 0 else hi < 0


def toy(mutate):
    line = 'ab.a.aaa<->sh.chy.aaaa<->aaa.aa.a'
    multiple = list(targets(line, mutate))
    sample = [4, 3, 5]
    tests = {
        'two gaps': multiple == [('Last', [1, 2, 3]), ('First', [1, 2, 4]),
                                 ('Last', [1, 2, 4]), ('First', [1, 2, 3])],
        'unreadable edges': not list(targets('a.b.c.?<->?.a.b.c')),
        'minimum': list(targets('x.y<->a,b,c')) == [('First', [1, 1, 1])],
        'outside break': not list(targets('?.?<->a.b.c<->?')),
        'positive': contrast([5, *sample[1:]], 0, 2) == .5 and detected(.1, .9, 1),
        'negative': contrast([3, *sample[1:]], 0, 2) == -.5 and detected(-.9, -.1, -1),
        'wrong direction': not detected(.1, .9, -1) and not detected(-.9, -.1, 1),
    }
    failed = [k for k in tests if not tests[k]]
    if failed:
        raise SystemExit('Toy failed: '+repr(failed))
    return [('check', 'status')] + [(key, 'pass') for key in tests]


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


def source(name):
    location = Path(os.environ['DATA'])/'ivtff'/(name+'-n.txt')
    header = re.compile(r'<(f\d+[rv]\d?)>\s*<!(.*)>')
    locus = re.compile(r'<(f\d+[rv]\d?)\.\d+,([@+*=~&/!]?)P\w?>\s*(.*)')
    sections = {}
    segments = defaultdict(list)
    blocks = defaultdict(list)
    prior = None
    with location.open(encoding='utf-8') as f:
        for line in f:
            page = header.match(line)
            if page:
                tag = re.search(r'\$L=([AB])', page[2])
                if tag:
                    sections[page[1]] = tag[1]
                continue
            loc = locus.match(line)
            if not loc or loc[1] not in sections:
                continue
            page, role, text = loc.groups()
            section = sections[page]
            if role not in ('/', '!'):
                for side, sizes in targets(text):
                    segments[section, side].append((page, sizes))
            if page != prior or role == '@' or '<%>' in text:
                blocks[section].append([])
            prior = None if '<$>' in text else page
            body = re.sub(r'<[!@][^>]*>', '', resolve(text))
            body = re.sub(r'\{([^}]*)\}', r'\1', body)
            body = re.sub(r'<[-~]>', '.', body)
            body = re.sub(r'<[^>]*>|\s', '', body)
            words = [w if re.fullmatch('[a-z]+', w) else None
                     for w in re.split('[.,]', body) if w]
            blocks[section][-1].append(words)
    return segments, blocks


def reference(blocks):
    vocab = Counter(w for paragraph in blocks for row in paragraph for w in row[1:-1] if w)
    groups = []
    for paragraph in blocks:
        split = [False]
        for a, b in zip(paragraph, paragraph[1:]):
            split.append(bool(a and b and a[-1] and b[0] and
                              (not vocab[b[0]] or vocab[a[-1]+b[0]] > vocab[b[0]])))
        for i, words in enumerate(paragraph[:-1]):
            if split[i+1] or not paragraph[i+1] or not paragraph[i+1][0]:
                continue
            keep = words[int(split[i]):]
            if not keep or not keep[-1]:
                continue
            lengths = [len(GLYPH.findall(w)) for w in keep if w]
            if len(lengths) >= 4:
                groups.append((bool(keep[0]), lengths))
    sd = pstdev(x for _, values in groups for x in values)
    traits = {'First': fmean(contrast(v, 0, sd) for first, v in groups if first),
              'Last': fmean(contrast(v, -1, sd) for _, v in groups)}
    return sd, traits


def percentile(ordered, q):
    x = q*(len(ordered)-1)
    j = int(x)
    return ordered[j]+(x-j)*(ordered[j+1]-ordered[j])


def simulate(rows, trait, sd):
    ids = {}
    queue = [(ids.setdefault(page, len(ids)), sizes) for page, sizes in rows]
    n = len(ids)
    count = Counter(j for j, _ in queue)
    bootstrap = Random(738)
    draws = [bootstrap.choices(range(n), k=n) for _ in range(2000)]
    divisors = [sum(count[i] for i in draw) for draw in draws]
    rng = Random(738)
    for i in range(20):
        sums = [0.]*n
        for page, lengths in queue:
            perm = lengths.copy()
            rng.shuffle(perm)
            sums[page] += contrast(perm, 0, sd)
        means = sorted(sum(sums[j] for j in draw)/divisor for draw, divisor in zip(draws, divisors))
        low, high = percentile(means, .025), percentile(means, .975)
        # A fixed addition to every target translates every bootstrap mean equally.
        shift = trait/2
        yield (i, sum(sums)/len(rows)+shift, low+shift, high+shift,
               int(detected(low+shift, high+shift, trait)), int(detected(low, high, trait)))


TARGETS = {('ZL3b', 'A'): ((197, .18145, 5), (407, .01119, 0)),
           ('ZL3b', 'B'): ((160, .14769, 2), (176, -.24497, 7)),
           ('IT2a', 'A'): ((210, .18456, 2), (429, -.04118, 2)),
           ('IT2a', 'B'): ((162, .15818, 5), (171, -.35196, 12))}


def run(verify):
    calls = [('reading', 'section', 'side', 'targets', 'pages', 'sd', 'line_trait',
              'mean_plant', 'detected', 'plain', 'testable')]
    checks = [('reading', 'section', 'side', 'field', 'expected', 'actual', 'tolerance', 'match')]
    copies = [('reading', 'section', 'side', 'trial', 'mean', 'low', 'high', 'detected', 'plain')]
    for name in ('ZL3b', 'IT2a'):
        segments, blocks = source(name)
        for section in 'AB':
            sd, traits = reference(blocks[section])
            for side, target in zip(('First', 'Last'), TARGETS[name, section]):
                key = name, section, side
                lengths = segments[section, side]
                trait = traits[side]
                trials = list(simulate(lengths, trait, sd))
                hits, noisy = (sum(row[j] for row in trials) for j in (4, 5))
                mean = fmean(row[1] for row in trials)
                calls.append((*key, len(lengths), len({p for p, _ in lengths}), f'{sd:.8f}',
                              f'{trait:.8f}', f'{mean:.8f}', hits, noisy, int(hits >= 16)))
                print(calls[-1], flush=True)
                for i, x, lo, hi, found, plain in trials:
                    copies.append((*key, i, f'{x:.9f}', f'{lo:.9f}', f'{hi:.9f}', found, plain))
                for field, want, actual, tol in zip(('count', 'trait', 'hits', 'testable'),
                                                    (*target, 0), (len(lengths), trait, hits, int(hits >= 16)),
                                                    (0, .0005, 0, 0)):
                    checks.append((*key, field, want, actual, tol, int(abs(actual-want) <= tol)))
    emit('controls', calls, verify)
    emit('copies', copies, verify)
    emit('checks', checks, verify)
    if len(checks) != 33 or any(not row[-1] for row in checks[1:]):
        raise SystemExit('Recount mismatch. See checks.csv')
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
