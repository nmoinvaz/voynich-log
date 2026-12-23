"""Independent first-word and page-resampling checks for labels and rings."""
import argparse
import csv
import io
import math
import os
from pathlib import Path
import re
from bisect import bisect_right
from collections import Counter, defaultdict

OUT = Path(__file__).resolve().parents[1] / 'results' / 't1050'
PAGE = r'f[0-9]+[rv][0-9]?'
GLYPHS = re.compile(r'c[tkpf]h|[cs]h|[a-z]')
TAGGED = re.compile(rf'<({PAGE})>\s.*?\$L=([AB])')
ENTRY = re.compile(rf'<({PAGE})\.(\d+[a-z]?),[@+*=~&]?([LCRP])(\w?)>\s*(.*)')
PREFIX = {'ch', 'sh'}


def read(lines):
    languages = {}
    kinds = {'label': [], 'ring': []}
    totals = Counter()
    middle = []
    for line in lines:
        head = TAGGED.match(line)
        if head:
            languages[head[1]] = head[2]
            continue
        entry = ENTRY.match(line)
        if not entry:
            continue
        page, serial, code, suffix, text = entry.groups()
        lang = languages.get(page, 'none')
        text = re.sub(r'\[([^]]*)\]', lambda m: m[1].split(':', 1)[0], text)
        text = re.sub('<[^>]*>', '', text.replace('<->', '.|.'))
        text = re.sub(r'\{([^}]*)\}', r'\1', text)
        tokens = [t for t in re.split(r'[.,]', text) if t]
        if code != 'P':
            if not suffix:
                continue
            group = 'label' if code == 'L' else 'ring'
            totals[group] += 1
            first = next((t for t in tokens if t != '|'), '')
            if re.fullmatch('[a-z]+', first):
                totals[group+'_readable'] += 1
                word = tuple(GLYPHS.findall(first))
                if len(word) >= 2 and word[0] in PREFIX:
                    kinds[group].append((lang, page, word))
        elif serial.isdigit():
            line_words, gaps = [], set()
            for t in tokens:
                if t == '|':
                    gaps.add(len(line_words))
                elif re.fullmatch('[a-z]+', t):
                    line_words.append(tuple(GLYPHS.findall(t)))
            for i in range(1, len(line_words)-1):
                middle.append((lang, page, line_words[i], i in gaps or i+1 in gaps))
    return kinds, totals, middle


def contrast(groups, mutate=False):
    terms, weight = [], 0
    for n, total, m, pool in groups:
        if n >= 2 and m >= 5:
            if mutate and not terms:
                mutate = False
                continue
            terms.append(total-n*pool/m)
            weight += n
    return math.fsum(terms)/weight if weight else None


def toy(mutate):
    lines = """<f1r> <! $L=B>
<f1r.1,@L0> [cha:shu],shy
<f1r.2,@L0> ?.chok
<f1r.3,+R0> shckh
<f1r.4,@P0> xx.chy<->aaa.bb.oo
<f2v> <! $I=A>
<f2v.1a,=C1> {ch}or
<f2v.2,@L0> sh
<f2v.3,@L0> <->shy""".splitlines()
    groups, totals, middle = read(lines)
    observed = contrast([(2, 6, 5, 5), (3, 0, 6, 6), (1, 9, 8, 1), (3, 9, 0, 0)], mutate)
    tests = {
        'label': groups['label'] == [('B', 'f1r', ('ch', 'a')), ('none', 'f2v', ('sh', 'y'))],
        'ring': groups['ring'] == [('B', 'f1r', ('sh', 'ckh')), ('none', 'f2v', ('ch', 'o', 'r'))],
        'readable': totals['label_readable'] == 3 and totals['label'] == 4,
        'gap': [w[-1] for w in middle] == [True, True, False],
        'one sided': contrast([(2, 3, 0, 0), (0, 0, 6, 6)]) is None,
        'weighted D': observed == .2,
    }
    if not all(tests.values()):
        raise SystemExit('Toy failed: '+str([k for k in tests if not tests[k]]))
    return [('check', 'status')] + [(name, 'pass') for name in tests]


def emit(name, rows, verify):
    buf = io.StringIO()
    csv.writer(buf, lineterminator='\n').writerows(rows)
    data = buf.getvalue().encode()
    target = OUT / (name+'.csv')
    if verify:
        if target.read_bytes() != data:
            raise SystemExit('Replay mismatch in '+name)
    else:
        target.write_bytes(data)


MASK32, MASK64, MASK128 = (2**n - 1 for n in (32, 64, 128))
MULT = 0x2360ED051FC65DA44385DF649FCCF645


