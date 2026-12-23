"""Recount of T412d and T412d2. Usage: t1479_recount.py DL OUT.json [--keep-braces] [--only-voynich] [--reviewed [--delete-braces]]
--reviewed applies the conventions of the reviewed code (results/t1479/unstated.csv)."""
import html, json, math, random, re, sys, unicodedata
from collections import Counter, defaultdict
from itertools import combinations
import xml.etree.ElementTree as ET

DL, OUT = sys.argv[1], sys.argv[2]
KEEP = '--keep-braces' in sys.argv
VONLY = '--only-voynich' in sys.argv
DRAWS, HALVES, HDRAWS = 100, 200, 5
REVIEWED = '--reviewed' in sys.argv
if REVIEWED:
    KEEP = '--delete-braces' not in sys.argv
CTX = 40 if REVIEWED else 100
GLYPH = re.compile('cth|ckh|cph|cfh|ch|sh|[a-z]')


def load(name):
    """paragraph lines as (page, language, words)"""
    lines, lang = [], {}
    for raw in open(f'{DL}/ivtff/{name}', encoding='latin-1'):
        if raw.startswith('#') or not raw.startswith('<'):
            continue
        head = re.match(r'<(f[^>.]+)>\s+<!(.*)>', raw)
        if head:
            m = re.search(r'\$L=(\w)', head.group(2))
            lang[head.group(1)] = m.group(1) if m else None
            continue
        m = re.match(r'<(f[^.>]+)\.[^,>]+,.(\w)\w*[^>]*>\s*(.*)', raw.rstrip('\n'))
        if not m or m.group(2) != 'P':
            continue
        t = re.sub(r'<!.*?>', '', m.group(3))
        t = t.replace('<->', '.').replace('<~>', '.')
        t = re.sub(r'<[^>]*>', '', t)
        t = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', t)
        t = re.sub(r'[{}]', '', t) if KEEP else re.sub(r'\{[^}]*\}', '', t)
        words = [w for w in re.split(r'[.,\s]+', t) if re.fullmatch('[a-z]+', w)]
        lines.append((m.group(1), lang.get(m.group(1)), words))
    return lines


def load_reviewed(name):
    lines, lang = [], {}
    for raw in open(f'{DL}/ivtff/{name}', encoding='utf-8'):
        h = re.match(r'<(f\d+[rv]\d?)>\s.*\$L=([AB])', raw)
        if h:
            lang[h[1]] = h[2]
            continue
        m = re.match(r'<(f\d+[rv]\d?)\.\d+,[@+*=~&]?P\w?>\s*(.*)', raw)
        if not m or m[1] not in lang:
            continue
        t = re.sub(r'\[([^:\]]*)(:[^\]]*)?\]', r'\1', m[2]).replace('<->', '.')
        t = re.sub(r'<[^>]*>', '', t)
        t = re.sub(r'\{([^}]*)\}', r'\1' if KEEP else '', t).replace(',', '.')
        words = [tuple(GLYPH.findall(w)) for w in t.split('.') if re.fullmatch('[a-z]+', w)]
        if words:
            lines.append((m[1], lang[m[1]], words))
    return lines


def bible_reviewed(language):
    raw = open(f'{DL}/bible/{language}.xml', encoding='utf-8').read()
    words = []
    for seg in re.findall(r"""<seg id=['"]b\.\w+\.\d+\.\d+['"][^>]*>(.*?)</seg>""", raw, flags=re.S):
        words += re.findall(r'[^\W\d_]+', html.unescape(seg).lower())
    words = (tuple(c for c in unicodedata.normalize('NFD', w.lower())
                   if unicodedata.category(c).startswith('L')) for w in words)
    return [w for w in words if w]


def bible(language):
    words = []
    for seg in ET.parse(f'{DL}/bible/{language}.xml').getroot().iter('seg'):
        t = unicodedata.normalize('NFD', (seg.text or '').lower())
        t = ''.join(c for c in t if not unicodedata.combining(c))
        words += re.findall(r'[^\W\d_]+', t)
    return words


