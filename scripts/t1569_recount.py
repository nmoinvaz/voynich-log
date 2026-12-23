"""T1569 recount of the T099/T100 near-variant and bunching values under the reviewed code's
conventions, written without importing it. Writes values.csv and checks.csv into OUTDIR.
Usage: t1569_recount.py OUTDIR
"""
import collections, csv, html, json, math, os, random, re, statistics, sys, unicodedata

DL = os.path.expanduser('~/Source/voynich-log/dl')
RESEARCH = os.path.expanduser('~/Source/voynich-research')
GLYPH = re.compile(r'cth|ckh|cph|cfh|ch|sh|[a-z]')
LANGS = ('Latin', 'Italian', 'German', 'Finnish', 'Vietnamese')
CHANT = ('Chant, word', 'Chant, syllable', 'Chant, neume')
NEAR_DRAWS, BURST_DRAWS, WIDE = 5, 10, 200
csv.field_size_limit(10**9)


def chant_rows():
    rows = []
    for r in csv.DictReader(open(DL + '/cantus/csv/chant.csv', encoding='utf-8')):
        if not r['volpiano']:
            continue
        m = re.match(r'(\d+)([rv]?)', r['folio'] or '')
        try:
            seq = float(r['sequence'])
        except ValueError:
            seq = 1e9
        rows.append(((r['source_id'], (int(m[1]), m[2]) if m else (10**9, ''), seq), r['volpiano']))
    rows.sort(key=lambda x: x[0])
    return [v for _, v in rows]


def sample(rows):
    pool = list(rows)
    random.Random(1).shuffle(pool)
    out, words = [], 0
    for v in pool:
        k = len(re.findall(r'-{3,}', v))
        if k >= 8:
            out.append(v)
            words += k
            if words >= 30000:
                return out
    raise ValueError('pool too small')


def melody(v):
    """Words of a Volpiano string, each a list of syllables, each a list of neumes."""
    v = re.sub('^1', '', v).replace('77', '|').replace('7', '|')
    v = re.sub('[3456]', '|', v)
    v = re.sub('[iIwxyzWXYZ0128]', '', v)
    words = []
    for chunk in v.split('|'):
        word, syl, neume = [], [], ''
        for tok in re.findall(r'[9a-sA-S]+|-+', chunk) + ['---']:
            if tok[0] != '-':
                neume += tok.lower()  # other characters do not split a neume
                continue
            if neume:
                syl.append(neume)
                neume = ''
            if len(tok) >= 2 and syl:
                word.append(syl)
                syl = []
            if len(tok) >= 3 and word:
                words.append(word)
                word = []
    return words


def chant_pages(sampled):
    out = {name: [] for name in CHANT}
    for v in sampled:
        words = melody(v)
        units = {'Chant, word': [tuple(''.join(n for s in w for n in s)) for w in words],
                 'Chant, syllable': [tuple(''.join(s)) for w in words for s in w],
                 'Chant, neume': [tuple(n) for w in words for s in w for n in s]}
        for name, u in units.items():
            if u:
                out[name].append(u)
    return out


def voynich(braces, unit):
    lang, pages = {}, {'A': {}, 'B': {}}
    for raw in open(RESEARCH + '/voynich_20261028/data/ZL3b-n.txt', encoding='utf-8'):
        h = re.match(r'<(f\d+[rv]\d?)>\s.*\$L=([AB])', raw)
        if h:
            lang[h[1]] = h[2]
            continue
        m = re.match(r'<(f\d+[rv]\d?)\.\d+,[@+*=~&]?P\w?>\s*(.*)', raw)
        if not m or m[1] not in lang:
            continue
        t = re.sub(r'\[([^:\]]*)(:[^\]]*)?\]', r'\1', m[2]).replace('<->', '.')
        t = re.sub(r'<[^>]*>', '', t)
        if braces == 'deleted':
            t = re.sub(r'\{[^}]*\}', '', t)
        else:
            t = re.sub(r'\{([^}]*)\}', r'\1', t)
        words = [unit(w) for w in t.replace(',', '.').split('.') if re.fullmatch('[a-z]+', w)]
        if words:
            pages[lang[m[1]]].setdefault(m[1], []).extend(words)
    return {k: list(v.values()) for k, v in pages.items()}


def cut(units, size):
    return [units[i:i + size] for i in range(0, len(units), size)]


def glyphs(w):
    return tuple(GLYPH.findall(w))


