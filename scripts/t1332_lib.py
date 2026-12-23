"""T1332 recount helpers: IVTFF parse, opener and vertical tables. Standard library only."""
import math
import re
from collections import Counter, defaultdict

CLASSES = ['q', 'ch', 'sh', 'o', 'd', 'y', 's', 't', 'k', 'p', 'f', 'other']
CIDX = {c: i for i, c in enumerate(CLASSES)}
GLYPH = re.compile(r'cth|ckh|cph|cfh|ch|sh|.')
BENCH = {'cth': 't', 'ckh': 'k', 'cph': 'p', 'cfh': 'f'}
SEVEN = [('y', 'o'), ('y', 'd'), ('o', 'q'), ('d', 'q'), ('s', 'q'), ('q', 'ch'), ('q', 'sh')]


def cls_of(word):
    g = GLYPH.match(word).group(0)
    if g in BENCH:
        return BENCH[g]
    if g in ('ch', 'sh'):
        return g
    return g if g in CIDX and g != 'other' else 'other'


class Line:
    __slots__ = ('num', 'gap', 'gap_any', 'gap_kept', 'words', 'kept', 'length', 'tags')


def clean(text):
    """Return (words, gap, open_tag, close_tag) for one locus line."""
    op = '<%>' in text
    cl = '<$>' in text
    text = re.sub(r'<!.*?>', '', text)
    text = text.replace('<%>', '').replace('<$>', '')
    text = text.replace('<~>', '')
    text = text.replace('<->', '.#.')
    text = re.sub(r'<[^>]*>', '', text)
    text = re.sub(r'\[([^:\]]*)(?::[^\]]*)*\]', r'\1', text)
    text = text.replace('{', '').replace('}', '').replace("'", '')
    text = re.sub(r'@\d+;', '@', text)
    toks = [w for w in re.split(r'[.,\s]+', text) if w]
    words = [w for w in toks if w != '#']
    gap_any = '#' in toks
    gap_kept = any(toks[i] == '#' and 0 < i < len(toks) - 1
                   and re.fullmatch(r'[a-z]+', toks[i - 1] or '')
                   and re.fullmatch(r'[a-z]+', toks[i + 1] or '') for i in range(len(toks)))
    return words, (gap_any, gap_kept), op, cl


def parse(path, types=None):
    """List of pages: dict(name, lang, paras=[[Line...]])."""
    pages = []
    cur = None
    para = None
    for raw in open(path, encoding='latin-1'):
        raw = raw.rstrip('\n')
        if not raw or raw.startswith('#'):
            continue
        m = re.match(r'^<(f[^.>\s]*)>\s+<!(.*)>', raw)
        if m:
            lang = re.search(r'\$L=(\S)', m.group(2))
            cur = dict(name=m.group(1), lang=lang.group(1) if lang else '?', paras=[])
            pages.append(cur)
            para = None
            continue
        m = re.match(r'^<([^.>\s]+)\.([^,>]+),([^>]*)>\s*(.*)$', raw)
        if not m or cur is None:
            continue
        loc, typ, text = m.group(2), m.group(3), m.group(4)
        if not typ[1:2] == 'P' or (types is not None and typ[1:] not in types):
            continue
        words, gap, op, cl = clean(text)
        if op or para is None:
            para = []
            cur['paras'].append(para)
        ln = Line()
        ln.num = int(re.findall(r'\d+', loc)[-1])
        ln.gap_any, ln.gap_kept = gap
        ln.gap = gap[0]
        ln.words = words
        ln.tags = (op, cl)
        pos = 0
        kept = []
        for i, w in enumerate(words):
            width = len(GLYPH.findall(w))
            if re.fullmatch(r'[a-z]+', w):
                kept.append((cls_of(w), pos, width, i))
            pos += width + 1
        ln.kept = kept
        ln.length = max(pos - 1, 1)
        para.append(ln)
        if cl:
            para = None
    return [p for p in pages if p['lang'] in ('A', 'B')]