def tokens(lines, fn):
    """(page, frame, value, previous last letter, next first letter)"""
    out = []
    for page, _, ws in lines:
        for i, w in enumerate(ws):
            r = fn(w)
            if r:
                out.append((page, r[0], r[1], ws[i - 1][-1] if i else '^',
                            ws[i + 1][0] if i + 1 < len(ws) else '$'))
    return out


def common(toks):
    n = Counter(t[1] for t in toks)
    return [t for t in toks if n[t[1]] >= 10]


def run(g):
    def fn(w):
        m = list(re.finditer(g + '+', w))
        if len(m) == 1:
            a, b = m[0].span()
            return w[:a] + '*' + w[b:], str(min(b - a, 4))
    return fn


def sole(pat, w):
    m = list(re.finditer(pat, w))
    if len(m) == 1:
        a, b = m[0].span()
        return w[:a] + '*' + w[b:], m[0].group()


def gallows(w):
    r = sole('[ktpf]', w)
    if r and r[1] in 'kt':
        i = w.index(r[1])
        if not (w[i - 1:i] == 'c' and w[i + 1:i + 2] == 'h'):
            return r


def q(w):
    if w.startswith('qo'):
        return w[1:], 'q'
    if w.startswith('o'):
        return w, '-'


def lr(w):
    if w[-1] in 'lr':
        return w[:-1] + '*', w[-1]


def d(w):
    if w.endswith('y'):
        return (w[:-2] + '*y', 'd') if w.endswith('dy') else (w[:-1] + '*y', '-')


SWITCHES = [('e-run', run('e')), ('i-run', run('i')), ('k/t', gallows),
            ('ch/sh', lambda w: sole('ch|sh', w)), ('q before o', q),
            ('a/o before closer', lambda w: sole('[ao](?=[ilrmns])', w)),
            ('l/r last', lr), ('d before final y', d)]


def final(x, y):
    return lambda w: (w[:-1] + '*', w[-1]) if w[-1] in (x, y) else None


def inside(x, y):
    pat = f'[{x}{y}](?=.)'
    return lambda w: sole(pat, w)


def pick(lines, make, letters, n):
    words = Counter(w for _, _, ws in lines for w in ws)
    frames = defaultdict(Counter)  # (pair member, frame) counts per single letter
    score = []
    if make is final:
        for w, c in words.items():
            frames[w[:-1]][w[-1]] += c
        per = Counter()
        for f, cnt in frames.items():
            for x, y in combinations(sorted(cnt), 2):
                if cnt[x] >= 2 and cnt[y] >= 2 and cnt[x] + cnt[y] >= 10:
                    per[x, y] += 1
    else:
        per = Counter()
        cand = defaultdict(Counter)
        for w, c in words.items():
            for i in range(len(w) - 1):
                cand[w[:i] + '*' + w[i + 1:]][w[i]] += c
        rough = Counter()
        for cnt in cand.values():
            for x, y in combinations(sorted(cnt), 2):
                if cnt[x] >= 2 and cnt[y] >= 2 and cnt[x] + cnt[y] >= 10:
                    rough[x, y] += 1
        for x, y in letters:
            fn = inside(x, y)
            got = defaultdict(Counter)
            if not rough[x, y]:
                continue
            for w, c in words.items():
                r = fn(w)
                if r:
                    got[r[0]][r[1]] += c
            per[x, y] = sum(1 for cnt in got.values()
                            if cnt[x] >= 2 and cnt[y] >= 2 and cnt[x] + cnt[y] >= 10)
    score = sorted(per.items(), key=lambda kv: (-kv[1], kv[0]))
    return [k for k, _ in score[:n]], [[''.join(k), v] for k, v in score[:n + 2]]


def H(counts, n):
    return math.log2(n) - sum(c * math.log2(c) for c in counts if c > 1) / n


def cond(keys, vals):
    """H(value | key) in bits"""
    n = len(vals)
    a = Counter(keys)
    b = Counter(zip(keys, vals))
    return (sum(c * math.log2(c) for c in a.values()) - sum(c * math.log2(c) for c in b.values())) / n


def groups(keys):
    g = defaultdict(list)
    for i, k in enumerate(keys):
        g[k].append(i)
    return [v for v in g.values() if len(v) > 1]


