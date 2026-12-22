"""T925: independent recount of T919's T704 variant ii ZL A cell. Own code only."""
import re, sys, json, collections
sys.path.insert(0, "/home/sprite/w528/dl/t870_pylib")
import numpy as np

DATA = sys.argv[1] if len(sys.argv) > 1 else '/home/sprite/w528/dl/ivtff/ZL3b-n.txt'

# conventions, plain reading first; the second pass overrides entries (see t925_pass2.py)
CONV = dict(
    section='L',          # section = $L tag
    alt='first',          # [a:b] -> a
    brace='drop',         # {xy} -> xy
    apos='drop',          # ' removed
    comma='space',        # , separates words
    gap='space',          # <-> <~> separate words
    labels=False,
    nonP_breaks=True,     # a non-P locus between text lines ends the block
    star_at_new_para=True,
    next_opener_readable=True,
    min_words=4,
)

UNIT = re.compile(r"cth|ckh|cph|cfh|ch|sh|@\d+;|.")

def ulen(w):
    return len(UNIT.findall(w))

def clean_text(t, conv):
    t = re.sub(r'<!.*?>', '', t)
    pil = '<%>' in t
    end = '<$>' in t
    t = t.replace('<%>', '').replace('<$>', '')
    if conv['gap'] == 'space':
        t = re.sub(r'<[-~]>', '.', t)
    if conv['alt'] == 'first':
        t = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', t)
    elif conv['alt'] == 'second':
        t = re.sub(r'\[[^:\]]*:([^\]]*)\]', r'\1', t)
    if conv['brace'] == 'drop':
        t = re.sub(r'\{([^}]*)\}', r'\1', t)
    if conv['apos'] == 'drop':
        t = t.replace("'", '')
    seps = '.' + (',' if conv['comma'] == 'space' else '')
    words = [w for w in re.split('[' + re.escape(seps) + ']', t.strip()) if w != '']
    return words, pil, end

def load(conv):
    pages = collections.OrderedDict()
    cur = None
    for raw in open(DATA, encoding='latin-1'):
        raw = raw.rstrip('\n')
        if not raw or raw.startswith('#'):
            continue
        m = re.match(r'<(f\w+)>\s+<!(.*)>', raw)
        if m:
            tags = dict(re.findall(r'\$(\w)=(\w+)', m.group(2)))
            cur = dict(id=m.group(1), tags=tags, lines=[])
            pages[cur['id']] = cur
            continue
        m = re.match(r'<(f\w+)\.(\d+)[a-z]?,([@+*=&~/-])(\w+)>\s*(.*)', raw)
        if not m:
            continue
        pid, n, mark, typ, text = m.groups()
        pages[pid]['lines'].append(dict(n=int(n), mark=mark, typ=typ, text=text, raw=raw))
    return pages

def blocks_for_page(pg, conv):
    """paragraph-level line groups with flags"""
    paras = []
    curp = None
    for ln in pg['lines']:
        if not ln['typ'].startswith('P'):
            if conv['nonP_breaks']:
                curp = None
            continue
        words, pil, end = clean_text(ln['text'], conv)
        ln['words'], ln['pil'], ln['end'] = words, pil, end
        new = curp is None or pil or ln['mark'] in '@' or (conv['star_at_new_para'] and ln['mark'] == '*')
        if new:
            curp = []
            paras.append(curp)
        curp.append(ln)
        if end or ln['mark'] == '=':
            curp = None
    return paras

def sample(pages, conv, section='A'):
    """eligible continuing lines: list of dict(page, first_of_para, words lens)"""
    out = []
    for pid, pg in pages.items():
        if pg['tags'].get(conv['section']) != section:
            continue
        for para in blocks_for_page(pg, conv):
            for i, ln in enumerate(para[:-1]):
                nxt = para[i + 1]
                w = ln['words']
                if not w:
                    continue
                if '?' in w[0] or '?' in w[-1]:
                    continue
                if conv['next_opener_readable'] and (not nxt['words'] or '?' in nxt['words'][0]):
                    continue
                kept = [x for x in w if '?' not in x]
                if len(kept) < conv['min_words']:
                    continue
                out.append(dict(page=pid, first=(i == 0), lens=[ulen(x) for x in kept], n=ln['n']))
    return out

def leaf_of(pid, section):
    m = re.fullmatch(r'f(\d+)([rv])(\d*)', pid)
    if pid == 'fRos':
        return ('fRos',)
    if not m:
        return ('UNRES', pid)
    return (section, int(m.group(1)))

def stats(lines, sd):
    D = []
    for L in lines:
        x = L['lens']
        D.append((x[0] - sum(x[1:]) / (len(x) - 1)) / sd)
    return np.array(D)

def pop_sd(lines):
    allw = np.array([v for L in lines for v in L['lens']], float)
    return allw.std()

def group_sums(lines, D, keyf):
    keys = []
    s = collections.OrderedDict()
    for L, d in zip(lines, D):
        k = keyf(L)
        a = s.setdefault(k, [0.0, 0])
        a[0] += d
        a[1] += 1
    k = list(s)
    return k, np.array([s[x][0] for x in k]), np.array([s[x][1] for x in k], float)

def boot(sums, cnt, draws=2000, seed=663, rng=None):
    rng = rng or np.random.default_rng(seed)
    n = len(sums)
    idx = rng.integers(0, n, size=(draws, n))
    m = sums[idx].sum(1) / cnt[idx].sum(1)
    return np.percentile(m, [2.5, 97.5]), m

if __name__ == '__main__':
    conv = dict(CONV)
    pages = load(conv)
    S = sample(pages, conv)
    sd = pop_sd(S)
    print('variant i lines', len(S), 'sd', sd)
    Di = stats(S, sd); print('mean D i', Di.mean())
    S2 = [L for L in S if not L['first']]
    D2 = stats(S2, sd)
    print('variant ii lines', len(S2), 'mean', D2.mean())
    for name, kf in (('page', lambda L: L['page']), ('leaf', lambda L: leaf_of(L['page'], 'A'))):
        k, s, c = group_sums(S2, D2, kf)
        ci, _ = boot(s, c)
        print(name, len(k), ci)