def timm(unit):
    lines = open(RESEARCH + '/voynich_phase6/data/timm_generated_text.txt')
    return [unit(''.join(GLYPH.findall(w))) for l in lines if not l.startswith('#') for w in l.split()]


def bible(name):
    raw = open(f'{DL}/bible/{name}.xml', encoding='utf-8').read()
    words = []
    for seg in re.findall(r'<seg(?:\s[^>]*)?>(.*?)</seg>', raw, flags=re.S):
        text = unicodedata.normalize('NFC', html.unescape(seg).lower())
        kept = ''.join(c if unicodedata.category(c)[0] in 'LM' else ' ' for c in text)
        words += kept.split()
        if len(words) >= 30000:
            return [tuple(w) for w in words[:30000]]
    raise ValueError(name)


def neighbours(types):
    buckets = collections.defaultdict(list)
    for t in types:
        for key in {t} | {t[:i] + t[i + 1:] for i in range(len(t))}:
            buckets[key].append(t)

    def one(a, b):
        if len(a) == len(b):
            return sum(x != y for x, y in zip(a, b)) == 1
        if len(a) > len(b):
            a, b = b, a
        return len(b) - len(a) == 1 and any(b[:i] + b[i + 1:] == a for i in range(len(b)))
    nb = collections.defaultdict(set)
    for group in buckets.values():
        for i, a in enumerate(group):
            for b in group[i + 1:]:
                if one(a, b):
                    nb[a].add(b)
                    nb[b].add(a)
    return nb


def near_share(pages, nb):
    hit = tot = 0
    for p in pages:
        tot += len(p)
        for i in range(1, len(p)):
            s = nb.get(p[i])
            if s and not s.isdisjoint(p[max(0, i - 10):i]):
                hit += 1
    return hit / tot


def burst_share(pages, mid):
    hit = tot = 0
    for p in pages:
        tot += sum(w in mid for w in p)
        for i in range(0, len(p), 8):
            block = [w for w in p[i:i + 8] if w in mid]
            hit += len(block) - len(set(block))
    return hit / tot


def shuffled(pages, seed):
    rng = random.Random(seed)
    return [rng.sample(p, len(p)) for p in pages]


def measure(pages, wide=True):
    counts = collections.Counter(w for p in pages for w in p)
    nb = neighbours(list(counts))
    mid = {w for w, c in counts.items() if 5 <= c <= 99}
    real_n, real_b = near_share(pages, nb), burst_share(pages, mid)
    draws = [shuffled(pages, s) for s in range(BURST_DRAWS)]
    sn = [near_share(d, nb) for d in draws[:NEAR_DRAWS]]
    sb = [burst_share(d, mid) for d in draws]
    out = {'units': sum(map(len, pages)), 'near_real': 100 * real_n,
           'excess': 100 * (real_n - sum(sn) / NEAR_DRAWS),
           'ratio': real_b / (sum(sb) / BURST_DRAWS)}
    if wide:
        # seeds 1000 up: an estimate of the value and its draw spread apart from the code's seeds
        wn, wb = [], []
        for s in range(1000, 1000 + WIDE):
            d = shuffled(pages, s)
            wn.append(near_share(d, nb))
            wb.append(burst_share(d, mid))
        mb = statistics.mean(wb)
        out.update(excess_wide=100 * (real_n - statistics.mean(wn)), excess_sd=100 * statistics.stdev(wn),
                   ratio_wide=real_b / mb, ratio_sd=statistics.stdev(wb) * real_b / mb / mb)
    return out


def texts(braces, sampled):
    v = voynich(braces, glyphs)
    out = {'Voynich A': v['A'], 'Voynich B': v['B'], 'Timm generator': cut(timm(glyphs), 240)}
    out.update({n: cut(bible(n), 240) for n in LANGS})
    out.update(chant_pages(sampled))
    return out


TARGET = {  # units, near-variant excess (points), bunching ratio
    'Voynich A': (11232, 2.8, 1.19), 'Voynich B': (23039, 3.1, 1.64),
    'Timm generator': (10832, 4.1, 1.28), 'Latin': (30000, 0.0, 0.75), 'Italian': (30000, 0.5, 0.89),
    'German': (30000, 0.3, 0.81), 'Finnish': (30000, 0.5, 0.98), 'Vietnamese': (30000, 0.1, 0.87),
    'Chant, word': (27778, 0.2, 0.85), 'Chant, syllable': (64531, -0.7, 0.60),
    'Chant, neume': (72340, -0.6, 0.75)}