def opener_class(ln, mode):
    """Class of a line's opener. mode a: first word, unreadable drops the line;
    b: unreadable counts as other; c: first kept word."""
    if not ln.words:
        return None
    if mode == 'c':
        return ln.kept[0][0] if ln.kept else None
    w = ln.words[0]
    if re.fullmatch(r'[a-z]+', w):
        return cls_of(w)
    return 'other' if mode == 'b' else None


def opener_tables(pages, mode='a', gap_ok=True, slots='orig'):
    """Per page Counter of observed adjacent pairs and exact expectations."""
    obs = {}
    exp = {}
    for pg in pages:
        o = Counter()
        e = defaultdict(float)
        for para in pg['paras']:
            lines = [ln for ln in para if gap_ok or not ln.gap]
            cs = [opener_class(ln, mode) for ln in lines]
            if slots == 'drop':
                cs = [c for c in cs if c is not None]
            n = len(cs)
            if n < 2:
                continue
            fixed = {0, 1, n - 1}
            mid = [i for i in range(n) if i not in fixed]
            cnt = Counter(cs[i] for i in mid if cs[i] is not None)
            m = len(mid)
            if slots == 'orig':
                m = sum(cnt.values())
            for i in range(n - 1):
                a, b = cs[i], cs[i + 1]
                if a is not None and b is not None:
                    o[(a, b)] += 1
                ua, ub = (i not in fixed), (i + 1 not in fixed)
                if not ua and not ub:
                    if a is not None and b is not None:
                        e[(a, b)] += 1
                elif not ua and ub:
                    if a is not None and m:
                        for B, c in cnt.items():
                            e[(a, B)] += c / m
                elif ua and not ub:
                    if b is not None and m:
                        for A, c in cnt.items():
                            e[(A, b)] += c / m
                else:
                    if m > 1:
                        for A, ca in cnt.items():
                            for B, cb in cnt.items():
                                e[(A, B)] += ca * (cb - (A == B)) / (m * (m - 1))
        obs[pg['name']] = o
        exp[pg['name']] = dict(e)
    return obs, exp


def vertical_pairs(pages, gapmode='any', past='last'):
    """List of (page, section, upper cls, lower cls, cell) for d = 0 pairs."""
    out = []
    for pg in pages:
        for para in pg['paras']:
            lines = [ln for ln in para if ln.kept]
            for u, l in zip(lines, lines[1:]):
                if gapmode == 'any' and (u.gap_any or l.gap_any):
                    continue
                if gapmode == 'kept' and (u.gap_kept or l.gap_kept):
                    continue
                ustarts = [k[1] for k in u.kept]
                for k in l.kept[1:]:
                    st = k[1]
                    j = -1
                    for t, s in enumerate(ustarts):
                        if s <= st:
                            j = t
                        else:
                            break
                    if j < 0:
                        continue
                    fifth = (5 * st) // l.length
                    out.append((pg['name'], pg['lang'], u.kept[j][0], k[0],
                                (pg['name'], fifth, l.num % 2)))
    return out


def mi(table):
    n = sum(table.values())
    r = Counter()
    c = Counter()
    for (a, b), v in table.items():
        r[a] += v
        c[b] += v
    s = 0.0
    for (a, b), v in table.items():
        if v:
            s += v / n * math.log(v * n / (r[a] * c[b]))
    return s


def ranks(xs):
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    rk = [0.0] * len(xs)
    i = 0
    while i < len(xs):
        j = i
        while j + 1 < len(xs) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        for t in range(i, j + 1):
            rk[order[t]] = (i + j) / 2 + 1
        i = j + 1
    return rk


def spearman(x, y):
    a, b = ranks(x), ranks(y)
    n = len(a)
    ma, mb = sum(a) / n, sum(b) / n
    sab = sum((p - ma) * (q - mb) for p, q in zip(a, b))
    saa = sum((p - ma) ** 2 for p in a)
    sbb = sum((q - mb) ** 2 for q in b)
    return sab / math.sqrt(saa * sbb) if saa and sbb else float('nan')


