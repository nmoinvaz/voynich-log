"""T1562: independent recount of T387. Usage: t1562_recount.py DL RESEARCH OUT [--draws N] [--set k=v]"""
import ctypes, html, json, os, random, re, statistics, sys, unicodedata
import xml.etree.ElementTree as ET
from array import array
from fractions import Fraction

LAGS = range(1, 15)
BUMP = range(4, 13)
MACER = 'research/2026-11-18-opcheor-paralleles/latin'
OPT = dict(braces='delete', alt='first', comma='split', apostrophe='drop', odd='drop',
           gap='split', unit='char', mfinal='r', short='whole', pliny='20-27', pour='stop')


def low_priority():
    if os.name == 'nt':
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)


# ---------- Voynich ----------

def clean(text):
    text = re.sub(r'<!.*?>', '', text)
    text = re.sub(r'<->|<~>', '.' if OPT['gap'] == 'split' else '', text)
    text = re.sub(r'<[^>]*>', '', text)
    text = re.sub(r'\[([^:\]]*)((?::[^:\]]*)*)\]', r'\1', text)
    if OPT['braces'] == 'delete':
        text = re.sub(r'\{[^}]*\}', '', text)
    else:
        text = text.replace('{', '').replace('}', '')
    text = re.sub(r'@\d+;', '*', text)
    if OPT['apostrophe'] == 'drop':
        text = text.replace("'", '')
    words = [w for w in re.split(r'[.,\s]+' if OPT['comma'] == 'split' else r'[.\s]+',
                                 text.replace(',', '' if OPT['comma'] == 'join' else ',')) if w]
    if OPT['odd'] == 'drop':
        words = [w for w in words if re.fullmatch('[a-z]+', w)]
    return words


def voynich(path):
    """paragraphs as lists of words, lines as (page, words)"""
    paras, lines, cur, page = [], [], [], None
    with open(path, encoding='latin-1') as fh:
        for raw in fh:
            m = re.match(r'<(f\w+)\.[^,>]+,.(.)[^>]*>\s*(.*)', raw.rstrip('\n'))
            if not m or m.group(2) != 'P':
                continue
            pg, _, text = m.groups()
            if pg != page or '<%>' in text:
                if cur:
                    paras.append(cur)
                cur, page = [], pg
            words = clean(text)
            if words:
                if OPT['mfinal'] == 'r' and words[-1].endswith('m'):
                    words[-1] = words[-1][:-1] + 'r'
                cur.extend(words)
                lines.append((pg, words))
            if '<$>' in text:
                if cur:
                    paras.append(cur)
                cur = []
    if cur:
        paras.append(cur)
    return paras, lines


# ---------- Latin ----------

def latin_words(text):
    text = text.lower().replace('æ', 'ae').replace('œ', 'oe')
    text = ''.join(c for c in unicodedata.normalize('NFD', text) if not unicodedata.combining(c))
    return re.findall('[a-z]+', text)


def regimen(dl):
    digits = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ'
    lines = []
    for n in range(1, 105):
        name = (digits[n // 36] if n >= 36 else '') + digits[n % 36]
        with open(os.path.join(dl, 'regimen', '_P%s.HTM' % name), encoding='latin-1') as fh:
            s = fh.read()
        s = s[s.index('<!--UTM:IT0'):s.index('<!--UTM:FT0')]
        for p in re.findall(r'<p[ >].*?</p>|<p>.*?</p>', s, re.S):
            words = latin_words(html.unescape(re.sub(r'<[^>]*>', '', p)))
            if words:
                lines.append(words)
    return lines


def bible(dl):
    root = ET.parse(os.path.join(dl, 'bible', 'Latin.xml')).getroot()
    return [w for seg in root.iter() if seg.tag.endswith('seg') for w in latin_words(''.join(seg.itertext()))]


def pliny(dl):
    root = ET.parse(os.path.join(dl, 'pliny', 'phi0978.phi001.perseus-lat2.xml')).getroot()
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
    return latin_words(' '.join(out))


def macer(research):
    with open(os.path.join(research, MACER, 'corpus.json'), encoding='utf-8') as fh:
        words = [w for v in json.load(fh).values() for w in latin_words(' '.join(v))]
    with open(os.path.join(research, MACER, 'vers.tsv'), encoding='utf-8') as fh:
        rows = [r.rstrip('\n').split('\t') for r in fh]
    return words, rows


def pour(words, shapes):
    out, i = [], 0
    for n in shapes:
        if i + n > len(words):
            if OPT['pour'] == 'partial' and i < len(words):
                out.append(words[i:])
            break
        out.append(words[i:i + n])
        i += n
    return out


# ---------- measures ----------

def units(word):
    if OPT['unit'] == 'glyph':
        return re.findall('cth|ckh|cph|cfh|ch|sh|.', word)
    return list(word)


def ending(word, L):
    u = units(word)
    if OPT['short'] == 'skip' and len(u) < L:
        return None
    return ''.join(u[-L:])


class Text:
    def __init__(self, paras, L):
        self.words = [w for p in paras for w in p]
        self.pid = [i for i, p in enumerate(paras) for _ in p]
        self.n = len(self.words)
        ids, table = {}, []
        for j, w in enumerate(self.words):
            e = ending(w, L)
            table.append(ids.setdefault(e if e is not None else ('skip', j), len(ids)))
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


def line_end(lines, L, rng, ndraws=200):
    """lag-1 share of line-final words with the same ending; lines is a list of (page, words)"""
    ends = [ending(w[-1], L) for _, w in lines]
    obs = sum(a == b and a is not None for a, b in zip(ends, ends[1:]))
    null = []
    s = ends[:]
    for _ in range(ndraws):
        rng.shuffle(s)
        null.append(sum(a == b and a is not None for a, b in zip(s, s[1:])))
    mean, sd = statistics.fmean(null), statistics.stdev(null)
    counts = {}
    for e in ends:
        counts[e] = counts.get(e, 0) + 1
    exact = sum(c * (c - 1) for e, c in counts.items() if e is not None) / len(ends)
    return dict(lines=len(ends), obs=obs, mean=mean, sd=sd, ratio=obs / mean, ratio_exact=obs / exact,
                z=(obs - mean) / sd)


def main(argv):
    low_priority()
    dl, research, out = argv[:3]
    ndraws, rest = 2000, argv[3:]
    while rest:
        flag, val, rest = rest[0], rest[1], rest[2:]
        if flag == '--draws':
            ndraws = int(val)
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
    mac_words, mac_rows = macer(research)
    mac_lines = [latin_words(r[-1]) for r in mac_rows[1:]]
    latin = dict(Regimen=[w for l in reg for w in l], Bible=bible(dl), Pliny=pliny(dl), Macer=mac_words)
    res = dict(options=dict(OPT), draws=ndraws, texts={}, line_end={},
               source_words={k: len(v) for k, v in latin.items()},
               macer_header=mac_rows[0], regimen_lines=len(reg), macer_lines=len(mac_lines))
    for name, paras in [(n, pour(w, shapes)) for n, w in latin.items()] + [('ZL', zl), ('IT2a', it)]:
        res['texts'][name] = run_text(name, paras, ndraws)
        print(name, res['texts'][name]['words'], flush=True)
    for name, lines in [('Regimen', [(None, l) for l in reg]), ('Macer', [(None, l) for l in mac_lines if l]),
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
    for k, v in res['line_end'].items():
        print(k, v['lines'], '%.2f %.1f' % (v['ratio'], v['z']))


if __name__ == '__main__':
    main(sys.argv[1:])
