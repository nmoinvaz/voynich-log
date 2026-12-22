"""T908: independent recount of T896 (first glyph after a mid-line closer).
usage: t908_recount.py IVTFF_DIR OUT_DIR [--units char|compound] [--apos attach|unit|drop]
                       [--bracket first|...] ...
Written from results/t896/plan.md and README.md only (first pass)."""
import re, sys, math, csv, os, random, json
from collections import defaultdict, Counter

OPT = dict(units='char', apos='attach', afterm='any', pgkey='header', punct_gap='max',
           pagelang='header', typeP='letter', tags='all')

COMP = ['cth', 'ckh', 'cph', 'cfh', 'ch', 'sh']
HDR = re.compile(r'^<(f\w+)>\s+<!(.*)>')
LOC = re.compile(r'^<(f\w+)\.(\d+)([a-z]*)[,;]([^>]*)>\s*(.*)$')

def clean(txt):
    para = '<%>' in txt
    txt = txt.replace('<->', '|').replace('<~>', '|')
    txt = re.sub(r'<[^>]*>', '', txt)
    prev = None
    while prev != txt:
        prev = txt
        txt = re.sub(r'\[([^\[\]:]*):[^\[\]]*\]', r'\1', txt)
    txt = txt.replace('{', '').replace('}', '')
    return para, txt

def split_words(txt):
    """return words, gaps (gap[i] between word i and i+1: 's','c','d')"""
    words, gaps = [], []
    cur = ''
    sep = None
    rank = {'s': 0, 'c': 1, 'd': 2}
    for ch in txt + '.':
        if ch in '.,|':
            g = {'.': 's', ',': 'c', '|': 'd'}[ch]
            if cur == '':
                if sep is not None and words:
                    sep = g if rank[g] > rank[sep] else sep
                elif words:
                    sep = g
                continue
            if words:
                gaps.append(sep or 's')
            words.append(cur)
            cur = ''
            sep = g
        else:
            cur += ch
    return words, gaps

def units(w):
    out = []
    i = 0
    while i < len(w):
        if w[i] == '@':
            j = w.find(';', i)
            if j > 0:
                out.append(w[i:j + 1]); i = j + 1; continue
        if OPT['units'] == 'compound':
            for c in COMP:
                if w.startswith(c, i):
                    out.append(c); i += len(c); break
            else:
                out.append(w[i]); i += 1
            continue
        out.append(w[i]); i += 1
    if OPT['apos'] == 'attach':
        res = []
        for u in out:
            if u == "'" and res: res[-1] += u
            else: res.append(u)
        out = res
    elif OPT['apos'] == 'drop':
        out = [u for u in out if u != "'"]
    return out

def load(path):
    pages = {}
    order = []
    page = None
    for line in open(path, encoding='latin-1'):
        line = line.rstrip('\n')
        m = HDR.match(line)
        if m:
            page = m.group(1)
            lm = re.search(r'\$L=(\S+)', m.group(2))
            pages[page] = dict(lang=lm.group(1) if lm else None, lines=[])
            order.append(page)
            continue
        m = LOC.match(line)
        if not m: continue
        fol, num, sub, loc, txt = m.groups()
        if len(loc) < 2 or loc[1] != 'P': continue
        pg = page if OPT['pgkey'] == 'header' else fol
        para, t = clean(txt)
        if para: continue
        words, gaps = split_words(t)
        if len(words) < 2: continue
        pages[pg]['lines'].append((words, gaps, f'{fol}.{num}{sub}'))
    return pages, order

def build(pages):
    """group -> weights; return pair records"""
    grp = {}
    for pg, d in pages.items():
        g = d['lang'] if d['lang'] else ('-' if OPT.get('nolang') == 'one' else 'page:' + pg)
        grp.setdefault(g, []).append(pg)
    pairs = []  # dict records
    for g, pgs in grp.items():
        st, md = Counter(), Counter()
        for pg in pgs:
            for words, gaps, lid in pages[pg]['lines']:
                n = len(words)
                U = [units(w) for w in words]
                st[U[0][0]] += 1
                for i in range(1, n - 1):
                    if i >= 1 and U[i - 1][-1] == 'm' and not (OPT['afterm'] == 'space' and gaps[i - 1] == 'd'):
                        continue
                    md[U[i][0]] += 1
        if not st: continue
        G = set(st) | set(md)
        ns, nm = sum(st.values()), sum(md.values())
        w = {}
        for x in G:
            w[x] = math.log((st[x] + .5) / (ns + .5 * len(G))) - math.log((md[x] + .5) / (nm + .5 * len(G)))
        ms = sum(st[x] * w[x] for x in G) / ns
        mm = sum(md[x] * w[x] for x in G) / nm if nm else 0.0
        den = ms - mm
        sc = lambda u: w.get(u, 0.0) / den
        for pg in pgs:
            for words, gaps, lid in pages[pg]['lines']:
                n = len(words)
                U = [units(x) for x in words]
                for i in range(n - 1):
                    pairs.append(dict(page=pg, lang=pages[pg]['lang'], line=lid, i=i, n=n, gap=gaps[i],
                                      closer=U[i][-1], last=(i + 1 == n - 1), s=sc(U[i + 1][0]),
                                      nxt=words[i + 1], cur=words[i]))
    return pairs

