"""T1562: independent recount of T387. Usage: t1562_recount.py DL RESEARCH OUT [--draws N] [--set k=v] [--only A,B]
Defaults are the conventions taken from T387's script; --set picks an alternative."""
import ctypes, html, json, os, random, re, statistics, sys, unicodedata
import xml.etree.ElementTree as ET
from array import array
from fractions import Fraction

LAGS = range(1, 15)
BUMP = range(4, 13)
MACER = 'research/2026-11-18-opcheor-paralleles/latin'
OPT = dict(braces='keep', comma='split', tilde='join', pages='ab', unit='glyph', mfinal='long',
           latin='t387', pliny='xml', pour='skip')


def low_priority():
    if os.name == 'nt':
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)


# ---------- Voynich ----------

def units(word):
    if OPT['unit'] == 'glyph':
        return re.findall('cth|ckh|cph|cfh|ch|sh|[a-z]', word)
    return list(word)


def voynich(path):
    """paragraphs as lists of words, lines as (page, words); a word is a tuple of units"""
    lang, paras, lines, cur = {}, [], [], []
    with open(path, encoding='utf-8') as fh:
        for raw in fh:
            head = re.match(r'<(f\w+)>\s+<!(.*)>', raw)
            if head:
                lang[head[1]] = dict(re.findall(r'\$(\w)=(\w)', head[2])).get('L')
                continue
            m = re.match(r'<(f\w+)\.\d+,([@+*=~&]?)P\w?>\s*(.*)', raw)
            if not m:
                continue
            page, mark, text = m.groups()
            if OPT['pages'] == 'ab' and (lang.get(page) not in ('A', 'B') or not re.fullmatch(r'f\d+[rv]\d?', page)):
                continue
            text = re.sub(r'\[([^:\]]*)(?::[^\]]*)?\]', r'\1', text).replace('<->', '.')
            if OPT['tilde'] == 'split':
                text = text.replace('<~>', '.')
            start, stop = '<%>' in text or mark == '@', '<$>' in text
            text = re.sub(r'<[^>]*>', '', text)
            text = re.sub(r'\{[^}]*\}', '', text) if OPT['braces'] == 'delete' else re.sub(r'\{([^}]*)\}', r'\1', text)
            text = text.replace(',', '.' if OPT['comma'] == 'split' else '')
            words = [tuple(units(w)) for w in text.strip().split('.') if re.fullmatch('[a-z]+', w)]
            if not words:
                continue
            last = words[-1]
            if OPT['mfinal'] != 'keep' and last[-1] == 'm' and (len(last) >= 2 or OPT['mfinal'] == 'all'):
                words[-1] = last[:-1] + ('r',)
            if start and cur:
                paras.append(cur)
                cur = []
            cur = cur + words
            lines.append((page, words))
            if stop:
                paras.append(cur)
                cur = []
    if cur:
        paras.append(cur)
    return paras, lines


# ---------- Latin ----------

def latin_word(token):
    text = ''.join(c for c in unicodedata.normalize('NFD', token) if unicodedata.category(c) != 'Mn').lower()
    text = ''.join({'æ': 'ae', 'œ': 'oe', 'ð': 'd', 'þ': 'th', 'ł': 'l', 'ß': 'ss', 'ø': 'o'}.get(c, c) for c in text)
    text = ''.join(c for c in text if c.isalpha())
    if OPT['latin'] == 't387':
        text = text.replace('w', 'uu').replace('j', 'i').replace('k', 'c')
    return text


def latin_words(text):
    return [w for w in (latin_word(t) for t in text.split()) if w]


def regimen(dl):
    with open(os.path.join(dl, 'regimen', 'pages.txt')) as fh:
        names = fh.read().split()
    lines = []
    for name in names:
        with open(os.path.join(dl, 'regimen', name), encoding='latin-1') as fh:
            s = fh.read()
        for block in re.findall(r'<p>(.*?)</p>', s, re.S | re.I):
            words = latin_words(html.unescape(re.sub(r'<[^>]+>', ' ', block)))
            if words:
                lines.append(words)
    return lines


def bible(dl):
    with open(os.path.join(dl, 'bible', 'Latin.xml'), encoding='utf-8') as fh:
        raw = fh.read()
    out = []
    for seg in re.findall(r"""<seg id=['"]b\.\w+\.\d+\.\d+['"][^>]*>(.*?)</seg>""", raw, re.S):
        out += latin_words(' '.join(re.findall(r'[^\W\d_]+', html.unescape(seg).lower())))
    return out


