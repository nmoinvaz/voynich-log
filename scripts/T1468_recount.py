"""Recount of T419d under the reviewed parse, with own random streams. Usage: T1468_recount.py DL OUT.csv"""
import collections
import csv
import html
import pathlib
import random
import re
import statistics
import sys
import unicodedata

DL = pathlib.Path(sys.argv[1])
DRAWS = 200
CONTROL_DRAWS = 50
GLYPH = re.compile(r'cth|ckh|cph|cfh|ch|sh|[a-z]')
CLOSING = re.compile(r'([ao]?i*[nrlmsg]|y)$')
LANGS = ('Latin', 'Italian', 'German')


def paragraph_lines(path):
    language = {}
    for raw in path.read_text(encoding='utf-8').splitlines():
        head = re.match(r'<(f\d+[rv]\d?)>\s.*\$L=([AB])', raw)
        if head:
            language[head[1]] = head[2]
            continue
        row = re.match(r'<(f\d+[rv]\d?)\.\d+,[@+*=~&]?P\w?>\s*(.*)', raw)
        if not row or row[1] not in language:
            continue
        text = re.sub(r'\[([^:\]]*)(?::[^\]]*)?\]', r'\1', row[2]).replace('<->', '.')
        text = re.sub(r'\{([^}]*)\}', r'\1', re.sub(r'<[^>]*>', '', text)).replace(',', '.')
        words = [w for w in text.split('.') if re.fullmatch('[a-z]+', w)]
        if words:
            yield language[row[1]], row[1], words


def bible(name):
    raw = (DL / 'bible' / f'{name}.xml').read_text(encoding='utf-8')
    words = []
    for verse in re.findall(r'''<seg id=['"]b\.\w+\.\d+\.\d+['"][^>]*>(.*?)</seg>''', raw, flags=re.S):
        for word in re.findall(r'[^\W\d_]+', html.unescape(verse).lower()):
            letters = ''.join(c for c in unicodedata.normalize('NFD', word) if unicodedata.category(c)[0] == 'L')
            if letters:
                words.append(letters)
    return words


def voynich_split(word):
    found = CLOSING.search(word)
    if not found:
        return None
    return GLYPH.findall(word[:found.start()]), GLYPH.findall(found[1])


def natural_split(word):
    end = len(word)
    while end and word[end - 1] not in 'aeiouy':
        end -= 1
    if not end:
        return None
    while end and word[end - 1] in 'aeiouy':
        end -= 1
    return list(word[:end]), list(word[end:])


# a token is (page, rest of the stratum, fixed length, shuffled length)
def closer_tokens(text, split, min_body=0, first=False):
    out = []
    for page, words in text:
        for word in words:
            parts = split(word)
            if not parts or len(parts[0]) < min_body:
                continue
            body, closing = parts
            last = body[-1] if body else ''
            out.append((page, (body[0], last) if first else last, len(body), len(closing)))
    return out


def run_tokens(text, units, letter, start_fixed=False):
    out = []
    for page, words in text:
        for word in words:
            seq = units(word)
            at = [i for i, u in enumerate(seq) if u == letter]
            if not at or at[-1] - at[0] + 1 != len(at):
                continue
            i, j = at[0], at[-1] + 1
            if start_fixed and i == 0:
                continue
            before = seq[i - 1] if i else '^'
            after = seq[j] if j < len(seq) else '$'
            stratum = (seq[0], before, after) if start_fixed else (before, after)
            out.append((page, stratum, len(seq) - len(at), min(4, len(at))))
    return out


def groups(tokens):
    found = collections.defaultdict(list)
    for i, t in enumerate(tokens):
        found[t[:2]].append(i)
    return found


def shuffled(tokens, strata, rng):
    values = [t[3] for t in tokens]
    for where in strata.values():
        if len(where) > 1:
            part = [values[i] for i in where]
            rng.shuffle(part)
            for i, v in zip(where, part):
                values[i] = v
    return values


def planted(tokens, strata, rng):
    values = shuffled(tokens, strata, rng)
    pools = {k: [values[i] for i in where] for k, where in strata.items()}
    pages = collections.defaultdict(list)
    for t, v in zip(tokens, values):
        pages[t[0]].append(t[2] + v)
    mean = {p: statistics.mean(v) for p, v in pages.items()}
    out = []
    for t in tokens:
        pair = rng.choice(pools[t[:2]]), rng.choice(pools[t[:2]])
        out.append(min(pair, key=lambda x: abs(t[2] + x - mean[t[0]])))
    return out


