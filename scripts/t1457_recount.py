"""T1457: independent recount of T421a. Usage: t1457_recount.py DL_IVTFF OUTDIR"""
import ctypes, json, math, os, random, re, sys
from collections import Counter

FILES = {'ZL': 'ZL3b-n.txt', 'IT': 'IT2a-n.txt'}
CELLS = {'A+B': ('A', 'B'), 'A': ('A',), 'B': ('B',)}
FEATS = ('pen', 'first', 'len', 'crowd')
GLYPH = re.compile(r'@\d+;|cth|ckh|cph|cfh|ch|sh|.')
ALPHA, MIN_TOK, BOOT, DRAWS = 0.5, 40, 1000, 200


def lower_priority():
    if os.name == 'nt':
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass.argtypes = (ctypes.c_void_p, ctypes.c_uint32)
        k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)
    else:
        os.nice(10)


def words_of(text):
    text = re.sub(r'<!.*?>', '', text)
    text = re.sub(r'<->|<~>', '.', text)
    text = re.sub(r'<[^>]*>', '', text)
    text = re.sub(r'\[([^\]:]*):[^\]]*\]', r'\1', text)
    text = text.replace('{', '').replace('}', '').replace("'", '')
    out = []
    for w in re.split(r'[.,\s]+', text):
        if w and '?' not in w and '*' not in w:
            out.append(tuple(GLYPH.findall(w)))
    return out


def parse(path):
    """Paragraph lines as (page, layout, locus, words)."""
    layout, lines = {}, []
    with open(path, encoding='utf-8', errors='replace') as fh:
        for raw in fh:
            head = re.match(r'<(f\w+)>\s', raw)
            if head:
                lang = re.search(r'\$L=(\w)', raw)
                layout[head[1]] = lang[1] if lang else None
                continue
            loc = re.match(r'<(f\w+)\.(\w+),.(P)\w*(?:;\w)?>\s*(.*)', raw.rstrip('\n'))
            if not loc:
                continue
            words = words_of(loc[4])
            if words:
                lines.append((loc[1], layout.get(loc[1]), loc[2], words))
    return lines


def features(word, n_words):
    stem = word[:-1]
    return (stem[-1] if stem else '#', stem[0] if stem else '#', len(word), n_words)


def finals(lines):
    return [{'page': p, 'lang': l, 'locus': n, 'final': w[-1][-1],
             'f': features(w[-1], len(w)), 'word': ''.join(w[-1])} for p, l, n, w in lines]


class Model:
    def __init__(self, words, vocab, closers):
        self.n = Counter(w['final'] for w in words)
        self.c = Counter((w['final'], i, v) for w in words for i, v in enumerate(w['f']))
        self.vocab, self.closers = vocab, closers

    def ll(self, closer, test, only=None):
        idx = range(4) if only is None else (only,)
        total = 0.0
        for i in idx:
            den = math.log(self.n[closer] + ALPHA * self.vocab[i])
            for w in test:
                total += math.log(self.c[closer, i, w['f'][i]] + ALPHA) - den
        return total / len(test)

    def scores(self, test, only=None):
        return {c: self.ll(c, test, only) for c in self.closers if self.n[c]}

    def winner(self, test, only=None):
        s = self.scores(test, only)
        return max(s, key=s.get)


def percentile(values, q):
    v = sorted(values)
    pos = (len(v) - 1) * q / 100
    lo = int(pos)
    hi = min(lo + 1, len(v) - 1)
    return v[lo] + (v[hi] - v[lo]) * (pos - lo)


