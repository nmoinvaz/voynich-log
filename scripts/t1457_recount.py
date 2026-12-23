"""T1457: independent recount of T421a. Usage: t1457_recount.py DL_IVTFF OUTDIR
Conventions the report leaves unstated follow the reviewed code (results/t1457/unstated.csv).
Each CONV entry can be flipped to measure its effect."""
import ctypes, json, math, os, random, re, sys
from collections import Counter
from fractions import Fraction

FILES = {'ZL': 'ZL3b-n.txt', 'IT': 'IT2a-n.txt'}
CELLS = {'A+B': ('A', 'B'), 'A': ('A',), 'B': ('B',)}
FEATS = ('pen', 'first', 'len', 'crowd')
FINALS = ('g', 'm', 'r', 'y', 's', 'l', 'd')
GLYPH = re.compile(r'@\d+;|cth|ckh|cph|cfh|ch|sh|.')
ALPHA, MIN_TOK, BOOT, DRAWS = Fraction(1, 2), 40, 1000, 200

CONV = dict(
    az_only=True,        # drop a word holding anything but a-z
    tilde_split=False,   # <~> is deleted, joining its two sides
    pen_min=5,           # glyph-before values rarer than this become one category
    first_hash=True,     # first glyph of a one-glyph word is '#'
    len_cap=6,
    crowd_bins=True,     # <=5, 6-7, 8-9, 10+
    min_twice_g=True,    # a candidate also needs twice the layout's g count
    per_layout=True,     # A+B scores each token under its own layout's models
    boot_refit=False,    # bootstrap resamples g's tokens only, models fixed
    pct_interp=False,    # fit bar is the nearest order statistic
)


def lower_priority():
    if os.name == 'nt':
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass.argtypes = (ctypes.c_void_p, ctypes.c_uint32)
        k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)
    else:
        os.nice(10)


def words_of(text, conv):
    text = re.sub(r'\[([^:\]]*)(:[^\]]*)?\]', r'\1', text)
    text = text.replace('<->', '.')
    if conv['tilde_split']:
        text = text.replace('<~>', '.')
    text = re.sub(r'<[^>]*>', '', text)
    text = re.sub(r'\{([^}]*)\}', r'\1', text).replace(',', '.')
    out = []
    for w in text.split('.'):
        if not conv['az_only']:
            w = w.strip().replace("'", '')
            if not w or '?' in w or '*' in w:
                continue
        elif not re.fullmatch('[a-z]+', w):
            continue
        out.append(tuple(GLYPH.findall(w)))
    return out


def parse(path, conv):
    """Paragraph lines of pages with $L A or B as (page, layout, words)."""
    layout, out = {}, []
    with open(path, encoding='utf-8') as fh:
        for raw in fh:
            head = re.match(r'<(f\d+[rv]\d?)>\s.*\$L=([AB])', raw)
            if head:
                layout[head[1]] = head[2]
                continue
            loc = re.match(r'<(f\d+[rv]\d?)\.(\d+),[@+*=~&]?P\w?>\s*(.*)', raw)
            if not loc:
                continue
            words = words_of(loc[3], conv)
            if words and loc[1] in layout:
                out.append((loc[1], layout[loc[1]], words))
    return out


def crowd(n):
    return '<=5' if n <= 5 else '6-7' if n <= 7 else '8-9' if n <= 9 else '10+'


def finals(lines, conv):
    out, seen = [], Counter()
    for page, lang, words in lines:
        w, n = words[-1], len(words)
        stem = len(w) > 1
        out.append({
            'page': page, 'lang': lang, 'key': (page, seen[page], n - 1), 'final': w[-1],
            'f': (w[-2] if stem else '#',
                  w[0] if stem or not conv['first_hash'] else '#',
                  min(len(w), conv['len_cap']) if conv['len_cap'] else len(w),
                  crowd(n) if conv['crowd_bins'] else n)})
        seen[page] += 1
    return out


