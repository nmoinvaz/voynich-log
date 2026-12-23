"""Independent recount of T405: paragraph-last and first lines against the other lines."""
import argparse, collections, ctypes, json, math, os, random, re, xml.etree.ElementTree as ET

BLIND = dict(braces='delete', gap='split', latin_seed=0, plant_seed=1, null_seed=2, draws=500,
             cand_last='nonfirst', cand_first='any')


def low_priority():
    if os.name == 'nt':
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)


def words_of(text, o):
    text = re.sub(r'<!.*?>', '', text)
    text = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', text)
    text = re.sub(r'\{[^}]*\}', '' if o['braces'] == 'delete' else lambda m: m.group(0)[1:-1], text)
    text = text.replace('<->', '.' if o['gap'] == 'split' else '').replace('<~>', '.' if o['gap'] == 'split' else '')
    text = re.sub(r'<[^>]*>', '', text)
    return [w for w in re.split(r'[.,\s]+', text) if re.fullmatch('[a-z]+', w)]


def paragraphs(path, o):
    """Paragraphs as (language, [(locus, words)]) in file order."""
    out, cur, lang = [], None, {}
    with open(path, encoding='utf-8', errors='replace') as fh:
        for raw in fh:
            head = re.match(r'<(f[^.>,]+)>\s*(.*)', raw)
            if head:
                cur = None
                m = re.search(r'\$L=(\w)', head.group(2))
                lang[head.group(1)] = m.group(1) if m else None
                continue
            m = re.match(r'<(f\d+[rv]\d?)\.(\w+),(.)(.)(.)[^>]*>\s*(.*)', raw)
            if not m or m.group(4) != 'P':
                continue
            page, num, text = m.group(1), m.group(2), m.group(6).rstrip()
            if '<%>' in text:
                cur = []
                out.append((lang.get(page), cur))
            if cur is not None:
                cur.append((f'{page}.{num}', words_of(text, o)))
            if '<$>' in text:
                cur = None
    return out


def eligible(paras):
    return [(l, p) for l, p in paras if l in ('A', 'B') and len(p) >= 3]


def inner(words):
    return words[1:-1]


def latin_words(path):
    words = []
    for seg in ET.parse(path).iter():
        if seg.tag.endswith('seg') and seg.get('type') == 'verse' and seg.text:
            words += re.findall('[a-z]+', seg.text.lower())
    return words


def poured(paras, words):
    out, i = [], 0
    for lang, p in paras:
        lines = []
        for locus, w in p:
            lines.append((locus, words[i:i + len(w)]))
            i += len(w)
        out.append((lang, lines))
    return out


def planted(paras, vocabulary, seed):
    rng = random.Random(seed)
    pool = rng.sample(sorted(vocabulary), 300)
    out = []
    for lang, p in paras:
        locus, w = p[-1]
        new = list(w)
        for i in range(1, len(w) - 1):
            if rng.random() < 0.3:
                new[i] = pool[rng.randrange(300)]
        out.append((lang, p[:-1] + [(locus, new)]))
    return out


def binned_js(target, total):
    """Length-binned JS in bits between target word counts and the rest of total."""
    nt, nr = collections.Counter(), collections.Counter()
    for w, c in total.items():
        t = target.get(w, 0)
        nt[len(w)] += t
        nr[len(w)] += c - t
    terms = collections.defaultdict(list)
    for w, c in total.items():
        n = len(w)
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
    weight = sum(nt[n] + nr[n] for n in bins)
    return math.fsum(math.fsum(terms[n]) * (nt[n] + nr[n]) for n in bins) / weight


def candidates(n, rule):
    return {'nonfirst': range(1, n), 'nonlast': range(0, n - 1), 'any': range(n),
            'middle': range(1, n - 1)}[rule]


def run_test(paras, which, o, rng):
    lines = [[inner(w) for _, w in p] for _, p in paras]
    total = collections.Counter(w for p in lines for l in p for w in l)
    pick = -1 if which == 'last' else 0
    observed = binned_js(collections.Counter(w for p in lines for w in p[pick]), total)
    cands = [candidates(len(p), o['cand_' + which]) for p in lines]
    null = []
    for _ in range(o['draws']):
        target = collections.Counter()
        for p, c in zip(lines, cands):
            target.update(p[c[rng.randrange(len(c))]])
        null.append(binned_js(target, total))
    mean = math.fsum(null) / len(null)
    sd = math.sqrt(math.fsum((x - mean) ** 2 for x in null) / (len(null) - 1))
    hits = sum(x >= observed for x in null)
    return dict(observed=observed, null=mean, sd=sd, hits=hits, draws=len(null),
                p=(hits + 1) / (len(null) + 1))


def texts(dl, o):
    zl = eligible(paragraphs(os.path.join(dl, 'ivtff', 'ZL3b-n.txt'), o))
    it = eligible(paragraphs(os.path.join(dl, 'ivtff', 'IT2a-n.txt'), o))
    latin = latin_words(os.path.join(dl, 'bible', 'Latin.xml'))
    lat = poured(zl, latin)
    out = {'latin': lat, 'planted': planted(lat, set(latin), o['plant_seed'])}
    for name, paras in (('ZL', zl), ('IT', it)):
        for lang in 'AB':
            out[f'{name} {lang}'] = [x for x in paras if x[0] == lang]
    return out


def run(dl, o):
    res = {}
    for i, (name, paras) in enumerate(texts(dl, o).items()):
        res[name] = dict(paragraphs=len(paras), lines=sum(len(p) for _, p in paras))
        for j, which in enumerate(('last', 'first')):
            res[name][which] = run_test(paras, which, o, random.Random(1000 * o['null_seed'] + 10 * i + j))
    return res


def table(res):
    rows = ['| Text | Paragraphs | Last JS | Null | p | First JS | Null | p |', '|---|---:|---:|---:|---:|---:|---:|---:|']
    for name, r in res.items():
        cells = [f"{r[w]['observed']:.4f} | {r[w]['null']:.4f} | {r[w]['p']:.3f}" for w in ('last', 'first')]
        rows.append(f"| {name} | {r['paragraphs']} | {cells[0]} | {cells[1]} |")
    return '\n'.join(rows) + '\n'


def main():
    a = argparse.ArgumentParser()
    a.add_argument('dl')
    a.add_argument('out')
    a.add_argument('--set', action='append', default=[])
    args = a.parse_args()
    o = dict(BLIND)
    for kv in args.set:
        k, v = kv.split('=')
        o[k] = type(o[k])(v)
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