def mh(strata):
    """strata: list of (scores_m, scores_x) -> d, se, pm, px, nstrata"""
    num = den = var = 0.0
    pm = px = ns = 0
    for sm, sx in strata:
        k, N = len(sm), len(sm) + len(sx)
        if k == 0 or len(sx) == 0: continue
        allv = list(sm) + list(sx)
        mu = sum(allv) / N
        num += sum(sm) - k * mu
        den += k * (N - k) / N
        var += k * (N - k) / (N - 1) * (sum((a - mu) ** 2 for a in allv) / N)
        pm += k; px += N - k; ns += 1
    if den == 0: return None
    return num / den, math.sqrt(var) / den, pm, px, ns

def strata_for(pairs, x, arm='primary', lang=None):
    S = defaultdict(lambda: ([], []))
    for p in pairs:
        if lang is not None and p['lang'] != lang: continue
        key = (p['page'], p['last'])
        if arm == 'primary':
            if p['gap'] == 'd': continue
            if p['closer'] == 'm': S[key][0].append(p['s'])
            elif p['closer'] == x: S[key][1].append(p['s'])
        elif arm == 'comma':
            if p['gap'] != 'c': continue
            if p['closer'] == 'm': S[key][0].append(p['s'])
            elif p['closer'] == x: S[key][1].append(p['s'])
        elif arm == 'drawing':
            if p['gap'] == 'd': S[key][0].append(p['s'])
            elif p['closer'] == x: S[key][1].append(p['s'])
    return list(S.values())

def mc_p(strata, draws, seed=1):
    rnd = random.Random(seed)
    st = [(sm + sx, len(sm)) for sm, sx in strata if sm and sx]
    cen = [(v, k, sum(v) / len(v)) for v, k in st]
    obs = sum(sum(v[:k]) - k * mu for v, k, mu in cen)
    hi = lo = 0
    for _ in range(draws):
        t = 0.0
        for v, k, mu in cen:
            t += sum(rnd.sample(v, k)) - k * mu
        hi += t >= obs - 1e-9
        lo += t <= obs + 1e-9
    return (1 + hi) / (1 + draws), (1 + lo) / (1 + draws)

if __name__ == '__main__':
    ivt, out = sys.argv[1], sys.argv[2]
    for a in sys.argv[3:]:
        k, v = a.lstrip('-').split('=')
        OPT[k] = v
    os.makedirs(out, exist_ok=True)
    rows = []
    for rd, fn in (('ZL3b', 'ZL3b-n.txt'), ('IT2a', 'IT2a-n.txt')):
        pages, order = load(os.path.join(ivt, fn))
        pairs = build(pages)
        for arm, lang in (('primary', None), ('language_A', 'A'), ('language_B', 'B'), ('across_comma', None), ('after_drawing_gap', None)):
            for x in 'rln':
                a = {'across_comma': 'comma', 'after_drawing_gap': 'drawing'}.get(arm, 'primary')
                S = strata_for(pairs, x, a, lang)
                r = mh(S)
                if r is None:
                    rows.append([rd, arm, x, 0, 0, 0, '', '', '', '']); continue
                d, se, pm, px, ns = r
                ph, pl = mc_p(S, int(OPT.get('draws', 20000))) if arm != 'across_comma' else ('', '')
                rows.append([rd, arm, x, pm, px, ns, f'{d:.4f}', f'{se:.4f}', ph, pl])
    with open(os.path.join(out, OPT.get('name', 'recount') + '.csv'), 'w') as f:
        w = csv.writer(f)
        w.writerow('reading,arm,closer,pairs_m,pairs_x,strata,d,se,p_high,p_low'.split(','))
        w.writerows(rows)