def pliny(dl):
    """(words, label of the part each word came from)"""
    path = os.path.join(dl, 'pliny', 'phi0978.phi001.perseus-lat2.xml')
    if OPT['pliny'] == 'xml':
        with open(path, encoding='utf-8') as fh:
            raw = fh.read()
        raw = re.sub(r'<note.*?</note>', ' ', raw, flags=re.S)
        marks = [(raw.index('<text'), 'front matter')] + [
            (m.start(), 'book %s' % m[1]) for m in re.finditer(r'<div type="textpart" subtype="book" n="(\d+)">', raw)]
        cuts = [(0, 'TEI header')] + marks + [(len(raw), None)]
        words, labels = [], []
        for (a, label), (b, _) in zip(cuts, cuts[1:]):
            part = latin_words(html.unescape(re.sub(r'<[^>]+>', ' ', raw[a:b])))
            words += part
            labels += [label] * len(part)
        return words, labels
    root = ET.parse(path).getroot()
    first, last = (int(x) for x in OPT['pliny'].split('-'))
    out = []

    def walk(el):
        if el.tag.split('}')[-1] not in ('note', 'bibl', 'head'):
            if el.text:
                out.append(el.text)
            for child in el:
                walk(child)
                if child.tail:
                    out.append(child.tail)

    for div in root.iter():
        if div.get('subtype') == 'book' and first <= int(div.get('n')) <= last:
            walk(div)
    words = latin_words(' '.join(out))
    return words, ['books ' + OPT['pliny']] * len(words)


def macer(research):
    with open(os.path.join(research, MACER, 'vers.tsv'), encoding='utf-8') as fh:
        rows = [r.rstrip('\n').split('\t') for r in fh]
    return [w for w in (latin_words(r[-1]) for r in rows[1:]) if w], rows[0]


def pour(words, shapes):
    """paragraph shapes filled in order until a paragraph cannot be filled; 'skip' loses one word after each, as T387 does"""
    out, i = [], 0
    for n in shapes:
        if i + n > len(words):
            break
        out.append(words[i:i + n])
        i += n + (OPT['pour'] == 'skip')
    return out


# ---------- measures ----------

def ending(word, L):
    return tuple(word[-L:])


class Text:
    def __init__(self, paras, L):
        self.words = [w for p in paras for w in p]
        self.pid = [i for i, p in enumerate(paras) for _ in p]
        self.n = len(self.words)
        ids, table = {}, []
        for w in self.words:
            table.append(ids.setdefault(ending(w, L), len(ids)))
        assert len(ids) < 65536
        self.table = table
        ones = int.from_bytes(b'\x01\x00' * self.n, 'little')
        self.low, self.high = ones * 0x7fff, ones * 0x8000
        self.mask = {}
        for k in LAGS:
            a = array('H', (0x8000 if j + k < self.n and self.pid[j] == self.pid[j + k] else 0 for j in range(self.n)))
            self.mask[k] = int.from_bytes(a.tobytes(), 'little')
        self.pairs = {k: self.mask[k].bit_count() for k in LAGS}
        self.expect = {k: Fraction(0) for k in LAGS}
        start = 0
        for p in paras:
            n = len(p)
            if n > 1:
                counts = {}
                for t in table[start:start + n]:
                    counts[t] = counts.get(t, 0) + 1
                same = sum(c * (c - 1) for c in counts.values())
                for k in LAGS:
                    if n > k:
                        self.expect[k] += Fraction((n - k) * same, n * (n - 1))
            start += n

    def count(self, seq):
        x = int.from_bytes(array('H', seq).tobytes(), 'little')
        out = {}
        for k in LAGS:
            d = x ^ (x >> (16 * k))
            nonzero = (((d & self.low) + self.low) | d) & self.mask[k]
            out[k] = self.pairs[k] - nonzero.bit_count()
        return out


def bumps(r):
    return {k: r[k] - (r[k - 2] + r[k + 2]) / 2 for k in BUMP}


def best(r):
    b = bumps(r)
    k = max(b, key=lambda j: (b[j], -j))
    return b[k], k


def score(obs, draws):
    E = {k: statistics.fmean(d[k] for d in draws) for k in LAGS}
    r = {k: obs[k] / E[k] for k in LAGS}
    B, lag = best(r)
    null = [best({k: d[k] / E[k] for k in LAGS})[0] for d in draws]
    mean = statistics.fmean(null)
    return dict(r=r, B=B, lag=lag, z=(B - mean) / statistics.stdev(null),
                zp=(B - mean) / statistics.pstdev(null))


def run_text(name, paras, ndraws, batch=200):
    texts = {L: Text(paras, L) for L in (2, 3)}
    base = texts[2]
    n = base.n
    obs = {L: t.count(t.table) for L, t in texts.items()}
    for L, t in texts.items():
        for k in LAGS:
            brute = sum(1 for j in range(n - k) if t.pid[j] == t.pid[j + k] and t.table[j] == t.table[j + k])
            assert brute == obs[L][k]
    rng = random.Random('t1562:' + name)
    draws = {2: [], 3: []}
    for _ in range(ndraws):
        keys = [p + rng.random() for p in base.pid]
        order = sorted(range(n), key=keys.__getitem__)
        for L, t in texts.items():
            draws[L].append(t.count(map(t.table.__getitem__, order)))
    out = dict(words=n, paragraphs=len(paras), L={})
    for L, t in texts.items():
        r = {k: obs[L][k] / float(t.expect[k]) for k in LAGS}
        B, lag = best(r)
        parts = [score(obs[L], draws[L][i:i + batch]) for i in range(0, ndraws, batch)]
        pooled = score(obs[L], draws[L])
        sd = lambda xs: statistics.stdev(xs) if len(xs) > 1 else 0.0
        out['L'][L] = dict(
            obs=obs[L], expect={k: float(t.expect[k]) for k in LAGS}, r=r, B=B, lag=lag,
            r_se={k: statistics.stdev(d[k] for d in draws[L]) / float(t.expect[k]) / batch ** .5 for k in LAGS},
            r_first=parts[0]['r'], B_se=sd([p['B'] for p in parts]), B_first=parts[0]['B'],
            z=statistics.fmean(p['z'] for p in parts), z_se=sd([p['z'] for p in parts]),
            z_first=parts[0]['z'], z_first_pop=parts[0]['zp'], z_pooled=pooled['z'],
            lags=sorted({p['lag'] for p in parts}), batches=len(parts))
    return out