def cell(words, name, tag):
    words = [w for w in words if w['lang'] in CELLS[name]]
    tally = Counter(w['final'] for w in words)
    closers = sorted(c for c in tally if c != 'g' and tally[c] >= MIN_TOK)
    vocab = [len({w['f'][i] for w in words}) for i in range(4)]
    g = [w for w in words if w['final'] == 'g']
    model = Model(words, vocab, closers)
    scores = model.scores(g)
    ranked = sorted(scores, key=scores.get, reverse=True)
    out = {'n': len(g), 'closers': {c: tally[c] for c in closers},
           'll': {c: scores[c] for c in ranked}, 'winner': ranked[0],
           'rank_m': ranked.index('m') + 1,
           'per_feature': {f: model.winner(g, i) for i, f in enumerate(FEATS)}}

    pages = {}
    for w in words:
        pages.setdefault(w['page'], []).append(w)
    keys = list(pages)
    rng = random.Random('1457:%s:%s:boot' % (tag, name))
    wins = Counter()
    for _ in range(BOOT):
        sample = [w for k in rng.choices(keys, k=len(keys)) for w in pages[k]]
        test = [w for w in sample if w['final'] == 'g']
        if test:
            wins[Model(sample, vocab, closers).winner(test)] += 1
    out['boot_wins'] = dict(wins.most_common())
    out['support'] = wins[ranked[0]] / BOOT

    n = len(g)
    ids = {c: [i for i, w in enumerate(words) if w['final'] == c] for c in closers}
    others = [c for c in closers if c != 'm']
    sources = [c for c in others if len(ids[c]) > n]  # a smaller closer cannot give n words
    pool = [i for c in others for i in ids[c]]
    ctl = {}
    plant_ll, hits = [], Counter()
    for kind in ('plant', 'other', 'own'):
        rng = random.Random('1457:%s:%s:%s' % (tag, name, kind))
        for _ in range(DRAWS):
            src = 'm' if kind == 'plant' else rng.choice(sources) if kind == 'other' else None
            drawn = set(rng.sample(ids[src] if src else pool, n))
            test = [words[i] for i in sorted(drawn)]
            m = Model([w for i, w in enumerate(words) if i not in drawn], vocab, closers)
            s = m.scores(test)
            best = max(s, key=s.get)
            if kind == 'plant':
                hits['plant'] += best == 'm'
                plant_ll.append(s['m'])
            elif kind == 'other':
                hits['other_m'] += best == 'm'
                hits['other_true'] += best == src
            else:
                hits['own_m'] += best == 'm'
    for k in ('plant', 'other_m', 'other_true', 'own_m'):
        ctl[k] = hits[k] / DRAWS
    ctl['fit_bar'] = percentile(plant_ll, 5)
    rng = random.Random('1457:%s:%s:barse' % (tag, name))
    reps = [percentile(rng.choices(plant_ll, k=DRAWS), 5) for _ in range(1000)]
    mean = sum(reps) / len(reps)
    ctl['fit_bar_se'] = math.sqrt(sum((r - mean) ** 2 for r in reps) / (len(reps) - 1))
    ctl['pass'] = ctl['plant'] >= 0.80 and ctl['other_m'] <= 0.10 and ctl['own_m'] <= 0.20
    out['controls'] = ctl
    return out


def descriptive(lines, words):
    out = {'layout': {}, 'before': {}}
    for lay in 'AB':
        toks = Counter(g for _, l, _, ws in lines if l == lay for w in ws for g in w)
        fin = Counter(w['final'] for w in words if w['lang'] == lay)
        out['layout'][lay] = {'g': toks['g'], 'g_final': fin['g'], 'm': toks['m'], 'm_final': fin['m']}
    ab = [w for w in words if w['lang'] in ('A', 'B')]
    for c in 'gmrysld':
        got = [w['f'][0] for w in ab if w['final'] == c]
        out['before'][c] = {'n': len(got), 'top': [(v, k / len(got)) for v, k in Counter(got).most_common(6)]}
    return out


def main(dl, outdir):
    lower_priority()
    sys.stdout.reconfigure(newline='\n')
    res = {}
    for tag, name in FILES.items():
        lines = parse(os.path.join(dl, name))
        words = finals(lines)
        res[tag] = {'lines': len(lines), 'cells': {c: cell(words, c, tag) for c in CELLS},
                    'descriptive': descriptive(lines, words)}
    os.makedirs(outdir, exist_ok=True)
    with open(os.path.join(outdir, 'recount.json'), 'w', newline='\n') as fh:
        json.dump(res, fh, indent=1)
        fh.write('\n')
    for tag, r in res.items():
        for c, v in r['cells'].items():
            ll = ' '.join('%s %.2f' % kv for kv in list(v['ll'].items())[:4])
            ctl = v['controls']
            print('%s %-3s n=%d [%s] LL_m %.2f win %s (%.2f) feat %s' % (
                tag, c, v['n'], ll, v['ll']['m'], v['winner'], v['support'],
                ' '.join(v['per_feature'].values())))
            print('    plant %.2f bar %.2f (se %.3f) other %.2f (true %.2f) own %.2f pass %s' % (
                ctl['plant'], ctl['fit_bar'], ctl['fit_bar_se'], ctl['other_m'], ctl['other_true'],
                ctl['own_m'], ctl['pass']))
        d = r['descriptive']
        print('  layout', d['layout'])
        for c, v in d['before'].items():
            print('  before %s %d %s' % (c, v['n'], ' '.join('%s %.2f' % t for t in v['top'])))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