def seed_pair(seed):
    """Expand a 64-bit integer using the four-word SeedSequence pool."""
    def fold(x):
        x &= MASK32
        return x ^ (x >> 16)

    factor = 0x43B0D7E5

    def stir(x):
        nonlocal factor
        value = x ^ factor
        factor = (factor * 0x931E8875) & MASK32
        return fold(value * factor)

    pool = [stir((seed >> shift) & MASK32) for shift in range(0, 128, 32)]
    for src in range(4):
        for dst in range(4):
            if dst != src:
                pool[dst] = fold(0xCA01F9DD*pool[dst] - 0x4973F715*stir(pool[src]))
    factor = 0x8B51F9DD
    blocks = []
    for x in pool * 2:
        y = factor ^ x
        factor = (factor * 0x58F38DED) & MASK32
        blocks.append(fold(y * factor))
    return [sum(v << shift for v, shift in zip(words, (64, 96, 0, 32)))
            for words in (blocks[:4], blocks[4:])]


def stream(seed):
    a, b = seed_pair(seed)
    inc = ((b << 1) + 1) & MASK128
    state = ((a + inc) * MULT + inc) & MASK128
    while True:
        state = (state * MULT + inc) & MASK128
        value = (state ^ (state >> 64)) & MASK64
        rot = state >> 122
        yield ((value >> rot) | (value << (64-rot))) & MASK64


def words32(seed):
    for v in stream(seed):
        yield v & MASK32
        yield v >> 32


def index(draws, bound):
    if bound == 1:
        return 0
    while True:
        product = bound*next(draws)
        if product & MASK32 >= (1 << 32) % bound:
            return product >> 32


def samples(n):
    draws = words32(779)
    for _ in range(2000):
        row = [0]*n
        for _ in range(n):
            row[index(draws, n)] += 1
        yield row


def percentile(ordered, q):
    if not ordered:
        return math.nan
    k, f = divmod(q*(len(ordered)-1), 1)
    a = int(k)
    return ordered[a]+f*(ordered[min(a+1, len(ordered)-1)]-ordered[a])


class Corpus:
    def __init__(self, name):
        path = Path(os.environ['DATA'])/'ivtff'/(name+'-n.txt')
        with path.open(encoding='utf-8') as f:
            self.units, self.loci, rows = read(f)
        self.total = Counter()
        self.local = Counter()
        self.choices = defaultdict(list)
        self.control = []
        for lang, page, word, near_gap in rows:
            if lang != 'none':
                self.total[word] += 1
                self.local[page, word] += 1
            self.choices[lang, len(word)].append((page, word))
            if len(word) > 1 and word[0] in PREFIX and not near_gap:
                self.control.append((lang, page, word))
                self.choices[lang, word[0], len(word)].append((page, word))

    def cell(self, lang, page, word):
        n = self.total[word] - self.local[page, word]
        return (lang, word[0], min(len(word), 6), bisect_right((1, 2, 5, 20), n))

    def rest(self, page, word):
        return math.log1p(self.total[word[1:]]-self.local[page, word[1:]])

    def plant(self, kind, arm, copy):
        draws = words32(779000 + (100 if arm == 'lexical' else 0) + copy)
        planted = []
        kept = retries = 0
        for lang, page, word in self.units[kind]:
            prefix = arm == 'prefix'
            key = (lang, len(word)-1) if prefix else (lang, word[0], len(word))
            pool = self.choices[key]
            if not pool:
                kept += 1
            else:
                for _ in range(50):
                    other, candidate = pool[index(draws, len(pool))]
                    if other != page:
                        break
                else:
                    retries += 1
                word = word[:1] + candidate if prefix else candidate
            planted.append((lang, page, word))
        return planted, kept, retries


class Arm:
    def __init__(self, corpus, kind):
        self.c = corpus
        self.kind = kind
        records = corpus.control + corpus.units[kind]
        pages = sorted({page for _, page, _ in records})
        self.number = {p: j for j, p in enumerate(pages)}
        self.weights = [[1]*len(pages)] + list(samples(len(pages)))
        self.pool = defaultdict(list)
        for lang, page, w in corpus.control:
            cell = corpus.cell(lang, page, w)
            self.pool[cell].append((self.number[page], corpus.rest(page, w)))
        self.cache = {}

    def counts(self):
        obs = self.c.units[self.kind]
        groups = Counter(self.c.cell(*x) for x in obs)
        active = [n for key, n in groups.items() if n >= 2 and len(self.pool[key]) >= 5]
        return (len(obs), len(self.c.control), len(self.number), len(active), sum(active))

    def controls(self, key):
        if key not in self.cache:
            bypage = defaultdict(list)
            for page, score in self.pool[key]:
                bypage[page].append(score)
            rows = [(p, len(v), math.fsum(v)) for p, v in bypage.items()]
            profile = []
            for weights in self.weights:
                n = sum(weights[p]*m for p, m, _ in rows)
                profile.append((n, sum(weights[p]*s for p, _, s in rows)))
            self.cache[key] = profile
        return self.cache[key]

    def estimate(self, cases):
        groups = defaultdict(list)
        for lang, page, w in cases:
            key = self.c.cell(lang, page, w)
            if self.pool[key]:
                groups[key].append((self.number[page], self.c.rest(page, w)))
        profiles = [(obs, self.controls(k)) for k, obs in groups.items()]
        values = []
        for j, weights in enumerate(self.weights):
            terms = []
            for obs, ref in profiles:
                m, pool = ref[j]
                if m < 5:
                    continue
                n = total = 0
                for page, s in obs:
                    n += weights[page]
                    total += weights[page]*s
                if n >= 2:
                    terms.append((n, total, m, pool))
            values.append(contrast(terms))
        defined = sorted(x for x in values[1:] if x is not None)
        return values[0], percentile(defined, .025), percentile(defined, .975), len(defined)


