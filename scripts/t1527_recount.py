"""Recount the inventory, exact shuffle SD and planted detections of T670.

usage: t1527_recount.py IVTFF_DIR OUT_JSON [--code TABLES_JSON [--blind=STEP]]

Without --code every unstated step takes the blind reading. With it each takes
the reviewed code's convention, and --blind=STEP puts one step back.
STEP is split, readable, tags, alphabet, bootstrap, blocks or pages.
"""
import json
import math
import random
import re
import sys
from collections import Counter
from pathlib import Path

READINGS = (('ZL3b', 'ZL3b-n.txt'), ('IT2a', 'IT2a-n.txt'), ('GC2a', 'GC2a-n.txt'))


STEPS = ('split', 'readable', 'tags', 'alphabet', 'bootstrap', 'blocks', 'pages')
CODE = set()
TABLE = {}


def parse(path, gc):
    """Return paragraphs of Currier B and every word in the reading."""
    paragraphs, vocab = [], Counter()
    language, page, current, previous = None, None, None, None
    for raw in path.read_text(encoding='latin-1').splitlines():
        if not raw or raw.startswith('#'):
            continue
        head = re.match(r'<(f\w+)>\s*<!(.*)>', raw)
        if head:
            page = head.group(1)
            found = re.search(r'\$L=(\w)', head.group(2))
            language = found.group(1) if found else None
            continue
        locus = re.match(r'<([^,>]+),.(\w)\w?>\s*(.*)', raw)
        if not locus or locus.group(2) != 'P' or ('pages' in CODE and not re.match(r'<f\d+[rv]\d?\.', raw)):
            continue
        body = locus.group(3)
        start, end = '<%>' in body, '<$>' in body
        body = re.sub(r'<![^>]*>|<@[^>]*>|<%>|<\$>', '', body)
        if 'tags' in CODE:
            body = re.sub(r'<->|<~>', '.', body)
            body = re.sub(r'<[^>]*>', '', body)
        else:
            body = re.sub(r'<[^>]*>', '.', body)
        body = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', body)
        body = body.replace('{', '').replace('}', '')
        words = [w for w in (x.strip() for x in re.split(r'[.,]', body)) if w]
        if gc and 'alphabet' in CODE:
            words = [''.join(TABLE.get(u, '?') for u in re.findall(r'@\d{3};|.', w)) for w in words]
        if 'readable' in CODE:
            words = [w if re.fullmatch('[a-z]+', w) or (gc and 'alphabet' not in CODE and '?' not in w) else '?'
                     for w in words]
        if language != 'B':
            if 'split' not in CODE:
                vocab.update(w for w in words if '?' not in w)
            continue
        vocab.update(w for w in (words[1:-1] if 'split' in CODE else words) if '?' not in w)
        if 'blocks' in CODE:
            start = start or '@P' in raw.split('>')[0] or page != previous
            previous = None if end else page
        if start or current is None:
            current = []
            paragraphs.append(current)
        current.append((page, locus.group(1), words))
        if end:
            current = None
    return paragraphs, vocab


def length(word, gc):
    if gc and 'alphabet' not in CODE:
        return len(word)
    word = re.sub(r'@\d+;', '*', word).replace("'", '').lower()
    return len(re.sub(r'cth|ckh|cph|cfh|ch|sh', '*', word))


def guessed(before, opener, vocab):
    """The reviewed filter: a line's first word looks like the rest of the word before it."""
    if '?' in opener or '?' in before:
        return False
    return vocab[before + opener] > vocab[opener] or not vocab[opener]


def lines(paragraphs, vocab, gc, split):
    """Per paragraph, the eligible continuing lines and the eligible final line."""
    out, tally = [], dict(no_last=0, split=0, unknown=0, short=0, final_bad=0, finals=0, main=0)
    for paragraph in paragraphs:
        continuing, final, drop = [], None, False
        for index, (page, locus, words) in enumerate(paragraph):
            last = index == len(paragraph) - 1
            if 'split' in CODE and split:
                drop = bool(index and words and paragraph[index - 1][2]
                            and guessed(paragraph[index - 1][2][-1], words[0], vocab))
            tokens = words[1:] if drop else words
            drop = False
            lengths = [length(w, gc) for w in tokens if '?' not in w]
            kind = None
            if not tokens or '?' in tokens[-1]:
                kind = 'no_last'
            elif split and not last:
                following = paragraph[index + 1][2]
                if 'split' in CODE:
                    if following and guessed(words[-1], following[0], vocab):
                        kind = 'split'
                    elif not following or '?' in following[0]:
                        kind = 'unknown'
                elif not following or '?' in following[0]:
                    kind = 'unknown'
                elif tokens[-1] + following[0] in vocab:
                    kind, drop = 'split', True
            if kind is None and len(lengths) < 4:
                kind = 'short'
            if last:
                if kind:
                    tally['final_bad'] += 1
                else:
                    tally['finals'] += 1
                    final = lengths
            elif kind:
                tally[kind] += 1
            else:
                tally['main'] += 1
                continuing.append(lengths)
        out.append((paragraph[0][0], continuing, final))
    return out, tally


def contrast_d(lengths, sd):
    return (lengths[-1] - (sum(lengths) - lengths[-1]) / (len(lengths) - 1)) / sd


def line_variance(lengths, sd):
    n, total = len(lengths), sum(lengths)
    return (n * sum(x * x for x in lengths) - total * total) / ((n - 1) ** 2 * sd * sd)