def shuffled(vals, grp, rng):
    out = vals[:]
    for ix in grp:
        x = [vals[i] for i in ix]
        rng.shuffle(x)
        for i, v in zip(ix, x):
            out[i] = v
    return out


def meansd(x):
    m = sum(x) / len(x)
    return m, math.sqrt(sum((v - m) ** 2 for v in x) / (len(x) - (not REVIEWED)))


def share(toks, draws, rng):
    frames = [t[1] for t in toks]
    vals = [t[2] for t in toks]
    h = H(Counter(vals).values(), len(vals))
    grp = groups([t[0] for t in toks])
    obs = h - cond(frames, vals)
    null = [h - cond(frames, shuffled(vals, grp, rng)) for _ in range(draws)]
    m, sd = meansd(null)
    return (obs - m) / h, sd / math.sqrt(draws) / h


def context(toks, ix, grp, rng, draws):
    """excess I(value; X | frame) over shuffles inside grp"""
    vals = [t[2] for t in toks]
    keys = [(t[1], t[ix]) for t in toks]
    frames = [t[1] for t in toks]
    # I(V;X|F) = H(V|F) - H(V|F,X); H(V|F) moves when the shuffle crosses frames
    def cmi(v):
        return cond(frames, v) - cond(keys, v)
    obs = cmi(vals)
    null = [cmi(shuffled(vals, grp, rng)) for _ in range(draws)]
    m, sd = meansd(null)
    return {'bits': obs - m, 'z': (obs - m) / sd if sd > 1e-12 else 0.0, 'sd': sd}


