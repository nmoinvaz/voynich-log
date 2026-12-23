"""Independent recount of T630's lag-2 line openers. usage: t1343_recount.py DL OUT [--draws N]"""
import json, math, random, re, sys
from collections import Counter

LAGS = (1, 2, 3, 4)
TOK = re.compile(r'cth|ckh|cph|cfh|ch|sh|[a-z]')
PAGE = re.compile(r'^<(f[0-9A-Za-z]+)>\s*(.*)$')
LOCUS = re.compile(r'^<(f[0-9A-Za-z]+)\.([^,>]+),[^A-Z]*([A-Z])[^>]*>\s*(.*)$')


def below_normal():
    if sys.platform == 'win32':
        import ctypes
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)


def first_word(text):
    text = re.sub(r'<![^>]*>', '', text)
    text = text.replace('<->', '.').replace('<~>', '.')
    text = re.sub(r'<[^>]*>', '', text)
    text = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', text)
    text = text.replace('{', '').replace('}', '').replace("'", '')
    words = [w for w in re.split(r'[.,\s]+', text) if w]
    return words[0] if words else ''


def load(path):
    """pages: {lang: [(page, section, [paragraph: [opening or None]])]}"""
    pages = {'A': [], 'B': []}
    cur = None
    for raw in open(path, encoding='utf-8'):
        raw = raw.rstrip('\n')
        if raw.startswith('#'):
            continue
        m = PAGE.match(raw)
        if m:
            var = dict(re.findall(r'\$(\w)=(\w+)', m.group(2)))
            cur = None
            if var.get('L') in pages:
                cur = {'name': m.group(1), 'sec': var.get('I', '?'), 'paras': [], 'open': False}
                pages[var['L']].append(cur)
            continue
        m = LOCUS.match(raw)
        if not m or cur is None or m.group(3) != 'P':
            continue
        text = m.group(4)
        if '<%>' in text or not cur['open']:
            cur['paras'].append([])
            cur['open'] = True
        t = TOK.match(first_word(text))
        cur['paras'][-1].append(t.group(0) if t else None)
        if '<$>' in text:
            cur['open'] = False
    return {l: [p for p in v if p['paras']] for l, v in pages.items()}


def pairs(paras, k):
    return [(q[i], q[i + k]) for q in paras for i in range(len(q) - k)
            if q[i] is not None and q[i + k] is not None]


def same(paras, k):
    return sum(a == b for a, b in pairs(paras, k))


def expected(pageparas, k):
    e = 0.0
    for paras in pageparas:
        o = [x for q in paras for x in q if x is not None]
        n = len(o)
        if n > 1:
            e += len(pairs(paras, k)) * sum(c * (c - 1) for c in Counter(o).values()) / (n * (n - 1))
    return e


def quantile(s, p):
    return s[min(len(s) - 1, max(0, int(p * len(s))))]


def stats(vals):
    n = len(vals)
    m = sum(vals) / n
    return m, math.sqrt(sum((v - m) ** 2 for v in vals) / (n - 1))


def shuffle_null(pages, draws, seed):
    rng = random.Random(seed)
    res = {k: [] for k in LAGS}
    bysec = {}
    for _ in range(draws):
        tot = Counter()
        for p in pages:
            o = [x for q in p['paras'] for x in q if x is not None]
            rng.shuffle(o)
            it = iter(o)
            sh = [[None if x is None else next(it) for x in q] for q in p['paras']]
            for k in LAGS:
                c = same(sh, k)
                tot[k] += c
                if k == 2:
                    tot[p['group']] += c
        for k in LAGS:
            res[k].append(tot[k])
        for g in {p['group'] for p in pages}:
            bysec.setdefault(g, []).append(tot[g])
    return res, bysec


def fit(pages):
    model = {}
    for p in pages:
        m = model.setdefault(p['group'], {'next': {}, 'first': [], 'all': []})
        for q in p['paras']:
            if q[0] is not None:
                m['first'].append(q[0])
            m['all'].extend(x for x in q if x is not None)
            for a, b in pairs([q], 1):
                m['next'].setdefault(a, []).append(b)
    return model


def generate(pages, model, rng):
    out = []
    for p in pages:
        m = model[p['group']]
        paras = []
        for q in p['paras']:
            g, prev = [], None
            for i, x in enumerate(q):
                if i == 0:
                    y = rng.choice(m['first'] or m['all'])
                else:
                    y = rng.choice(m['next'].get(prev) or m['all'])
                prev = y
                g.append(None if x is None else y)
            paras.append(g)
        out.append(paras)
    return out