class Models:
    """Per-closer feature counts over one set of line-final tokens."""

    def __init__(self, tokens, closers, conv):
        ref = Counter(t['f'][0] for t in tokens if t['final'] in closers)
        self.pen_ok = {v for v, k in ref.items() if k >= conv['pen_min']}
        self.n = Counter()
        self.c = Counter()
        for t in tokens:
            if t['final'] in closers:
                self.add(t, 1)
        vals = [{self.values(t)[i] for t in tokens} for i in range(4)]
        vals[0].add('other')
        self.size = [len(v) for v in vals]
        self.cache = {}

    def values(self, t):
        f = t['f']
        return (f[0] if f[0] in self.pen_ok else 'other',) + f[1:]

    def add(self, t, sign):
        x = t['final']
        self.n[x] += sign
        for i, v in enumerate(self.values(t)):
            self.c[x, i, v] += sign
        self.cache = {}

    def parts(self, t, x, only):
        """Integer (numerator, denominator) of each feature probability, alpha 1/2."""
        v = self.values(t)
        for i in (range(4) if only is None else (only,)):
            yield 2 * self.c[x, i, v[i]] + 1, 2 * self.n[x] + self.size[i]

    def ll(self, t, x, only):
        key = (t['f'], x, only)
        if key not in self.cache:
            self.cache[key] = sum(math.log(a / b) for a, b in self.parts(t, x, only))
        return self.cache[key]


def score(test, models, closers, only=None):
    return {x: math.fsum(models[t['lang']].ll(t, x, only) for t in test) / len(test) for x in closers}


def likelihood(test, models, x, only=None):
    num = den = 1
    for t in test:
        for a, b in models[t['lang']].parts(t, x, only):
            num *= a
            den *= b
    return Fraction(num, den)


class Ties:
    closest = math.inf


def best(s, test, models, only=None):
    top = sorted(s, key=lambda x: -s[x])
    if len(top) > 1:
        gap = s[top[0]] - s[top[1]]
        Ties.closest = min(Ties.closest, gap)
        if gap < 1e-9:
            near = [x for x in s if s[top[0]] - s[x] < 1e-9]
            return max(near, key=lambda x: likelihood(test, models, x, only))
    return top[0]


def percentile(values, q, interp):
    v = sorted(values)
    pos = q * (len(v) - 1)
    if not interp:
        return v[int(round(pos))]
    lo = int(pos)
    return v[lo] + (v[min(lo + 1, len(v) - 1)] - v[lo]) * (pos - lo)


def candidates(tokens, conv):
    tally = {}
    for t in tokens:
        tally.setdefault(t['lang'], Counter())[t['final']] += 1
    return {lang: [x for x, k in c.items()
                   if x != 'g' and k >= max(MIN_TOK, 2 * c['g'] if conv['min_twice_g'] else 0)]
            for lang, c in tally.items()}


