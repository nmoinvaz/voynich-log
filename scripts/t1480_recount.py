"""Independent recount of T405: paragraph-last and first lines against the other lines.
Usage: t1480_recount.py DL OUTDIR [--set key=value ...]
The defaults are the reviewed reading; the blind first pass is this file as of commit b92199d4."""
import argparse, collections, ctypes, html, json, math, os, random, re, unicodedata

DEFAULT = dict(
    braces='keep', gap='split', tilde='join', at_start='yes', para='marks', empty='drop',
    unit='glyph', cap=10, denom='all', pour='all', clean='reviewed', pool='alpha', plant_seed=405,
    cand_last='nonfirst', cand_first='any', stream='own', null_seed=2, draws=500)
GLYPH = re.compile('cth|ckh|cph|cfh|ch|sh|[a-z]')
LIGATURES = {'æ': 'ae', 'œ': 'oe', 'ð': 'd', 'þ': 'th', 'ł': 'l', 'ß': 'ss', 'ø': 'o'}


def low_priority():
    if os.name == 'nt':
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)


def word_unit(word, o):
    return tuple(GLYPH.findall(word)) if o['unit'] == 'glyph' else tuple(word)


def words_of(text, o):
    text = re.sub(r'<!.*?>', '', text)
    text = re.sub(r'\[([^:\]]*)(:[^\]]*)?\]', r'\1', text)
    text = text.replace('<->', '.' if o['gap'] == 'split' else '')
    text = text.replace('<~>', '.' if o['tilde'] == 'split' else '')
    text = re.sub(r'<[^>]*>', '', text)
    text = re.sub(r'\{([^}]*)\}', r'\1' if o['braces'] == 'keep' else '', text)
    return [word_unit(w, o) for w in re.split(r'[.,]', text) if re.fullmatch('[a-z]+', w)]


def read_lines(path, o):
    """P lines of pages with a Currier language, in file order."""
    lang, out = {}, []
    with open(path, encoding='utf-8') as fh:
        for raw in fh:
            head = re.match(r'<(f\d+[rv]\d?)>\s.*\$L=([AB])', raw)
            if head:
                lang[head[1]] = head[2]
                continue
            m = re.match(r'<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)', raw)
            if not m or not lang.get(m[1]):
                continue
            text = m[4]
            words = words_of(text, o)
            if not words and o['empty'] == 'drop':
                continue
            out.append(dict(lang=lang[m[1]], page=m[1], words=words, mark='<%>' in text,
                            start='<%>' in text or (o['at_start'] == 'yes' and m[3] == '@'),
                            end='<$>' in text))
    return out


def paragraphs(lines, o):
    """marks: split at every start and end. strict: only <%> to <$> on one page."""
    out, cur = [], None
    page = None
    for ln in lines:
        if o['para'] == 'marks':
            if ln['start'] or cur is None:
                cur = []
                out.append(cur)
        else:
            if ln['page'] != page:
                cur, page = None, ln['page']
            if ln['mark']:
                cur = []
                out.append(cur)
        if cur is not None:
            cur.append((ln['lang'], ln['words']))
        if ln['end']:
            cur = None
    return [(p[0][0], [w for _, w in p]) for p in out if len(p) >= 3]


def latin_words(path, o):
    with open(path, encoding='utf-8') as fh:
        raw = fh.read()
    words = []
    for seg in re.findall(r"""<seg id=['"]b\.\w+\.\d+\.\d+['"][^>]*>(.*?)</seg>""", raw, flags=re.S):
        words += re.findall(r'[^\W\d_]+', html.unescape(seg).lower())
    if o['clean'] == 'plain':
        return [w for w in words if re.fullmatch('[a-z]+', w)]
    out = []
    for w in words:
        t = ''.join(c for c in unicodedata.normalize('NFD', w) if unicodedata.category(c) != 'Mn')
        t = ''.join(LIGATURES.get(c, c) for c in t.lower())
        t = ''.join(c for c in t if c.isalpha()).replace('w', 'uu').replace('j', 'i').replace('k', 'c')
        if t:
            out.append(t)
    return out


def poured(lines, words):
    it = iter(words)
    return [dict(ln, words=[tuple(next(it)) for _ in ln['words']]) for ln in lines]


def planted(paras, latin, o):
    rng = random.Random(o['plant_seed'])
    if o['pool'] == 'alpha':
        pool = sorted(set(map(tuple, latin[-10000:])))[:300]
    else:
        pool = random.Random(o['plant_seed']).sample(sorted(set(map(tuple, latin[-10000:]))), 300)
    out = []
    for lang, p in paras:
        last = p[-1]
        if len(last) > 2:
            last = [last[0]] + [rng.choice(pool) if rng.random() < 0.30 else w for w in last[1:-1]] + last[-1:]
        out.append((lang, p[:-1] + [last]))
    return out