def chain_null(pages, draws, seed):
    rng = random.Random(seed)
    model = fit(pages)
    res = {k: [] for k in LAGS}
    bysec = {g: [] for g in model}
    for _ in range(draws):
        gen = generate(pages, model, rng)
        for k in LAGS:
            res[k].append(same([q for p in gen for q in p], k) / expected(gen, k))
        for g in model:
            sub = [paras for p, paras in zip(pages, gen) if p['group'] == g]
            bysec[g].append(same([q for p in sub for q in p], 2) / expected(sub, 2))
    return res, bysec


def set_groups(pages, minimum):
    n = Counter()
    for p in pages:
        n[p['sec']] += len(pairs(p['paras'], 1))
    for p in pages:
        p['group'] = p['sec'] if n[p['sec']] >= minimum else 'rest'


def summarize(vals):
    s = sorted(vals)
    n = len(s)
    m, sd = stats(vals)
    h = math.sqrt(.95 * .05 / n)
    return {'mean': m, 'sd': sd, 'lo': quantile(s, .025), 'hi': quantile(s, .975), 'p95': quantile(s, .95),
            'se_mean': sd / math.sqrt(n), 'se_p95': (quantile(s, .95 + h) - quantile(s, .95 - h)) / 2}


def run(pages, shuffles=2000, chains=1000, sseed=630, cseed=6301):
    set_groups(pages, 150)
    paras = [q for p in pages for q in p['paras']]
    sh, shsec = shuffle_null(pages, shuffles, sseed)
    ch, chsec = chain_null(pages, chains, cseed)
    out = {'pages': len(pages), 'paragraphs': len(paras), 'lines': sum(map(len, paras)),
           'openings': sum(x is not None for q in paras for x in q),
           'adjacent_page_pairs': sum(len(pairs([[x for q in p['paras'] for x in q]], 1)) for p in pages),
           'lags': {}, 'sections': {}}
    for k in LAGS:
        o, (m, sd) = same(paras, k), stats(sh[k])
        ex = expected([p['paras'] for p in pages], k)
        s = sorted(sh[k])
        c = summarize(ch[k])
        out['lags'][k] = {
            'pairs': len(pairs(paras, k)), 'same': o, 'shuffle_mean_pairs': m, 'exact_e': ex,
            'oe': o / m, 'se_oe': o / m * sd / (m * math.sqrt(shuffles)), 'oe_exact': o / ex,
            'shuffle_lo': quantile(s, .025) / m, 'shuffle_hi': quantile(s, .975) / m,
            'chain': c, 'above': o / m > c['p95'], 'draws_at_or_above': sum(v >= o / m for v in ch[k])}
    for g in sorted(chsec):
        sub = [p for p in pages if p['group'] == g]
        o = same([q for p in sub for q in p['paras']], 2)
        m, _ = stats(shsec[g])
        c = summarize(chsec[g])
        out['sections'][g] = {'pairs1': len(pairs([q for p in sub for q in p['paras']], 1)),
                              'oe': o / m, 'chain_mean': c['mean'], 'chain_p95': c['p95'], 'above': o / m > c['p95']}
    return out


def show(res):
    for lang, r in res.items():
        print(lang, {k: v for k, v in r.items() if k not in ('lags', 'sections')})
        for k, v in r['lags'].items():
            c = v['chain']
            print(f"  lag {k}: pairs {v['pairs']} same {v['same']} O/E {v['oe']:.3f} (exact {v['oe_exact']:.3f}, se {v['se_oe']:.4f}) "
                  f"chain mean {c['mean']:.3f} ({c['lo']:.3f}-{c['hi']:.3f}) p95 {c['p95']:.3f} "
                  f"se {c['se_mean']:.4f}/{c['se_p95']:.4f} above {v['above']}")
        for g, v in r['sections'].items():
            print(f"  sec {g}: O/E {v['oe']:.3f} mean {v['chain_mean']:.3f} p95 {v['chain_p95']:.3f} above {v['above']} pairs1 {v['pairs1']}")


if __name__ == '__main__':
    below_normal()
    dl, outdir = sys.argv[1], sys.argv[2]
    pages = load(dl + '/ZL3b-n.txt')
    res = {l: run(pages[l]) for l in 'AB'}
    with open(outdir + '/blind.json', 'w', newline='\n') as f:
        json.dump(res, f, indent=1, sort_keys=True)
        f.write('\n')
    show(res)
