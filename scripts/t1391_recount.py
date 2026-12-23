import re, sys, math, random, itertools, os
import xml.etree.ElementTree as ET
from collections import Counter

DL = os.path.expanduser('~/w994/dl')
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
MULTI = ('cth', 'ckh', 'cph', 'cfh', 'ch', 'sh')

def units(w, apos_unit=False):
    out = []; i = 0
    while i < len(w):
        for m in MULTI:
            if w.startswith(m, i):
                out.append(m); i += len(m); break
        else:
            out.append(w[i]); i += 1
    return out

def load_zl(brace='delete', alt='a', comma='sep', apos='drop', bad='drop', loci='all'):
    pages = []  # (lang, [lines])
    cur = None
    for ln, l in enumerate(open(DL + '/ivtff/ZL3b-n.txt', encoding='utf-8'), 1):
        if l.startswith('#') or not l.startswith('<f'):
            continue
        m = re.match(r'<([^>]*)>\s*(.*)', l.rstrip('\n'))
        if not m: continue
        head, txt = m.groups()
        if ',' not in head:
            lm = re.search(r'\$L=(.)', txt)
            cur = lm.group(1) if lm else None
            continue
        if cur not in ('A', 'B'): continue
        if loci == 'P' and 'P' not in head.split(',')[1]: continue
        txt = txt.replace('<->', '.').replace('<~>', '.')
        txt = re.sub(r'<[^>]*>', '', txt)
        if alt == 'a': txt = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', txt)
        else: txt = re.sub(r'\[[^:\]]*:([^\]]*)\]', r'\1', txt)
        if brace == 'delete': txt = re.sub(r'\{[^}]*\}', '', txt)
        else: txt = re.sub(r'\{([^}]*)\}', r'\1', txt)
        txt = txt.replace(',', '.' if comma == 'sep' else '')
        for w in txt.split('.'):
            w = w.strip()
            if not w: continue
            if bad == 'drop' and ('?' in w or '@' in w): continue
            if apos == 'drop': w = w.replace("'", '')
            pages.append((cur, w, ln))
    return pages

def split(u, mode):
    n = len(u)
    if mode == 'floor': k = n // 2; return tuple(u[:k]), tuple(u[k:])
    if mode == 'ceil': k = (n + 1) // 2; return tuple(u[:k]), tuple(u[k:])
    k = n // 2; return tuple(u[:k]), tuple(u[k + 1:] if n % 2 else u[k:])

def ent(c):
    n = sum(c.values())
    return -sum(v / n * math.log2(v / n) for v in c.values())

def mi_of(pairs):
    n = len(pairs)
    j = Counter(pairs); a = Counter(p[0] for p in pairs); b = Counter(p[1] for p in pairs)
    return sum(v / n * math.log2(v * n / (a[x] * b[y])) for (x, y), v in j.items()), a, b

def ratio(pairs, draws, seed=1391):
    mi, a, b = mi_of(pairs)
    rng = random.Random(seed)
    rights = [p[1] for p in pairs]; lefts = [p[0] for p in pairs]
    sh = []
    for _ in range(draws):
        rng.shuffle(rights)
        sh.append(mi_of(list(zip(lefts, rights)))[0])
    m = sum(sh) / draws
    sd = (sum((x - m) ** 2 for x in sh) / (draws - 1)) ** .5 if draws > 1 else 0
    hmin = min(ent(a), ent(b))
    return dict(n=len(pairs), mi=mi, shuf=m, shuf_se=sd / draws ** .5, hl=ent(a), hr=ent(b),
                ratio=(mi - m) / hmin, ratio_se=sd / draws ** .5 / hmin)

def voy_pairs(pages, lang, split_mode, apos='drop', minu=4):
    out = []
    for lg, w, ln in pages:
        if lg != lang: continue
        u = units(w)
        if len(u) >= minu: out.append(split(u, split_mode))
    return out

def latin_words_bible():
    t = ET.parse(DL + '/bible/Latin.xml').getroot()
    return [w for s in t.iter('seg') for w in re.sub(r'[^a-z ]', ' ', (s.text or '').lower()).split()]

def latin_words_pliny():
    t = ET.parse(DL + '/pliny/phi0978.phi001.perseus-lat2.xml').getroot()
    ns = '{http://www.tei-c.org/ns/1.0}'
    words = []
    for d in t.iter(ns + 'div'):
        if d.get('subtype') == 'book' and d.get('n') and d.get('n').isdigit() and 20 <= int(d.get('n')) <= 27:
            for p in list(d.iter()):
                pass
            def walk(e):
                tag = e.tag.replace(ns, '')
                if tag in ('note', 'bibl', 'head'):
                    return ''
                s = e.text or ''
                for c in e:
                    s += walk(c) + (c.tail or '')
                return s
            words += re.sub(r'[^a-z ]', ' ', walk(d).lower()).split()
    return words

def lat_pairs(words, mode='floor'):
    return [split(list(w), mode) for w in words if len(w) >= 4]

if __name__ == '__main__':
    stage = sys.argv[2]
    if stage == 'controls':
        pg = load_zl()
        pr = voy_pairs(pg, 'A', 'floor')
        c1 = ratio([(a, a) for a, b in pr], 20)   # right copies left
        rng = random.Random(7); rs = [b for a, b in pr]; rng.shuffle(rs)
        c2 = ratio([(a, b) for (a, _), b in zip(pr, rs)], 20)
        with open(OUT + '/controls.txt', 'w') as f:
            f.write('copy control (right = left), A tokens: ratio %.4f (need >= .5)\n' % c1['ratio'])
            f.write('shuffled-right control, A tokens: ratio %.4f (need |r| < .01)\n' % c2['ratio'])
        print(open(OUT + '/controls.txt').read())
    if stage == 'primary':
        pg = load_zl()
        with open(OUT + '/counts_primary.txt', 'w') as f:
            for lang in 'AB':
                r = ratio(voy_pairs(pg, lang, 'floor'), 200)
                f.write('%s %s\n' % (lang, ' '.join('%s=%.6g' % kv for kv in r.items())))
            for name, ws in (('bible', latin_words_bible()), ('pliny20-27', latin_words_pliny())):
                f.write('%s words=%d tokens>=4=%d\n' % (name, len(ws), sum(len(w) >= 4 for w in ws)))
        print(open(OUT + '/counts_primary.txt').read())