def cell(tokens, name, tag, conv, draws=True):
    layouts = CELLS[name]
    tokens = [t for t in tokens if t['lang'] in layouts]
    if len(layouts) > 1 and not conv['per_layout']:
        tokens = [dict(t, lang='AB') for t in tokens]
        layouts = ('AB',)
    cands = candidates(tokens, conv)
    models = {l: Models([t for t in tokens if t['lang'] == l], cands[l], conv) for l in layouts}
    common = sorted(set.intersection(*[set(cands[l]) for l in layouts]))
    g = [t for t in tokens if t['final'] == 'g']
    s = score(g, models, common)
    ranked = sorted(s, key=lambda x: -s[x])
    winner = best(s, g, models)
    assert winner == max(common, key=lambda x: likelihood(g, models, x)), 'float and exact winners differ'
    per = {}
    for i, f in enumerate(FEATS):
        per[f] = best(score(g, models, common, i), g, models, i)
        assert likelihood(g, models, per[f], i) == max(likelihood(g, models, x, i) for x in common)
    out = {'n': len(g), 'closers': common, 'll': {x: s[x] for x in ranked}, 'winner': winner,
           'rank_m': ranked.index('m') + 1, 'per_feature': per}
    if not draws:
        return out, models, common, g

    pages = {}
    for t in (tokens if conv['boot_refit'] else g):
        pages.setdefault(t['page'], []).append(t)
    keys = list(pages)
    rng = random.Random('1457:%s:%s:boot' % (tag, name))
    wins = Counter()
    for _ in range(BOOT):
        sample = [t for k in rng.choices(keys, k=len(keys)) for t in pages[k]]
        if conv['boot_refit']:
            refit = {l: Models([t for t in sample if t['lang'] == l], cands[l], conv) for l in layouts}
            test = [t for t in sample if t['final'] == 'g']
        else:
            refit, test = models, sample
        wins[best(score(test, refit, common), test, refit)] += 1
    out['boot_wins'] = dict(sorted(wins.items()))
    out['support'] = wins[winner] / BOOT

    need = Counter(t['lang'] for t in g)
    ref = {l: {x: [t for t in tokens if t['lang'] == l and t['final'] == x] for x in cands[l]}
           for l in layouts}

    def plant(source):
        rest = [(t['lang'], t) for l, k in need.items() for t in rng.sample(source(l), min(k, len(source(l))))]
        test = [t for _, t in rest]
        for t in test:
            models[t['lang']].add(t, -1)
        sc = score(test, models, common)
        who = best(sc, test, models)
        for t in test:
            models[t['lang']].add(t, 1)
        return who, sc

    hits, bars = Counter(), []
    rng = random.Random('1457:%s:%s:plant' % (tag, name))
    for _ in range(DRAWS):
        who, sc = plant(lambda l: ref[l]['m'])
        hits['plant'] += who == 'm'
        bars.append(sc['m'])
    rng = random.Random('1457:%s:%s:other' % (tag, name))
    for _ in range(DRAWS):
        x = rng.choice([c for c in common if c != 'm'])
        who, _ = plant(lambda l: ref[l][x])
        hits['other_m'] += who == 'm'
        hits['other_true'] += who == x
    rng = random.Random('1457:%s:%s:own' % (tag, name))
    for _ in range(DRAWS):
        who, _ = plant(lambda l: [t for c in cands[l] if c != 'm' for t in ref[l][c]])
        hits['own_m'] += who == 'm'
    ctl = {k: hits[k] / DRAWS for k in ('plant', 'other_m', 'other_true', 'own_m')}
    ctl['fit_bar'] = percentile(bars, .05, conv['pct_interp'])
    rng = random.Random('1457:%s:%s:barse' % (tag, name))
    reps = [percentile(rng.choices(bars, k=DRAWS), .05, conv['pct_interp']) for _ in range(1000)]
    mean = math.fsum(reps) / len(reps)
    ctl['fit_bar_se'] = math.sqrt(math.fsum((r - mean) ** 2 for r in reps) / (len(reps) - 1))
    ctl['pass'] = ctl['plant'] >= 0.8 and ctl['other_m'] <= 0.1 and ctl['own_m'] <= 0.2
    out['controls'] = ctl
    sup = out['support']
    if sup >= .8 and winner == 'm':
        out['reading'] = 'variant of m' if s['m'] >= ctl['fit_bar'] else 'm-like but its own form'
    else:
        out['reading'] = 'behaves like %s' % winner if sup >= .8 else 'undecided'
    return out, models, common, g


def align(x, y):
    """(page, line, word) of x -> y's word, on pages with equal line counts and lines with equal word counts."""
    by = ({}, {})
    for lines, d in zip((x, y), by):
        for page, _, words in lines:
            d.setdefault(page, []).append(words)
    out = {}
    for page, a in by[0].items():
        b = by[1].get(page, [])
        if len(a) == len(b):
            for j, (u, v) in enumerate(zip(a, b)):
                if len(u) == len(v):
                    for k, w in enumerate(v):
                        out[page, j, k] = w
    return out


