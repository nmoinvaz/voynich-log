"""Count word statistics of base-60 tables, the Voynich text and Latin prose.

usage: t1516_count.py ZL3b-n.txt latin.txt out.csv
"""
import csv
import math
import re
import sys
from collections import Counter

FIELDS = ['words', 'types', 'once', 'top10', 'top60', 'length', 'glyphs', 'h1', 'h2', 'repeat']
BASE = 60
UNIT4 = BASE ** 4
SUN = 59 * BASE ** 3 + 8 * BASE ** 2 + 19 * BASE + 37
MOON = 13 * UNIT4 + 10 * BASE ** 3 + 35 * BASE ** 2 + BASE + 15


def voynich(path, keep_braces):
    words = []
    with open(path, encoding='latin-1') as f:
        for line in f:
            if not line.startswith('<f'):
                continue
            text = line.partition('>')[2]
            if keep_braces:
                text = text.replace('{', '').replace('}', '')
            text = re.sub(r'\{[^}]*\}|<[^>]*>', '', text)
            text = re.sub(r'\[([^:\]]*)[^\]]*\]', r'\1', text)
            words += [w for w in re.split(r'[.,\s=\-!]+', text) if re.fullmatch('[a-z]+', w)]
    return words


def mean_motion(step):
    day = 0
    while True:
        day += 1
        # integers in units of 60^-4 degree keep the truncation exact
        degrees, fraction = divmod(day * step % (360 * UNIT4), UNIT4)
        row = [day % BASE, day // BASE % BASE, degrees // BASE, degrees % BASE]
        row += [fraction // BASE ** p % BASE for p in (3, 2, 1, 0)]
        yield row


def sines():
    for minute in range(1, 5401):
        value = round(60 * math.sin(math.radians(minute / 60)) * BASE ** 3)
        whole, fraction = divmod(value, BASE ** 3)
        # the script keeps two of the three rounded places
        yield [minute // 60, minute % 60, whole % BASE, fraction // BASE ** 2, fraction // BASE % BASE]


def one_sign(d):
    return chr(0x100 + d)


def letters(d):
    if d == 0:
        return 'o'
    tens, units = divmod(d, 10)
    return ('klmnpqrst'[tens - 1] if tens else '') + ('abcdefghi'[units - 1] if units else '')


def wedges(d):
    tens, units = divmod(d, 10)
    return 'u' * tens + 'i' * units if d else 'z'


def stream(rows, sign, whole, limit):
    words = []
    for row in rows:
        signs = [sign(d) for d in row]
        words += [''.join(signs[:2]), ''.join(signs[2:])] if whole else signs
        if len(words) >= limit:
            break
    return words[:limit]


def entropy(counts):
    total = sum(counts.values())
    return -sum(c / total * math.log2(c / total) for c in sorted(counts.values()))


def measure(words):
    n = len(words)
    types = Counter(words)
    glyphs = Counter(''.join(words))
    pairs = Counter(w[i:i + 2] for w in words for i in range(len(w) - 1))
    ranked = sorted(types.values(), reverse=True)
    h1 = entropy(glyphs)
    return {
        'words': n,
        'types': len(types),
        'once': 100 * ranked.count(1) / len(types),
        'top10': 100 * sum(ranked[:10]) / n,
        'top60': 100 * sum(ranked[:60]) / n,
        'length': sum(glyphs.values()) / n,
        'glyphs': len(glyphs),
        'h1': h1,
        'h2': entropy(pairs) - h1 if pairs else 0.0,
        'repeat': 100 * sum(a == b for a, b in zip(words, words[1:])) / n,
    }


def main(ivtff, latin, out):
    zl = voynich(ivtff, False)
    n = len(zl)
    with open(latin, encoding='utf-8') as f:
        prose = re.findall('[a-z]+', f.read().lower())
    texts = [('voynich', zl), ('latin', prose[:n])]
    for table, rows in (('sun', lambda: mean_motion(SUN)), ('moon', lambda: mean_motion(MOON)), ('sine', sines)):
        for style, sign in (('sign', one_sign), ('letter', letters), ('wedge', wedges)):
            for unit, whole in (('digit', False), ('number', True)):
                texts.append((f'{table}.{style}.{unit}', stream(rows(), sign, whole, n)))
    texts.append(('voynich.braces_kept', voynich(ivtff, True)))
    with open(out, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, ['text'] + FIELDS, lineterminator='\n')
        writer.writeheader()
        for name, words in texts:
            row = measure(words)
            for key in ('once', 'top10', 'top60', 'length', 'h1', 'h2', 'repeat'):
                row[key] = f'{row[key]:.6f}'
            writer.writerow({'text': name, **row})


main(*sys.argv[1:])