class Correlation:
    """Pearson r of the fixed lengths against any reordering or redraw of the other lengths."""

    def __init__(self, x):
        mean = sum(x) / len(x)
        self.dx = [a - mean for a in x]
        self.ssx = sum(a * a for a in self.dx)

    def __call__(self, y):
        n, total = len(y), sum(y)
        ssy = sum(b * b for b in y) - total * total / n
        if ssy <= 0:
            return 0.0
        return sum(a * b for a, b in zip(self.dx, y)) / (self.ssx * ssy) ** 0.5


def against_shuffles(tokens, strata, values, r_of, rng):
    held = [t[:3] + (v,) for t, v in zip(tokens, values)]
    null = [r_of(shuffled(held, strata, rng)) for _ in range(DRAWS)]
    delta = r_of(values) - statistics.mean(null)
    spread = statistics.pstdev(null)
    return delta, delta / (spread or 1e-9), spread


def measure(tokens, key, controls=False):
    strata = groups(tokens)
    r_of = Correlation([t[2] for t in tokens])
    values = [t[3] for t in tokens]
    delta, z, spread = against_shuffles(tokens, strata, values, r_of, random.Random(f'T1468 {key}'))
    out = {'tokens': len(tokens), 'raw': r_of(values), 'delta': delta, 'z': z, 'spread': spread}
    if controls:
        for name, make in (('plant', planted), ('shuffle', shuffled)):
            data = make(tokens, strata, random.Random(f'T1468 {key} {name}'))
            d, z, s = against_shuffles(tokens, strata, data, r_of, random.Random(f'T1468 {key} {name} null'))
            raws = [r_of(make(tokens, strata, random.Random(f'T1468 {key} {name} {i}'))) for i in range(CONTROL_DRAWS)]
            out.update({f'{name}_delta': d, f'{name}_z': z, f'{name}_spread': s,
                        f'{name}_draw_sd': statistics.stdev(raws)})
    return out


def main():
    bibles = {name: bible(name) for name in LANGS}
    editions = {e: list(paragraph_lines(DL / 'ivtff' / f))
                for e, f in (('ZL', 'ZL3b-n.txt'), ('IT', 'IT2a-n.txt'))}
    rows = []

    def put(cell, label, text, found):
        rows.extend((cell, label, text, k, f'{v:.8f}' if isinstance(v, float) else v) for k, v in found.items())

    for cell in 'AB':
        layout = [(page, words) for lang, page, words in editions['ZL'] if lang == cell]
        for name, words in bibles.items():
            stream = iter(words)
            poured = [(page, [next(stream) for _ in line]) for page, line in layout]
            pairs = collections.Counter(m[1] for _, line in poured for w in line for m in re.finditer(r'(.)\1+', w))
            letter = pairs.most_common(1)[0][0]
            rows.append((cell, 'letter', name, 'letter', letter))
            for label, tokens in (('M1', closer_tokens(poured, natural_split)),
                                  ('M2', run_tokens(poured, list, letter)),
                                  ('M1a', closer_tokens(poured, natural_split, 2)),
                                  ('M1b', closer_tokens(poured, natural_split, 2, True)),
                                  ('M2b', run_tokens(poured, list, letter, True))):
                put(cell, label, name, measure(tokens, f'{cell} {label} {name}'))
        for edition, lines in editions.items():
            text = [(page, words) for lang, page, words in lines if lang == cell]
            for label, tokens in (('M1', closer_tokens(text, voynich_split)),
                                  ('M2e', run_tokens(text, GLYPH.findall, 'e')),
                                  ('M2i', run_tokens(text, GLYPH.findall, 'i'))):
                put(cell, label, edition, measure(tokens, f'{cell} {label} {edition}', True))
            for label, tokens in (('M1a', closer_tokens(text, voynich_split, 2)),
                                  ('M1b', closer_tokens(text, voynich_split, 2, True)),
                                  ('M2be', run_tokens(text, GLYPH.findall, 'e', True)),
                                  ('M2bi', run_tokens(text, GLYPH.findall, 'i', True))):
                put(cell, label, edition, measure(tokens, f'{cell} {label} {edition}'))
            minims = collections.defaultdict(list)
            for _, words in text:
                for word in words:
                    runs = re.findall('i+', word)
                    if len(runs) == 1:
                        minims[re.sub('i+', 'ii', word)].append(len(runs[0]))
            for word in ('aiin', 'daiin', 'okaiin', 'qokaiin'):
                rows.append((cell, 'minims', edition, word, f'{statistics.mean(minims[word]):.8f}'))
        print(cell, flush=True)
    with open(sys.argv[2], 'w', newline='') as f:
        out = csv.writer(f, lineterminator='\n')
        out.writerow(['cell', 'measure', 'text', 'stat', 'value'])
        out.writerows(rows)


main()