def descriptive(lines, tokens):
    out = {'layout': {}, 'before': {}}
    for lang in 'AB':
        glyph = Counter(g for _, l, ws in lines if l == lang for w in ws for g in w)
        fin = Counter(t['final'] for t in tokens if t['lang'] == lang)
        out['layout'][lang] = {'g': glyph['g'], 'g_final': fin['g'], 'm': glyph['m'],
                               'm_final': fin['m'], 'ratio': fin['g'] / fin['m']}
    for x in FINALS:
        got = Counter(t['f'][0] for t in tokens if t['final'] == x)
        n = sum(got.values())
        out['before'][x] = {'n': n, 'share': {v: k / n for v, k in got.most_common()}}
    return out


def split(lines, models, common, g):
    al = align(lines['ZL'], lines['IT'])
    sub, spots = {}, {}
    for t in g:
        w = al.get(t['key'])
        key = 'none' if w is None else w[-1] if w[-1] in ('m', 'g') else 'other'
        sub.setdefault(key, []).append(t)
        if key in ('m', 'g'):
            spots.setdefault(t['lang'], Counter())['all'] += 1
            spots[t['lang']]['m'] += key == 'm'
    out = {}
    for key, test in sorted(sub.items()):
        s = score(test, models, common)
        out[key] = {'n': len(test), 'll': {x: s[x] for x in sorted(s, key=lambda x: -s[x])}}
    return out, spots


def run(dl, conv=CONV, draws=True):
    res, lines = {}, {}
    for tag, name in FILES.items():
        lines[tag] = parse(os.path.join(dl, name), conv)
        tokens = finals(lines[tag], conv)
        res[tag] = {'lines': len(lines[tag]), 'cells': {}, 'descriptive': descriptive(lines[tag], tokens)}
        for c in CELLS:
            out, models, common, g = cell(tokens, c, tag, conv, draws)
            res[tag]['cells'][c] = out
            if tag == 'ZL' and c == 'A+B':
                keep = models, common, g
    res['split'], res['spots'] = split(lines, *keep)
    return res


def show(res):
    for tag in FILES:
        for c, v in res[tag]['cells'].items():
            ll = ' '.join('%s %.2f' % kv for kv in list(v['ll'].items())[:4])
            print('%s %-3s n=%d [%s] LL_m %.2f rank %d win %s (%.2f) feat %s' % (
                tag, c, v['n'], ll, v['ll']['m'], v['rank_m'], v['winner'], v['support'],
                ' '.join(v['per_feature'].values())))
            k = v['controls']
            print('    plant %.2f bar %.2f (se %.3f) other %.2f (true %.2f) own %.2f pass %s; %s' % (
                k['plant'], k['fit_bar'], k['fit_bar_se'], k['other_m'], k['other_true'], k['own_m'],
                k['pass'], v['reading']))
        d = res[tag]['descriptive']
        for lang, v in d['layout'].items():
            print('  layout %s g %d/%d m %d/%d ratio %.2f' % (
                lang, v['g'], v['g_final'], v['m'], v['m_final'], v['ratio']))
        for x, v in d['before'].items():
            print('  before %s %d %s' % (x, v['n'], ' '.join('%s %.2f' % t for t in list(v['share'].items())[:6])))
    for key, v in res['split'].items():
        print('  split %s %d LL_m %.2f %s' % (key, v['n'], v['ll']['m'],
              ' '.join('%s %.2f' % t for t in list(v['ll'].items())[:3])))
    print('  aligned spots', {l: dict(v) for l, v in res['spots'].items()})


def main(dl, outdir):
    lower_priority()
    sys.stdout.reconfigure(newline='\n')
    res = run(dl)
    res['closest_float_gap'] = Ties.closest
    os.makedirs(outdir, exist_ok=True)
    with open(os.path.join(outdir, 'recount.json'), 'w', newline='\n') as fh:
        json.dump(res, fh, indent=1)
        fh.write('\n')
    show(res)
    print('closest winner margin %.3g' % Ties.closest)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
