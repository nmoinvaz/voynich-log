import re, sys, os, random, itertools, json
from fractions import Fraction
from collections import defaultdict
from math import comb

GAL = {'k', 't', 'p', 'f', 'ckh', 'cth', 'cph', 'cfh'}
BENCH = ('ckh', 'cth', 'cph', 'cfh')

DEFAULT = dict(
    start_rule='explicit',       # explicit | explicit_or_first
    bracket='first',             # first | second
    brace='keep',                # keep | unreadable
    comma_splits=True,
    first_last_words=True,
    first_last_glyphs=True,
    page_re=r'f\d+[rv]\d?',      # reviewed readers keep numbered folios only (fRos out)
    digraphs=True,
    parity_src='ordinal',        # ordinal | locus
    strip_at=True,               # drop <@H=n> style tags
    fifth_width='glyph_space',   # glyph_space | glyph_only
)

LOC = re.compile(r'^<(f\w+)\.(\d+),(.)(\S+)>\s*(.*)$')
PAGE = re.compile(r'^<(f\w+)>\s+<!(.*)>')


def set_priority():
    try:
        import ctypes
        ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
    except Exception:
        pass


def page_map(path):
    m = {}
    with open(path, encoding='utf-8') as f:
        for ln in f:
            g = PAGE.match(ln.rstrip('\n'))
            if g:
                mm = re.search(r'\$L=(\w)', g.group(2))
                if mm:
                    m[g.group(1)] = mm.group(1)
    return m


def read_lines(path):
    """yield (page, lineno, filelineno, type, raw)"""
    out = []
    with open(path, encoding='utf-8') as f:
        for i, ln in enumerate(f, 1):
            ln = ln.rstrip('\n').rstrip('\r')
            if ln.startswith('#'):
                continue
            g = LOC.match(ln)
            if g:
                out.append((g.group(1), int(g.group(2)), i, g.group(4), g.group(5)))
    return out


def clean(raw, cfg):
    """return (text-or-None for unreadable, has_start, has_end)"""
    s = re.sub(r'<!.*?>', '', raw)
    has_start = '<%>' in s
    has_end = '<$>' in s
    s = s.replace('<%>', '').replace('<$>', '')
    if cfg['strip_at']:
        s = re.sub(r'<@[^>]*>', '', s)
    if '<->' in s or '<~>' in s:
        return None, has_start, has_end
    if cfg['bracket'] == 'first':
        s = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', s)
    else:
        s = re.sub(r'\[[^:\]]*:([^\]]*)\]', r'\1', s)
    if cfg['brace'] == 'keep':
        s = re.sub(r'\{([a-z]*)\}', r'\1', s)
    seps = r'[.,\s]+' if cfg['comma_splits'] else r'[.\s]+'
    words = [w for w in re.split(seps, s) if w]
    if not words:
        return None, has_start, has_end
    for w in words:
        if not re.fullmatch(r'[a-z]+', w):
            return None, has_start, has_end
    return words, has_start, has_end


def glyphs(w, digraphs=True):
    out = []
    i = 0
    while i < len(w):
        if w[i:i + 3] in BENCH:
            out.append(w[i:i + 3]); i += 3
        elif digraphs and w[i:i + 2] in ('ch', 'sh'):
            out.append(w[i:i + 2]); i += 2
        else:
            out.append(w[i]); i += 1
    return out


def line_offsets(words, cfg):
    """dict offset -> is_gallows for interior glyphs of interior words; and width"""
    pos = 0
    d = {}
    n = len(words)
    for wi, w in enumerate(words):
        g = glyphs(w, cfg['digraphs'])
        eligible_word = (not cfg['first_last_words']) or (0 < wi < n - 1)
        for gi, x in enumerate(g):
            interior = (not cfg['first_last_glyphs']) or (0 < gi < len(g) - 1)
            if eligible_word and interior:
                d[pos] = x in GAL
            pos += 1
        pos += 1
    width_gs = pos - 1
    width_g = sum(len(glyphs(w, cfg['digraphs'])) for w in words)
    return d, (width_gs if cfg['fifth_width'] == 'glyph_space' else width_g)


def build(path, lmap, cfg, mutate=None):
    """return slots: list of dict(page, section, upfile, lofile, o, u, l, stratum)"""
    lines = read_lines(path)
    pages = defaultdict(list)
    for L in lines:
        pages[L[0]].append(L)
    slots = []
    for page, ls in pages.items():
        sec = lmap.get(page)
        if sec is None or not re.fullmatch(cfg['page_re'], page):
            continue
        pl = [L for L in ls if L[3].startswith('P')]
        # paragraph ids
        pid = -1
        inpar = False
        recs = []
        for idx, L in enumerate(pl):
            words, hs, he = clean(L[4], cfg)
            if hs or (cfg['start_rule'] == 'explicit_or_first' and idx == 0):
                pid += 1; inpar = True
            cur = pid if inpar else None
            if he:
                inpar = False
            recs.append((L, words, cur))
        for idx in range(1, len(recs)):
            (U, uw, up), (Lo, lw, lp) = recs[idx - 1], recs[idx]
            if up is None or lp is None or up != lp or uw is None or lw is None:
                continue
            if mutate:
                lw = mutate(lw)
            ud, _ = line_offsets(uw, cfg)
            ld, wid = line_offsets(lw, cfg)
            ordinal = idx if cfg['parity_src'] == 'ordinal' else Lo[1]
            par = ordinal % 2
            for o in sorted(set(ud) & set(ld)):
                fifth = (5 * o) // wid
                slots.append(dict(page=page, sec=sec, ufile=U[2], lfile=Lo[2], o=o,
                                  u=ud[o], l=ld[o], stratum=(page, fifth, par)))
    return slots


def tables(slots):
    strata = defaultdict(lambda: [0, 0, 0, 0, None])  # n,u,l,hits,sec
    for s in slots:
        t = strata[s['stratum']]
        t[0] += 1; t[1] += s['u']; t[2] += s['l']; t[3] += (s['u'] and s['l'])
        t[4] = s['sec']
    return strata


def summarize(slots, which=None):
    st = tables(slots)
    n = obs = 0
    exp = Fraction(0)
    for k, (nn, u, l, h, sec) in st.items():
        if which and sec not in which:
            continue
        n += nn; obs += h; exp += Fraction(u * l, nn)
    return n, obs, exp


def exact_tail(slots, which, obs):
    st = tables(slots)
    dist = [1]
    den = 1
    for k, (n, u, l, h, sec) in st.items():
        if which and sec not in which:
            continue
        if u == 0 or l == 0:
            continue
        lo = max(0, l - (n - u)); hi = min(u, l)
        pm = [comb(u, j) * comb(n - u, l - j) for j in range(lo, hi + 1)]
        new = [0] * (len(dist) + hi)
        for a, x in enumerate(dist):
            if x:
                for b, y in zip(range(lo, hi + 1), pm):
                    new[a + b] += x * y
        dist = new
        den *= comb(n, l)
    tail = sum(dist[obs:])
    return Fraction(tail, den)


def sampled_p(slots, which, obs, draws, seed):
    st = tables(slots)
    rng = random.Random(seed)
    items = [(n, u, l) for (n, u, l, h, sec) in st.values() if (not which or sec in which) and u and l]
    ge = 0
    for _ in range(draws):
        tot = 0
        for n, u, l in items:
            tot += sum(1 for x in rng.sample(range(n), l) if x < u)
        if tot >= obs:
            ge += 1
    return (ge + 1) / (draws + 1)