def main(out):
    sampled = sample(chant_rows())
    values = {}
    for braces in ('deleted', 'kept'):
        for name, pages in texts(braces, sampled).items():
            if braces == 'kept' and not name.startswith('Voynich'):
                continue
            values[name, braces] = measure(pages)
            print(name, braces, {k: round(v, 4) for k, v in values[name, braces].items()}, flush=True)
    checks = []

    def add(name, target, own, tol, deciding, ok):
        checks.append([name, target, own, tol, 'yes' if deciding else 'no', 'pass' if ok else 'fail'])

    def exact(name, target, own, deciding=True):
        add(name, target, own, 'exact', deciding, target == own)

    def drawn(name, target, own, sd, draws, half, deciding=True):
        tol = 4 * math.sqrt(2 * sd**2 / draws) + half
        add(name, target, f'{own:.4f}', f'{tol:.4f}', deciding, abs(target - own) <= tol)

    exact('chant sample: chants', 1659, len(sampled))
    for name, (units, excess, ratio) in TARGET.items():
        x = values[name, 'deleted']
        exact(f'{name}: units', units, x['units'])
        drawn(f'{name}: near-variant excess', excess, x['excess'], x['excess_sd'], NEAR_DRAWS, 0.05)
        drawn(f'{name}: bunching', ratio, x['ratio'], x['ratio_sd'], BURST_DRAWS, 0.005)
    for name in ('Voynich A', 'Voynich B'):
        x = values[name, 'kept']
        units, excess, ratio = TARGET[name]
        exact(f'{name}: units, committed loader', units, x['units'], False)
        drawn(f'{name}: near-variant excess, committed loader', excess, x['excess'], x['excess_sd'],
              NEAR_DRAWS, 0.05, False)
        drawn(f'{name}: bunching, committed loader', ratio, x['ratio'], x['ratio_sd'],
              BURST_DRAWS, 0.005, False)
    d = {n: values[n, 'deleted'] for n in TARGET}
    for label, key, fmt, rows in (
            ('F096 languages excess low', 'excess', '{:.1f}', min), ('F096 languages excess high', 'excess', '{:.1f}', max),
            ('F097 languages bunching low', 'ratio', '{:.2f}', min), ('F097 languages bunching high', 'ratio', '{:.2f}', max)):
        target = {'F096 languages excess low': 0.0, 'F096 languages excess high': 0.5,
                  'F097 languages bunching low': 0.75, 'F097 languages bunching high': 0.98}[label]
        own = float(fmt.format(rows(d[n][key] for n in LANGS))) + 0.0
        exact(label, target, own, False)
    # F096 sets +2.8% against T054's +2.4% and names page assembly as the cause
    s = voynich('deleted', str)['A']
    real = near_share(s, nb := neighbours(list({w for p in s for w in p})))
    ex = 100 * (real - sum(near_share(shuffled(s, i), nb) for i in range(5)) / 5)
    exact('T054 Voynich A excess, EVA letters as units, same pages', 2.4, round(ex, 1), False)
    for coding in ('excess', 'excess_wide'):
        hi = max(d[n][coding] for n in CHANT)
        exact(f'T099 call, {coding}: every chant coding <= +0.5 (language-like)', True, round(hi, 1) <= 0.5,
              coding == 'excess')
    for coding in ('ratio', 'ratio_wide'):
        hi = max(d[n][coding] for n in CHANT)
        exact(f'T100 call, {coding}: every chant coding <= 1.12 (not bunched)', True, round(hi, 2) <= 1.12,
              coding == 'ratio')
    with open(out + '/values.csv', 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        keys = list(next(iter(values.values())))
        w.writerow(['text', 'braces'] + keys)
        for (name, braces), x in values.items():
            w.writerow([name, braces] + [x[k] if k == 'units' else f'{x[k]:.5f}' for k in keys])
    with open(out + '/checks.csv', 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['name', 'T099', 'recount', 'tolerance', 'deciding', 'pass'])
        w.writerows(checks)
    dec = [c for c in checks if c[4] == 'yes']
    print('deciding', sum(c[5] == 'pass' for c in dec), 'of', len(dec))
    print('failed', [c for c in checks if c[5] == 'fail'])


if __name__ == '__main__':
    main(sys.argv[1])
