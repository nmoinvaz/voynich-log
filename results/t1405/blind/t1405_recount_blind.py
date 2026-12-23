"""T1405: independent recount of T156 (detachable line-first glyph). Standard library only.
usage: python3 -I -B t1405_recount.py ZL3b-n.txt OUTDIR [option=value ...]
"""
import re, sys, json, math, os
from fractions import Fraction
from collections import Counter

OPT = dict(alt='first', brace='keep', apos='drop', at='dropword', one='keep', gap='split',
           comma='split', cmp='same', pages='all', topn=4, vocab='all')
for a in sys.argv[3:]:
    k, v = a.split('=')
    OPT[k] = int(v) if v.isdigit() else v

TAG = re.compile(r'<[^>]*>')
LOC = re.compile(r'^<(f[0-9]+[rv][0-9]*)\.([0-9]+)[^,>]*,([@+*=&/~;-])(P[^>]*|[A-Z][^>]*)>\s*(.*)$')
HDR = re.compile(r'^<(f[0-9]+[rv][0-9]*)>\s+<!(.*)>')
GL = re.compile(r'cth|ckh|cph|cfh|ch|sh|.')


def clean(raw):
    s = raw
    gapmark = '\x00'
    s = s.replace('<->', gapmark if OPT['gap'] == 'split' else '').replace('<~>', gapmark if OPT['gap'] == 'split' else '')
    s = TAG.sub('', s) if False else s
    # drop <...> tags except the gap marks already replaced
    s = re.sub(r'<[^>]*>', '', s)
    if OPT['alt'] == 'first':
        s = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', s)
    else:
        s = re.sub(r'\[[^:\]]*:([^\]]*)\]', r'\1', s)
    if OPT['brace'] == 'keep':
        s = re.sub(r'\{([^}]*)\}', r'\1', s)
    else:
        s = re.sub(r'\{[^}]*\}', '', s)
    seps = '.' + (',' if OPT['comma'] == 'split' else '') + gapmark + ' '
    if OPT['comma'] != 'split':
        s = s.replace(',', '')
    words = re.split('[' + re.escape(seps) + ']+', s)
    out = []
    for w in words:
        if not w:
            continue
        if OPT['apos'] == 'drop':
            w = w.replace("'", '')
        if '@' in w and OPT['at'] == 'dropword':
            continue
        if not re.fullmatch('[a-z]+', w):
            continue
        out.append(w)
    return out


def load(path):
    pages = {}
    cur = None
    lang = None
    paras = {'A': [], 'B': []}
    para = None
    for line in open(path, encoding='latin-1'):
        line = line.rstrip('\n')
        if line.startswith('#') or not line.strip():
            continue
        m = HDR.match(line)
        if m:
            cur = m.group(1)
            mm = re.search(r'\$L=(.)', m.group(2))
            lang = mm.group(1) if mm else None
            para = None
            continue
        m = LOC.match(line)
        if not m:
            continue
        pg, ln, kind, typ, text = m.groups()
        if not typ.startswith('P'):
            para = None
            continue
        if lang not in ('A', 'B'):
            continue
        start = ('<%>' in text) or kind == '*' or para is None
        if OPT.get('at_start') == 'yes' and '@' in kind:
            start = True
        words = clean(text)
        if start:
            para = []
            paras[lang].append(para)
        para.append(words)
    return paras


def glyphs(w):
    return GL.findall(w)


def fisher_greater(a, n1, b, n2):
    """P(X >= a), X hypergeometric: n1 draws, K = a+b successes, N = n1+n2."""
    K = a + b
    N = n1 + n2
    tot = math.comb(N, n1)
    num = sum(math.comb(K, x) * math.comb(N - K, n1 - x) for x in range(a, min(n1, K) + 1))
    return float(Fraction(num, tot))


def analyze(paras):
    first, mid = [], []
    for p in paras:
        if OPT['one'] == 'drop' and len(p) < 2:
            continue
        for ws in p[1:]:
            if not ws:
                continue
            first.append(ws[0])
            mid.extend(ws[1:])
    vocab = set(mid)
    def rest(w):
        g = glyphs(w)
        return ''.join(g[1:]), g[0]
    def ok(w):
        r, _ = rest(w)
        return r != '' and r in vocab
    fo = Counter(rest(w)[1] for w in first)
    res = {'nfirst': len(first), 'nmid': len(mid), 'vocab': len(vocab)}
    ordinary = sum(ok(w) for w in mid) / len(mid)
    res['ordinary'] = ordinary
    def row(name, f, m):
        a = sum(ok(w) for w in f); b = sum(ok(w) for w in m)
        return dict(name=name, nf=len(f), kf=a, sf=a / len(f), nm=len(m), km=b, sm=b / len(m) if m else None,
                    p=fisher_greater(a, len(f), b, len(m)) if m else None)
    openers = set(fo)
    if OPT['cmp'] == 'same':
        mid_cmp = [w for w in mid if rest(w)[1] in openers]
    else:
        mid_cmp = mid
    rows = [row('pooled', first, mid_cmp)]
    for g, n in sorted(fo.items(), key=lambda t: (-t[1], t[0]))[:OPT['topn']]:
        rows.append(row('open ' + g, [w for w in first if rest(w)[1] == g], [w for w in mid if rest(w)[1] == g]))
    res['rows'] = rows
    res['firstopen'] = fo.most_common(8)
    return res


def main():
    paras = load(sys.argv[1])
    out = {'opt': OPT, 'npara': {k: len(v) for k, v in paras.items()}}
    for lang in 'AB':
        out[lang] = analyze(paras[lang])
    os.makedirs(sys.argv[2], exist_ok=True)
    with open(os.path.join(sys.argv[2], 'recount.json'), 'w') as f:
        json.dump(out, f, indent=1, sort_keys=True)
    for lang in 'AB':
        r = out[lang]
        print(lang, 'paras', out['npara'][lang], 'first', r['nfirst'], 'mid', r['nmid'], 'ordinary %.4f' % r['ordinary'], 'vocab', r['vocab'])
        for x in r['rows']:
            print('  %-10s nf %5d sf %.4f  nm %6d sm %.4f  p %.4g' % (x['name'], x['nf'], x['sf'], x['nm'], x['sm'], x['p']))
        print('  openers', r['firstopen'])

main()
