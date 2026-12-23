"""T1298: independent recount of T611's y-word line-start shares. Standard library only.

usage: python3 -I -B t1298_recount.py ZL3b-n.txt OUTDIR [--stage=1|2] [--mutate=none]
Stage 1 uses the runner's own parse choices; stage 2 overrides them (see CONV).
"""
import re, sys, math, random, csv, os, collections

CONV = {
    'alt': 'first',       # [a:b] -> a
    'brace': 'strip',     # {x} -> x
    'at': 'q',            # @NNN; -> '?'
    'comma': 'split',     # ',' separates words
    'gap': 'split',       # <-> separates words
    'loci': 'P',          # running-text locus type letter(s)
    'para_first': '<%>',  # paragraph-first marker
    'drop_unreadable': False,
}

TAG = re.compile(r'^<(f[0-9A-Za-z]+)\.(\d+)[^,>]*,([^>]*)>\s*(.*)$')
HDR = re.compile(r'^<(f[0-9A-Za-z]+)>\s*<!\s*(.*)>')


def clean(text, conv):
    t = text.rstrip('\n')
    t = t.replace('<->', '.' if conv['gap'] == 'split' else '')
    t = t.replace('<~>', '.' if conv['gap'] == 'split' else '')
    t = re.sub(r'<![^>]*>', '', t)
    t = t.replace('<%>', '').replace('<$>', '')
    t = re.sub(r'<[^>]*>', '', t)
    t = re.sub(r'@\d+;', '?' if conv['at'] == 'q' else '', t)
    # alternatives: [a:b] with possible braces inside
    t = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', t)
    if conv['brace'] == 'strip':
        t = t.replace('{', '').replace('}', '')
    t = t.replace("'", '')
    return t


def words_of(text, conv):
    t = clean(text, conv)
    seps = '.,' if conv['comma'] == 'split' else '.'
    out, cur = [], ''
    for ch in t:
        if ch in seps or ch.isspace():
            if cur:
                out.append(cur)
            cur = ''
        else:
            cur += ch
    if cur:
        out.append(cur)
    if conv['comma'] != 'split':
        out = [w.replace(',', '') for w in out]
    return [w for w in out if w]


def load(path, conv):
    pages = {}
    lines = []
    for raw in open(path, encoding='latin-1'):
        if raw.startswith('#'):
            continue
        m = HDR.match(raw)
        if m:
            meta = dict(re.findall(r'\$([A-Z])=(\S+)', m.group(2)))
            pages[m.group(1)] = meta
            continue
        m = TAG.match(raw)
        if not m:
            continue
        page, n, locus, text = m.groups()
        if len(locus) < 2 or locus[1] not in conv['loci']:
            continue
        w = words_of(text, conv)
        lines.append({'page': page, 'n': int(n), 'locus': locus, 'words': w,
                      'pfirst': conv['para_first'] in text,
                      'src': raw.rstrip('\n')})
    for l in lines:
        meta = pages.get(l['page'], {})
        l['lang'] = meta.get('L', '?')
        l['hand'] = meta.get('H', '?')
        l['ill'] = meta.get('I', '?')
    return lines


def fclass(w):
    if w.startswith('ch'): return 'ch'
    if w.startswith('sh'): return 'sh'
    return w[0] if w[0] in 'ysdtoq' else None


def length_group(w):
    pass


def line_stats(lines, pred):
    """words, lines, hits, openers, exact null mean and variance for words satisfying pred"""
    n = k = o = 0; mean = var = 0.0
    for l in lines:
        w = l['words']
        if not w: continue
        n += len(w)
        h = [pred(x) for x in w]
        kk = sum(h); k += kk
        o += 1 if h[0] else 0
        p = kk / len(w); mean += p; var += p * (1 - p)
    return n, k, o, mean, var


def draw_counts(lines, preds, D, seed):
    """lines: A then B concatenated; returns per-pred list of D counts via shared draws"""
    rng = random.Random(seed)
    idx = [[i for i, x in enumerate(l['words']) if True] for l in lines]
    res = [[0] * D for _ in preds]
    hit = [[[bool(p(x)) for x in l['words']] for l in lines] for p in preds]
    for d in range(D):
        for li, l in enumerate(lines):
            n = len(l['words'])
            if not n: continue
            j = rng.randrange(n)
            for pi in range(len(preds)):
                if hit[pi][li][j]: res[pi][d] += 1
    return res


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    opts = dict(a[2:].split('=') for a in sys.argv[1:] if a.startswith('--') and '=' in a)
    path, out = args[0], args[1]
    stage = int(opts.get('stage', '1'))
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    if stage == 2:
        import t1298_conv
        CONV.update(t1298_conv.CONV)
    lines = load(path, CONV)
    os.makedirs(out, exist_ok=True)
    D = int(opts.get('D', '2000'))
    report = []
    sec = {s: [l for l in lines if l['lang'] == s and l['words']] for s in 'AB'}
    other = collections.Counter(l['lang'] for l in lines)
    report.append(('meta', 'lines_by_lang', dict(other)))
    rows = []
    def add(*r): rows.append(r)
    for s in 'AB':
        L = sec[s]
        nw = sum(len(l['words']) for l in L)
        add(s, 'all', 'words', nw); add(s, 'all', 'lines', len(L))
        for g in ['y', 's', 'd', 't', 'o', 'q', 'ch', 'sh']:
            for name, sub in (('All', L), ('Paragraph first', [l for l in L if l['pfirst']]),
                              ('Paragraph later', [l for l in L if not l['pfirst']])):
                n, k, o, mean, var = line_stats(sub, lambda x, g=g: fclass(x) == g)
                add(s, name, g, n, k, o, round(mean, 4), round(var, 4))
    with open(os.path.join(out, 'stage%d.csv' % stage), 'w', newline='') as f:
        csv.writer(f).writerows(rows)
    for r in rows:
        if r[1] == 'all': print(r)
    for r in rows:
        if len(r) > 4 and r[2] == 'y': print(r)

main()