def mid_expected(pairs):
    """Exact permutation means of lower classes within cells."""
    cells = defaultdict(list)
    for pg, sec, u, l, cell in pairs:
        cells[cell].append((pg, u, l))
    exp = defaultdict(lambda: defaultdict(float))
    for cell, lst in cells.items():
        n = len(lst)
        U = Counter(u for _, u, _ in lst)
        L = Counter(l for _, _, l in lst)
        pg = lst[0][0]
        for A, ua in U.items():
            for B, lb in L.items():
                exp[pg][(A, B)] += ua * lb / n
    return cells, exp


# ---------------------------------------------------------------------------
# Conventions read from the reviewed code after first_pass.json was written:
# header f\d+[rv]\d?, locus digits only, words [a-z]+ only (others dropped, no width),
# apostrophe words dropped, '<->' flags a gap after a kept word, '<~>' joins neighbors,
# paragraph = '<%>' or marker '@' starts, '<$>' ends, a page change starts one.
def parse_code(path, opt=None):
    opt = opt or {}
    lang = {}
    rows = []
    for raw in open(path, encoding='utf-8'):
        pg_re = r'f[^.>\s]*' if opt.get('fros') else r'f\d+[rv]\d?'
        h = re.match(r'<(%s)>\s.*\$L=([AB])' % pg_re, raw)
        if h:
            lang[h[1]] = h[2]
            continue
        m = re.match(r'<(%s)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)' % pg_re, raw)
        if not m:
            continue
        t = re.sub(r'\[([^:\]]*)(:[^\]]*)?\]', r'\1', m[4]).replace('<->', '.GAP.')
        t0 = t
        start, end = '<%>' in t or m[3] == '@', '<$>' in t
        t = re.sub(r'\{([^}]*)\}', r'\1', re.sub(r'<[^>]*>', '', t)).replace(',', '.')
        if opt.get('apos') == 'strip':
            t = t.replace("'", '')
        ws, gaps, g = [], [], False
        for x in t.split('.'):
            if x == 'GAP':
                g = True
            elif re.fullmatch(r'[a-z]+', x) or (opt.get('unread') == 'width' and x):
                ws.append(x)
                gaps.append(g and bool(ws[:-1]))
                g = False
        if ws and lang.get(m[1]):
            ln = Line()
            ln.num = int(m[2])
            ln.gap_any = ln.gap_kept = ln.gap = any(gaps) or (opt.get('gap') == 'any' and 'GAP' in t0)
            ln.words = ws
            ln.tags = (start, end)
            pos = 0
            kept = []
            for i, w in enumerate(ws):
                width = len(GLYPH.findall(w))
                if re.fullmatch(r'[a-z]+', w):
                    kept.append((cls_of(w), pos, width, i))
                pos += width + 1
            ln.kept = kept
            ln.length = pos - 1
            if not kept:
                continue
            rows.append((lang[m[1]], m[1], ln, start, end))
    return rows


def build_paras(rows):
    """Pages with paragraphs as T586's build does."""
    pages = {}
    order = []
    for lg in 'AB':
        cur = None
        for l, page, ln, start, _ in rows:
            if l != lg:
                continue
            if start or cur is None or cur[0] != page:
                cur = (page, [])
                if page not in pages:
                    pages[page] = dict(name=page, lang=lg, paras=[])
                    order.append(page)
                pages[page]['paras'].append(cur[1])
            cur[1].append(ln)
    return [pages[p] for p in order]


def vertical_code(rows, parity='global'):
    out = []
    for i in range(1, len(rows)):
        a, b = rows[i - 1], rows[i]
        if not (a[1] == b[1] and not b[3] and not a[4]):
            continue
        u, l = a[2], b[2]
        if u.gap or l.gap:
            continue
        cls = i % 2 if parity == 'global' else l.num % 2
        ustarts = [k[1] for k in u.kept]
        for k in l.kept[1:]:
            at = k[1]
            j = 0
            while j + 1 < len(ustarts) and ustarts[j + 1] <= at:
                j += 1
            fifth = min(4, 5 * at // max(l.length, 1))
            out.append((b[1], b[0], u.kept[j][0], k[0], (b[1], fifth, cls)))
    return out