def enumerated_variance(lengths, sd):
    """Variance of D over every possible last position."""
    values = []
    for i in range(len(lengths)):
        rest = lengths[:i] + lengths[i + 1:]
        values.append(contrast_d(rest + [lengths[i]], sd))
    mean = sum(values) / len(values)
    return sum((v - mean) ** 2 for v in values) / len(values)


def percentile(ordered, q):
    position = q * (len(ordered) - 1)
    low = math.floor(position)
    high = min(low + 1, len(ordered) - 1)
    return ordered[low] + (ordered[high] - ordered[low]) * (position - low)


def interval(rows):
    """Whole-page bootstrap of the mean paragraph difference; rows are (page, value)."""
    pages = {}
    for page, value in rows:
        entry = pages.setdefault(page, [0.0, 0])
        entry[0] += value
        entry[1] += 1
    blocks = list(pages.values())
    rng = random.Random(670)
    draws = []
    for _ in range(2000):
        total, count = 0.0, 0
        if 'bootstrap' in CODE:
            picks = rng.choices(range(len(blocks)), k=len(blocks))
        else:
            picks = [rng.randrange(len(blocks)) for _ in blocks]
        for pick in picks:
            block = blocks[pick]
            total += block[0]
            count += block[1]
        draws.append(total / count)
    draws.sort()
    return percentile(draws, .025), percentile(draws, .975)


def mean_var(values):
    mean = sum(values) / len(values)
    return mean, sum((v - mean) ** 2 for v in values) / len(values)


def cell(paragraphs, vocab, gc, split):
    units, tally = lines(paragraphs, vocab, gc, split)
    words = [x for _, continuing, _ in units for line in continuing for x in line]
    sd = math.sqrt(mean_var(words)[1])
    matched, exact, near, unmatched = [], 0, 0, 0
    for page, continuing, final in units:
        if final is None:
            continue
        chosen = [c for c in continuing if len(c) == len(final)]
        if chosen:
            exact += 1
        else:
            chosen = [c for c in continuing if abs(len(c) - len(final)) <= 1]
            if chosen:
                near += 1
        if chosen:
            matched.append((page, [sorted(c) for c in chosen], sorted(final)))
        else:
            unmatched += 1
    variance = 0.0
    for _, chosen, final in matched:
        for line in chosen + [final]:
            assert math.isclose(line_variance(line, sd), enumerated_variance(line, sd),
                                rel_tol=1e-9, abs_tol=1e-12)
        variance += line_variance(final, sd) + sum(line_variance(c, sd) for c in chosen) / len(chosen) ** 2
    null_sd = math.sqrt(variance) / len(matched)

    rng = random.Random(670)
    standardized, trials = [], []
    for trial in range(200):
        rows = []
        for page, chosen, final in matched:
            ds = []
            for line in chosen + [final]:
                shuffled = line[:]
                rng.shuffle(shuffled)
                ds.append(contrast_d(shuffled, sd))
            rows.append((page, sum(ds[:-1]) / len(chosen) - ds[-1]))
        base = sum(v for _, v in rows) / len(rows)
        standardized.append(base / null_sd)
        if trial < 20:
            low_c, high_c = interval([(p, v - .3) for p, v in rows])
            low_f, high_f = interval([(p, v + .3) for p, v in rows])
            trials.append([base, low_c, high_c, low_f, high_f])
    mean, var = mean_var(standardized)
    inventory = dict(
        Paragraphs=len(units), Continuing=tally['main'], Finals=tally['finals'],
        **{'Ineligible-final': tally['final_bad'], 'Unmatched': unmatched, 'Exact': exact,
           'Near': near, 'Matched': len(matched),
           'Matched-lines': sum(len(c) for _, c, _ in matched),
           'Pages': len({p for p, _, _ in matched}), 'Scale': sd})
    checks = {'Null-SD': null_sd, 'Mean': mean, 'Variance': var, 'SE': 1 / math.sqrt(200),
              'Mean-in-SE': mean * math.sqrt(200),
              'Continuing-hits': sum(t[2] < 0 for t in trials),
              'Final-hits': sum(t[3] > 0 for t in trials)}
    return dict(inventory=inventory, checks=checks, trials=trials,
                tally=tally, standardized=standardized)


def main():
    source, out = Path(sys.argv[1]), Path(sys.argv[2])
    if '--code' in sys.argv:
        TABLE.update(json.loads(Path(sys.argv[sys.argv.index('--code') + 1]).read_text())['GC'])
        CODE.update(STEPS)
        CODE.difference_update(a.split('=')[1] for a in sys.argv if a.startswith('--blind='))
    cells = {}
    for reading, name in READINGS:
        paragraphs, vocab = parse(source / name, reading == 'GC2a')
        for split, label in ((True, 'filter'), (False, 'all')):
            cells[f'{reading}-B-{label}'] = cell(paragraphs, vocab, reading == 'GC2a', split)
    draws = [z for c in cells.values() for z in c['standardized']]
    mean, var = mean_var(draws)
    largest = max(abs(c['checks']['Mean-in-SE']) for c in cells.values())
    pooled = {'Draws': len(draws), 'Mean': mean, 'Variance': var, 'Max-abs-mean-in-SE': largest,
              'Shuffle-pass': abs(mean) <= .05 and .9 <= var <= 1.1 and largest <= 3.5,
              'Plant-pass': all(c['checks'][k] >= 18 for c in cells.values()
                                for k in ('Continuing-hits', 'Final-hits'))}
    for c in cells.values():
        del c['standardized']
    out.write_text(json.dumps(dict(cells=cells, pooled=pooled), indent=1, sort_keys=True) + '\n')


if __name__ == '__main__':
    main()
