import sys, re, os, json, random, unicodedata, collections
from itertools import accumulate
from operator import itemgetter
import xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from t1492_load import zl_pages, clean

UNIT = re.compile(r'cth|ckh|cph|cfh|ch|sh|.')

def units_voy(w):
    return UNIT.findall(re.sub(r'[^a-z]', '', w))

def units_lat(w):
    return list(w)

def voynich_pages(path, loci='P', brace='delete', minw=30):
    p, order, lang = zl_pages(path)
    out = {'A': [], 'B': []}
    for pid in order:
        if pid == 'fRos' or lang[pid] not in out:
            continue
        ws = []
        for loc, t in p[pid]:
            if loc[1:2] in loci:
                ws += clean(t, brace)
        ws = [re.sub(r'[^a-z]', '', w) for w in ws]
        ws = [w for w in ws if w]
        if len(ws) >= minw:
            out[lang[pid]].append(ws)
    return out

def latin_norm(s):
    s = unicodedata.normalize('NFD', s.lower())
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'[^a-z ]', ' ', s).split()

def pliny_words(path, books=range(20, 28)):
    root = ET.parse(path).getroot()
    skip = {'note', 'bibl', 'head'}
    def txt(el):
        tag = el.tag.split('}')[-1]
        if tag in skip:
            return ''
        s = el.text or ''
        for c in el:
            s += ' ' + txt(c) + ' ' + (c.tail or '') if c.tag.split('}')[-1] not in skip else (c.tail or '')
        return s
    ws = []
    for el in root.iter():
        if el.tag.split('}')[-1] == 'div' and el.get('subtype') == 'book' and el.get('n') in [str(b) for b in books]:
            ws += latin_norm(txt(el))
    return ws

def bible_words(path):
    root = ET.parse(path).getroot()
    ws = []
    for el in root.iter('seg'):
        ws += latin_norm(el.text or '')
    return ws

def timm_words(path):
    ws = []
    for ln in open(path, encoding='utf-8'):
        if ln.startswith('#') or not ln.strip():
            continue
        ws += re.sub(r'[^a-z ]', '', ln.strip().lower()).split()
    return ws

def cut(words, sizes, minw=30):
    pages = []; i = 0
    for n in sizes:
        pg = words[i:i + n]
        if len(pg) < n:
            if len(pg) >= minw:
                pages.append(pg)
            break
        pages.append(pg); i += n
    return pages

def build_spec(pages, units, spec):
    """spec: dict with counts g,f,l,s,e,w. Features chosen by frequency (ties by name)."""
    cg = collections.Counter(); cf = collections.Counter(); cl = collections.Counter()
    cs = collections.Counter(); ce = collections.Counter(); cw = collections.Counter()
    for pg in pages:
        for w in pg:
            u = units(w)
            if not u: continue
            cg.update(u); cf[u[0]] += 1; cl[u[-1]] += 1
            if len(u) >= 2:
                cs[''.join(u[:2])] += 1; ce[''.join(u[-2:])] += 1
            cw[w] += 1
    top = lambda c, k: [x for x, _ in sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))[:k]]
    feats = [('word', 'length', None)]
    feats += [('glyph', 'glyph ' + g, g) for g in top(cg, spec['g'])]
    feats += [('start', 'starts with ' + g, g) for g in top(cf, spec['f'])]
    feats += [('end', 'ends with ' + g, g) for g in top(cl, spec['l'])]
    feats += [('start', 'start ' + g, g) for g in top(cs, spec['s'])]
    feats += [('end', 'ending -' + g, g) for g in top(ce, spec['e'])]
    feats += [('word', 'word ' + g, g) for g in top(cw, spec['w'])]
    return feats

def vectors(pages, units, feats):
    words = [w for pg in pages for w in pg]
    sizes = [len(pg) for pg in pages]
    U = [units(w) for w in words]
    den_g = [len(u) for u in U]
    vecs = []
    for kind, name, key in feats:
        if name == 'length':
            v = den_g
        elif name.startswith('glyph '):
            v = [u.count(key) for u in U]
        elif name.startswith('starts with'):
            v = [1 if u[0] == key else 0 for u in U]
        elif name.startswith('ends with'):
            v = [1 if u[-1] == key else 0 for u in U]
        elif name.startswith('start '):
            v = [1 if ''.join(u[:2]) == key and len(u) >= 2 else 0 for u in U]
        elif name.startswith('ending -'):
            v = [1 if ''.join(u[-2:]) == key and len(u) >= 2 else 0 for u in U]
        else:
            v = [1 if w == key else 0 for w in words]
        vecs.append(v)
    return sizes, den_g, vecs

def page_sums(seq, bounds):
    acc = [0] + list(accumulate(seq))
    return [acc[b] - acc[a] for a, b in bounds]

def disp_var(sizes_bounds, num_vec, den_vec, tot_ratio):
    ns = page_sums(num_vec, sizes_bounds)
    if den_vec is None:
        ds = [b - a for a, b in sizes_bounds]
    else:
        ds = page_sums(den_vec, sizes_bounds)
    W = sum(ds)
    return sum(d * (n / d - tot_ratio) ** 2 for n, d in zip(ns, ds) if d) / W

def overdisp(pages, units, feats, seeds, nperm):
    """returns observed ratio per feature for each seed, and obs/perm-mean"""
    sizes, den_g, vecs = vectors(pages, units, feats)
    bounds = []; i = 0
    for n in sizes:
        bounds.append((i, i + n)); i += n
    N = i
    obs = []; ratios = []
    for (kind, name, key), v in zip(feats, vecs):
        dv = den_g if name.startswith('glyph ') else None
        tot = sum(v) / (sum(den_g) if dv is not None else N)
        obs.append(disp_var(bounds, v, dv, tot))
    res = []
    for sd in seeds:
        rng = random.Random(sd)
        acc = [0.0] * len(feats)
        for _ in range(nperm):
            idx = list(range(N)); rng.shuffle(idx)
            g = itemgetter(*idx)
            pd = list(g(den_g))
            for j, ((kind, name, key), v) in enumerate(zip(feats, vecs)):
                pv = g(v)
                if name.startswith('glyph '):
                    dv = pd; tot = sum(v) / sum(den_g)
                else:
                    dv = None; tot = sum(v) / N
                acc[j] += disp_var(bounds, pv, dv, tot)
        res.append([o / (a / nperm) if a > 0 else float('nan') for o, a in zip(obs, acc)])
    return res

def quart(xs):
    s = sorted(xs); n = len(s)
    def q(p):
        k = (n - 1) * p; f = int(k); c = min(f + 1, n - 1)
        return s[f] + (s[c] - s[f]) * (k - f)
    return q(.25), q(.5), q(.75)

def stats(feats, od):
    n = len(od)
    gs = lambda g: quart([o for (k, _, _), o in zip(feats, od) if k == g])[1]
    q1, m, q3 = quart(od)
    top = sorted(zip(od, [f[1] for f in feats]), reverse=True)[:5]
    return dict(n=n, median=m, q1=q1, q3=q3, gt2=100 * sum(o > 2 for o in od) / n,
                gt4=100 * sum(o > 4 for o in od) / n,
                glyph=gs('glyph'), start=gs('start'), end=gs('end'), word=gs('word'),
                top=', '.join('%s %.1f' % (nm, o) for o, nm in top))