def binned_js(target, total, o):
    """Length-binned JS in bits between the target word counts and the rest of total."""
    nt, nr = collections.Counter(), collections.Counter()
    for w, c in total.items():
        n = min(len(w), o['cap'])
        t = target.get(w, 0)
        nt[n] += t
        nr[n] += c - t
    terms = collections.defaultdict(list)
    for w, c in total.items():
        n = min(len(w), o['cap'])
        if not nt[n] or not nr[n]:
            continue
        t = target.get(w, 0)
        p, q = t / nt[n], (c - t) / nr[n]
        m = (p + q) / 2
        if p:
            terms[n].append(0.5 * p * math.log2(p / m))
        if q:
            terms[n].append(0.5 * q * math.log2(q / m))
    bins = sorted(terms)
    weight = (sum(total.values()) if o['denom'] == 'all'
              else sum(nt[n] + nr[n] for n in nt if nt[n] and nr[n]))
    return math.fsum(math.fsum(terms[n]) * (nt[n] + nr[n]) for n in bins) / weight


def candidates(n, rule):
    return {'nonfirst': range(1, n), 'nonlast': range(0, n - 1), 'any': range(n)}[rule]


def run_test(paras, which, o, rng):
    inner = [[l[1:-1] for l in p] for _, p in paras]
    total = collections.Counter(w for p in inner for l in p for w in l)
    pick = -1 if which == 'last' else 0
    observed = binned_js(collections.Counter(w for p in inner for w in p[pick]), total, o)
    cands = [candidates(len(p), o['cand_' + which]) for p in inner]
    null = []
    for _ in range(o['draws']):
        target = collections.Counter()
        for p, c in zip(inner, cands):
            target.update(p[c[rng.randrange(len(c))]])
        null.append(binned_js(target, total, o))
    out = dict(observed=observed, draws=len(null))
    if null:
        mean = math.fsum(null) / len(null)
        sd = math.sqrt(math.fsum((x - mean) ** 2 for x in null) / (len(null) - 1))
        hits = sum(x >= observed for x in null)
        out.update(null=mean, sd=sd, hits=hits, p=(hits + 1) / (len(null) + 1),
                   near_ties=sum(abs(x - observed) < 1e-9 for x in null))
    return out


def texts(dl, o):
    zl = read_lines(os.path.join(dl, 'ivtff', 'ZL3b-n.txt'), o)
    it = read_lines(os.path.join(dl, 'ivtff', 'IT2a-n.txt'), o)
    latin = latin_words(os.path.join(dl, 'bible', 'Latin.xml'), o)
    if o['pour'] == 'all':
        lat = paragraphs(poured(zl, latin), o)
    else:
        kept = paragraphs(zl, o)
        stream = iter(latin)
        lat = [(lang, [[tuple(next(stream)) for _ in l] for l in p]) for lang, p in kept]
    out = {'latin': lat, 'planted': planted(lat, latin, o)}
    for name, lines in (('ZL', zl), ('IT', it)):
        for lang in 'AB':
            out[f'{name} {lang}'] = paragraphs([l for l in lines if l['lang'] == lang], o)
    return out


def run(dl, o):
    res = {}
    shared = random.Random(405)
    for i, (name, paras) in enumerate(texts(dl, o).items()):
        res[name] = dict(paragraphs=len(paras), lines=sum(len(p) for _, p in paras))
        for j, which in enumerate(('last', 'first')):
            rng = shared if o['stream'] == 'replay' else random.Random(1000 * o['null_seed'] + 10 * i + j)
            res[name][which] = run_test(paras, which, o, rng)
    return res


def table(res):
    rows = ['| Text | Paragraphs | Last JS | Null | p | First JS | Null | p |', '|---|---:|---:|---:|---:|---:|---:|---:|']
    for name, r in res.items():
        cells = []
        for w in ('last', 'first'):
            x = r[w]
            rest = f"{x['null']:.4f} | {x['p']:.3f}" if x['draws'] else '- | -'
            cells.append(f"{x['observed']:.4f} | {rest}")
        rows.append(f"| {name} | {r['paragraphs']} | {cells[0]} | {cells[1]} |")
    return '\n'.join(rows) + '\n'


def parse_options(pairs):
    o = dict(DEFAULT)
    for kv in pairs:
        k, v = kv.split('=')
        o[k] = type(o[k])(v)
    return o


def main():
    a = argparse.ArgumentParser()
    a.add_argument('dl')
    a.add_argument('out')
    a.add_argument('--set', action='append', default=[])
    args = a.parse_args()
    o = parse_options(args.set)
    low_priority()
    res = run(args.dl, o)
    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, 'recount.json'), 'w', newline='\n') as f:
        json.dump(dict(options=o, results=res), f, indent=1, sort_keys=True)
    with open(os.path.join(args.out, 'recount.md'), 'w', newline='\n') as f:
        f.write(table(res))
    print(table(res))


if __name__ == '__main__':
    main()
