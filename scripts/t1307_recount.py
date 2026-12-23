import os, random, re, sys
from math import sqrt

DATA = os.path.expanduser('~/Source/voynich-log/dl/ivtff')
EDITIONS = ('ZL3b', 'IT2a')
OFFSETS = (-2, -1, 0, 1, 2)
PERMS = 1000
SEED = 1307


def clean(text):
    text = re.sub(r'<[^>]*>', '', text)
    text = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', text)
    text = re.sub(r'@(\d+);', lambda m: chr(0xE000 + int(m.group(1))), text)
    return re.sub(r"[{}'\s]", '', text)


def first_glyph(word):
    m = re.match(r'cth|ckh|cph|cfh|ch|sh', word.lower())
    return m.group(0) if m else word[0].lower()


def parse(path):
    """Paragraphs as (section, page, [line]), a line being (words, gap)."""
    paras, section, page, cur = [], None, None, None
    for raw in open(path, encoding='utf-8', errors='replace'):
        head = re.match(r'<(f\w+)>\s', raw)
        if head:
            page, cur = head.group(1), None
            m = re.search(r'\$L=(\w)', raw)
            section = m.group(1) if m else None
            continue
        locus = re.match(r'<f\w+\.\w+,.(\w)\w>\s+(.*)', raw)
        if not locus or locus.group(1) != 'P':
            continue
        body = locus.group(2)
        if cur is None or '<%>' in body:
            cur = []
            paras.append((section, page, cur))
        gap = '<->' in body or '<~>' in body
        words = [w for w in re.split(r'[.,]', clean(body)) if w]
        cur.append((words, gap))
        if '<$>' in body:
            cur = None
    return [p for p in paras if p[0] in ('A', 'B')]


def build(paras):
    glyphs, cells = [], {}
    pairs = {s: {d: [] for d in OFFSETS} for s in 'AB'}
    for section, page, lines in paras:
        above = None
        for words, gap in lines:
            if gap or not words:
                above = None
                continue
            length = sum(map(len, words)) + len(words) - 1
            here, x = [], 0
            for i, w in enumerate(words):
                cls = 'first' if i == 0 else 'last' if i == len(words) - 1 else 'middle'
                token = len(glyphs)
                glyphs.append(first_glyph(w))
                cells.setdefault((page, 5 * x // length, cls), []).append(token)
                here.append((x, token))
                x += len(w) + 1
            if above:
                upper, upper_len = above
                for x, low in here[1:]:
                    if x >= upper_len:
                        continue
                    k = max(j for j, (s, _) in enumerate(upper) if s <= x)
                    for d in OFFSETS:
                        if 0 <= k + d < len(upper):
                            up = upper[k + d][1]
                            if '?' not in (glyphs[low], glyphs[up]):
                                pairs[section][d].append((low, up))
            above = (here, length)
    return glyphs, list(cells.values()), pairs


def count(glyphs, pairs):
    return {(s, d): sum(glyphs[a] == glyphs[b] for a, b in pairs[s][d])
            for s in 'AB' for d in OFFSETS}


def mean(v):
    return sum(v) / len(v)


def sd(v):
    m = mean(v)
    return sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1))


def measure(edition):
    glyphs, cells, pairs = build(parse(os.path.join(DATA, edition + '-n.txt')))
    observed = count(glyphs, pairs)
    rng = random.Random(SEED)
    draws = {key: [] for key in observed}
    perm = glyphs[:]
    for _ in range(PERMS):
        for cell in cells:
            if len(cell) > 1:
                values = [glyphs[t] for t in cell]
                rng.shuffle(values)
                for t, v in zip(cell, values):
                    perm[t] = v
        for key, value in count(perm, pairs).items():
            draws[key].append(value)
    out = {}
    for name, sections in (('A+B', 'AB'), ('A', 'A'), ('B', 'B')):
        obs, sim, oe = {}, {}, {}
        for d in OFFSETS:
            obs[d] = sum(observed[s, d] for s in sections)
            sim[d] = [sum(draws[s, d][i] for s in sections) for i in range(PERMS)]
            e = mean(sim[d])
            oe[d] = obs[d] / e
            out[name, 'oe%+d' % d] = (oe[d], oe[d] * sd(sim[d]) / e / sqrt(PERMS))
        out[name, 'n'] = (sum(len(pairs[s][0]) for s in sections), 0.0)
        z = (obs[0] - mean(sim[0])) / sd(sim[0])
        out[name, 'z'] = (z, sqrt((1 + z * z / 2) / PERMS))
        weights = {-2: 0.5, 0: -1.0, 2: 0.5}
        linear = [sum(w * oe[d] * (sim[d][i] / mean(sim[d]) - 1) for d, w in weights.items())
                  for i in range(PERMS)]
        out[name, 'peak'] = (oe[0] - (oe[-2] + oe[2]) / 2, sd(linear) / sqrt(PERMS))
    return out


if __name__ == '__main__':
    print('edition,section,value,recount,se')
    for edition in EDITIONS:
        for (section, value), (v, se) in measure(edition).items():
            print(f'{edition},{section},{value},{v:.6f},{se:.6f}')
