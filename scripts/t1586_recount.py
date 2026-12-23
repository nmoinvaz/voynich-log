"""Blind recount of T140. Usage: t1586_recount.py DL OUT"""
import collections, json, math, random, re, sys, unicodedata, zipfile
import xml.etree.ElementTree as ET

N = 200
SEED = 1586


def words(text):
    text = ''.join(c for c in unicodedata.normalize('NFD', text) if not unicodedata.combining(c))
    return re.findall(r'[^\W\d_]+', text.lower())


def psalms(path):
    return [words(e.text or '') for e in ET.parse(path).iter()
            if e.tag == 'seg' and e.get('id', '').startswith('b.PSA.')]


def oshb(path):
    with zipfile.ZipFile(path) as z:
        name = next(n for n in z.namelist() if n.endswith('/Ps.xml'))
        root = ET.fromstring(z.read(name))
    ns = root.tag.split('}')[0] + '}'
    return [words(' '.join(''.join(w.itertext()).replace('/', '') for w in v.findall(ns + 'w')))
            for v in root.iter(ns + 'verse')]


def mi(a, b):
    n = len(a)
    ab = collections.Counter(zip(a, b))
    ca, cb = collections.Counter(a), collections.Counter(b)
    return math.fsum(c / n * math.log2(c * n / (ca[x] * cb[y])) for (x, y), c in ab.items())


def excess(a, b, rng):
    b = list(b)
    real = mi(a, b)
    null = []
    for _ in range(N):
        rng.shuffle(b)
        null.append(mi(a, b))
    m = sum(null) / N
    var = sum((x - m) ** 2 for x in null) / (N - 1)
    return real - m, var / N


def kept(lines, rng):
    within = [(a[-1], b[0]) for l in lines for a, b in zip(l, l[1:])]
    across = [(l[-1][-1], m[0][0]) for l, m in zip(lines, lines[1:])]
    w, vw = excess(*zip(*within), rng)
    x, vx = excess(*zip(*across), rng)
    k = x / w
    return k, math.sqrt(vx / w ** 2 + k ** 2 * vw / w ** 2), len(within), len(across)


def info(lines, end, rng):
    g = [w[end] for l in lines for w in l]
    f = [i == (0 if end == 0 else len(l) - 1) for l in lines for i in range(len(l))]
    p = sum(f) / len(f)
    h = -p * math.log2(p) - (1 - p) * math.log2(1 - p)
    e, v = excess(g, f, rng)
    return e / h, math.sqrt(v) / h


def measure(verses):
    rng = random.Random(SEED)
    lines = [v for v in verses if 3 <= len(v) <= 25]
    flat = [w for l in lines for w in l]
    cuts = [flat[i:i + 8] for i in range(0, len(flat) - 7, 8)]
    r = {'verses_all': len(verses), 'verses': len(lines), 'words': len(flat)}
    r['first'], r['first_se'] = info(lines, 0, rng)
    r['last'], r['last_se'] = info(lines, -1, rng)
    r['kept'], r['kept_se'], r['within_pairs'], r['across_pairs'] = kept(lines, rng)
    r['cut_kept'], r['cut_kept_se'], _, _ = kept(cuts, rng)
    r['cut_lines'] = len(cuts)
    return r


if __name__ == '__main__':
    dl, out = sys.argv[1:]
    res = {'Latin': measure(psalms(dl + '/bible/Latin.xml')),
           'Hebrew': measure(psalms(dl + '/bible/Hebrew.xml')),
           'Hebrew_oshb': measure(oshb(dl + '/oshb/oshb.zip'))}
    with open(out, 'w', newline='\n') as f:
        json.dump(res, f, indent=1, sort_keys=True)
        f.write('\n')