def line_end(lines, L, rng, ndraws=2000, batch=200):
    """share of consecutive lines whose last words share their ending, over the whole-text line-order shuffle"""
    ends = [ending(w[-1], L) for _, w in lines]
    obs = sum(a == b for a, b in zip(ends, ends[1:]))
    null = []
    s = ends[:]
    for _ in range(ndraws):
        rng.shuffle(s)
        null.append(sum(a == b for a, b in zip(s, s[1:])))
    counts = {}
    for e in ends:
        counts[e] = counts.get(e, 0) + 1
    exact = sum(c * (c - 1) for c in counts.values()) / len(ends)
    parts = [null[i:i + batch] for i in range(0, ndraws, batch)]
    sd = lambda xs: statistics.stdev(xs) if len(xs) > 1 else 0.0
    zs = [(obs - statistics.fmean(p)) / statistics.pstdev(p) for p in parts]
    return dict(lines=len(ends), obs=obs, ratio=obs / exact, ratio_se=sd(null) / exact ** 2 * obs / batch ** .5,
                z=statistics.fmean(zs), z_se=sd(zs), batches=len(parts))


def main(argv):
    low_priority()
    dl, research, out = argv[:3]
    ndraws, only, rest = 2000, None, argv[3:]
    while rest:
        flag, val, rest = rest[0], rest[1], rest[2:]
        if flag == '--draws':
            ndraws = int(val)
        elif flag == '--only':
            only = val.split(',')
        else:
            assert flag == '--set'
            key, v = val.split('=')
            assert key in OPT
            OPT[key] = v
    os.makedirs(out, exist_ok=True)
    zl, zl_lines = voynich(os.path.join(dl, 'ivtff', 'ZL3b-n.txt'))
    it, it_lines = voynich(os.path.join(dl, 'ivtff', 'IT2a-n.txt'))
    shapes = [len(p) for p in zl]
    reg = regimen(dl)
    mac, mac_header = macer(research)
    pli, pli_labels = pliny(dl)
    latin = dict(Regimen=[w for l in reg for w in l], Bible=bible(dl), Pliny=pli,
                 Macer=[w for l in mac for w in l])
    poured = {n: pour([tuple(w) for w in words], shapes) for n, words in latin.items()}
    used = {}
    start = 0
    for i, n in enumerate(shapes[:len(poured['Pliny'])]):
        for label in pli_labels[start:start + n]:
            used[label] = used.get(label, 0) + 1
        start += n + (OPT['pour'] == 'skip')
    res = dict(options=dict(OPT), draws=ndraws, texts={}, line_end={}, pliny_parts=used,
               source_words={k: len(v) for k, v in latin.items()}, macer_header=mac_header,
               regimen_lines=len(reg), macer_lines=len(mac))
    for name, paras in list(poured.items()) + [('ZL', zl), ('IT2a', it)]:
        if only is None or name in only:
            res['texts'][name] = run_text(name, paras, ndraws)
            print(name, res['texts'][name]['words'], flush=True)
    if only is None:
        for name, lines in [('Regimen', [(None, l) for l in reg]), ('Macer', [(None, l) for l in mac]),
                            ('ZL', zl_lines), ('IT2a', it_lines)]:
            for L in (2, 3):
                res['line_end']['%s/%d' % (name, L)] = line_end(lines, L, random.Random('t1562:line:%s:%d' % (name, L)))
    with open(os.path.join(out, 'recount.json'), 'w', newline='\n') as fh:
        json.dump(res, fh, indent=1, sort_keys=True)
        fh.write('\n')
    for name, t in res['texts'].items():
        for L, v in t['L'].items():
            print('%-8s %6d L%d lag %2d B %+.3f z %.2f +-%.2f r1-3 %.2f %.2f %.2f' % (
                name, t['words'], L, v['lag'], v['B'], v['z'], v['z_se'], v['r'][1], v['r'][2], v['r'][3]))
    print('lines', res['regimen_lines'], res['macer_lines'], res['source_words'])
    print('pliny parts', used)
    for k, v in res['line_end'].items():
        print(k, v['lines'], '%.2f %.1f' % (v['ratio'], v['z']))


if __name__ == '__main__':
    main(sys.argv[1:])