def measure(toks, key, free=False):
    rng = random.Random(f'{key}')
    n = len(toks)
    if free:
        v = shuffled([t[2] for t in toks], groups([t[0] for t in toks]), rng)
        toks = [(t[0], t[1], x, t[3], t[4]) for t, x in zip(toks, v)]
    cnt = Counter(t[2] for t in toks)
    R, se = share(toks, DRAWS, rng)
    pages = sorted({t[0] for t in toks})
    hs = []
    for _ in range(HALVES):
        half = set(rng.sample(pages, len(pages) // 2))
        hs.append(share([t for t in toks if t[0] in half], HDRAWS, rng)[0])
    sdh = meansd(hs)[1]
    res = {'tokens': n, 'values': [[k, c / n] for k, c in cnt.most_common()],
           'R': R, 'se_R': se, 'lo': R - 1.96 * sdh, 'hi': R + 1.96 * sdh, 'sdh': sdh}
    fg = groups([t[1] for t in toks])
    for name, ix in (('prev', 3), ('next', 4), ('page', 0)):
        res[name] = context(toks, ix, fg, rng, CTX)
    sg = groups([(t[1], t[0]) for t in toks])
    res['movable'] = sum(map(len, sg)) / n
    for name, ix in (('prev2', 3), ('next2', 4)):
        res[name] = context(toks, ix, sg, rng, DRAWS)
    z = max(res['prev']['z'], res['next']['z'])
    res['class'] = ('spelled' if R >= .5 else 'context-set' if z >= 4 else
                    'free stroke' if z < 3 else 'unclear')
    return res


def reviewed_switches():
    """the same switches on tuples of glyph units (benched gallows, ch and sh are one unit)"""
    def one(w, hit, mark):
        ix = [i for i in range(len(w)) if hit(i)]
        if len(ix) == 1:
            i = ix[0]
            return w[:i] + (mark,) + w[i + 1:], w[i]

    def urun(g):
        def fn(w):
            ix = [i for i, u in enumerate(w) if u == g]
            if ix and ix[-1] - ix[0] + 1 == len(ix):
                return w[:ix[0]] + ('*',) + w[ix[-1] + 1:], str(min(len(ix), 4))
        return fn

    gal = {'t', 'k', 'p', 'f', 'cth', 'ckh', 'cph', 'cfh'}

    def ugal(w):
        r = one(w, lambda i: w[i] in gal, 'G')
        if r and r[1] in ('k', 't'):
            return r

    def uq(w):
        if w[:2] == ('q', 'o'):
            return w[1:], 'q'
        if w[0] == 'o':
            return w, '-'

    def ulr(w):
        if len(w) >= 2 and w[-1] in ('l', 'r'):
            return w[:-1], w[-1]

    def ud(w):
        if len(w) >= 3 and w[-2:] == ('d', 'y'):
            return w[:-2] + ('y',), 'd'
        if len(w) >= 2 and w[-1] == 'y':
            return w, '-'

    def ao(w):
        return one(w, lambda i: w[i] in ('a', 'o') and i + 1 < len(w)
                   and w[i + 1] in ('i', 'l', 'r', 'm', 'n', 's'), 'V')

    return [('e-run', urun('e')), ('i-run', urun('i')), ('k/t', ugal),
            ('ch/sh', lambda w: one(w, lambda i: w[i] in ('ch', 'sh'), 'B')), ('q before o', uq),
            ('a/o before closer', ao), ('l/r last', ulr), ('d before final y', ud)]


if REVIEWED:
    load, bible, SWITCHES = load_reviewed, bible_reviewed, reviewed_switches()

    def final(x, y):
        return lambda w: (w[:-1], w[-1]) if len(w) >= 2 and w[-1] in (x, y) else None

    def inside(x, y):
        def fn(w):
            ix = [i for i, u in enumerate(w[:-1]) if u in (x, y)]
            if len(ix) == 1:
                return w[:ix[0]] + ('#',) + w[ix[0] + 1:], w[ix[0]]
        return fn

    def pick(lines, make, letters, n):
        frames = defaultdict(Counter)
        for _, _, ws in lines:
            for w in ws:
                if make is final:
                    if len(w) >= 2:
                        frames[w[:-1]][w[-1]] += 1
                else:
                    for i in range(len(w) - 1):
                        frames[w[:i] + ('#',) + w[i + 1:]][w[i]] += 1
        score = Counter()
        for c in frames.values():
            if sum(c.values()) >= 10:
                score.update(combinations(sorted(x for x, v in c.items() if v >= 2), 2))
        top = score.most_common(n + 2)
        return [k for k, _ in top[:n]], [[''.join(k), v] for k, v in top]

out = {'voynich': {}, 'natural': {}, 'picks': {}, 'context_draws': CTX}
zl = None
for tr, name in (('ZL', 'ZL3b-n.txt'), ('IT', 'IT2a-n.txt')):
    lines = load(name)
    if tr == 'ZL':
        zl = lines
    for lang in 'AB':
        cell = [l for l in lines if l[1] == lang]
        for sw, fn in SWITCHES:
            t = common(tokens(cell, fn))
            out['voynich'][f'{tr} {lang}|{sw}'] = measure(t, (tr, lang, sw))
            print(tr, lang, sw, len(t), flush=True)

if not VONLY:
    for language in ('Latin', 'Italian', 'German'):
        words = bible(language)
        lines, p = [], 0
        for page, _, ws in zl:
            lines.append((page, None, words[p:p + len(ws)]))
            p += len(ws)
        letters = sorted({c for _, _, ws in lines for w in ws for c in w})
        pairs = list(combinations(letters, 2))
        for kind, make, n in (('final', final, 3), ('inside', inside, 2)):
            chosen, top = pick(lines, make, pairs, n)
            out['picks'][f'{language} {kind}'] = top
            for k, (x, y) in enumerate(chosen):
                t = common(tokens(lines, make(x, y)))
                lab = f'{language} {kind} {x}/{y}'
                out['natural'][lab] = measure(t, lab)
                print(lab, len(t), flush=True)
                if language == 'Latin' and kind == 'final' and k == 0:
                    if REVIEWED:  # the plant shuffles all tokens, then filters the frames
                        every = tokens(lines, make(x, y))
                        v = shuffled([a[2] for a in every], groups([a[0] for a in every]),
                                     random.Random(f'{lab} plant'))
                        planted = common([(a[0], a[1], b, a[3], a[4]) for a, b in zip(every, v)])
                        out['natural'][lab + ' free'] = measure(planted, lab + ' free')
                    else:
                        out['natural'][lab + ' free'] = measure(t, lab + ' free', free=True)

json.dump(out, open(OUT, 'w'), indent=1, sort_keys=True)