TARGET = {
    ('ZL3b', 'label'): (61, 7271, 216, 9, 30, 20, 19, 1),
    ('ZL3b', 'ring'): (12, 7271, 209, 1, 3, 9, 19, 1),
    ('IT2a', 'label'): (59, 7226, 217, 7, 27, 20, 20, 0),
    ('IT2a', 'ring'): (12, 7226, 210, 1, 2, 8, 20, 0),
}
FIELDS = ('units', 'pool', 'pages', 'strata', 'eligible', 'prefix_hit', 'lexical_hit', 'false_prefix')


def controls(verify):
    summary = [('file', 'kind', 'loci', 'readable', *FIELDS, 'gate', 'match')]
    trials = [('file', 'kind', 'plant', 'copy', 'lower', 'upper', 'defined', 'call', 'kept', 'retry_limit')]
    exceptions = [('file', 'kind', 'unit_index', 'page', 'plant', 'candidates', 'off_page')]
    for name in ('ZL3b', 'IT2a'):
        corpus = Corpus(name)
        for kind in ('label', 'ring'):
            arm = Arm(corpus, kind)
            counts = arm.counts()
            for j, (lang, page, word) in enumerate(corpus.units[kind]):
                for plant, key in [('prefix', (lang, len(word)-1)),
                                   ('lexical', (lang, word[0], len(word)))]:
                    pool = corpus.choices[key]
                    if not any(other != page for other, _ in pool):
                        exceptions.append((name, kind, j, page, plant, len(pool), 0))
            hits = Counter()
            for plant in ('prefix', 'lexical'):
                for i in range(20):
                    draw, kept, retries = corpus.plant(kind, plant, i)
                    _, lo, hi, defined = arm.estimate(draw)
                    call = 'prefix' if lo > 0 else 'lexical' if hi >= 0 else 'below'
                    hits[plant, call] += 1
                    trials.append((name, kind, plant, i, f'{lo:.9f}', f'{hi:.9f}', defined, call, kept, retries))
            a, b, c = hits['prefix', 'prefix'], hits['lexical', 'lexical'], hits['lexical', 'prefix']
            outcome = 'pass' if a >= 16 and b >= 16 and c <= 4 else 'untestable'
            actual = (*counts, a, b, c)
            match = int(actual == TARGET[name, kind])
            row = (name, kind, corpus.loci[kind], corpus.loci[kind+'_readable'], *actual, outcome, match)
            summary.append(row)
            print(row, flush=True)
    emit('controls', summary, verify)
    emit('trials', trials, verify)
    emit('candidates', exceptions, verify)


def score(verify):
    with (OUT/'controls.csv').open(newline='') as f:
        rows = list(csv.DictReader(f))
    if [(r['file'], r['kind']) for r in rows] != list(TARGET):
        raise ValueError('Incomplete controls')
    results = [('file', 'kind', 'quantity', 'reference', 'observed', 'tolerance', 'match')]
    labels = [('file', 'D', 'lower', 'upper', 'defined', 'decision')]

    def check(name, kind, key, expected, actual, tol=0):
        passed = abs(expected-actual) <= tol
        results.append((name, kind, key, expected, actual, tol, 'pass' if passed else 'fail'))

    for r in rows:
        name, kind = r['file'], r['kind']
        for field, expected in zip(FIELDS, TARGET[name, kind]):
            check(name, kind, field, expected, int(r[field]))
        check(name, kind, 'testable', int(kind == 'label'), int(r['gate'] == 'pass'))
        if kind != 'label' or r['gate'] != 'pass':
            continue
        c = Corpus(name)
        arm = Arm(c, kind)
        d, lo, hi, n = arm.estimate(c.units[kind])
        reference = (.027, -.654, .766) if name == 'ZL3b' else (-.131, -.841, .535)
        for key, expected, actual in zip(('D', 'lower', 'upper'), reference, (d, lo, hi)):
            check(name, kind, key, expected, actual, .0005)
        call = 'prefix' if lo > 0 else 'below' if hi < 0 else 'lexical'
        labels.append((name, *(f'{v:.9f}' for v in (d, lo, hi)), n, call))
        print(labels[-1])
    emit('labels', labels, verify)
    emit('checks', results, verify)
    if any(row[-1] == 'fail' for row in results):
        raise SystemExit('Refuted. See checks.csv')
    print('Supported')


def main():
    p = argparse.ArgumentParser()
    p.add_argument('step', choices=('toy', 'controls', 'score', 'all'), nargs='?', default='all')
    p.add_argument('--verify', action='store_true')
    p.add_argument('--mutate', action='store_true')
    args = p.parse_args()
    emit('toy', toy(args.mutate), True)
    if args.step in ('controls', 'all'):
        controls(args.verify)
    if args.step in ('score', 'all'):
        score(args.verify)


if __name__ == '__main__':
    main()
