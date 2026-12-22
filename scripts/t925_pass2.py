"""T925 pass 2: own recount using the reviewed code's conventions for the unstated steps.
Every convention is a switch in CONV so the effect of each unstated step can be measured."""
import re, sys, collections
sys.path.insert(0, "/home/sprite/w528/dl/t870_pylib")
import numpy as np

DATA = "/home/sprite/w528/dl/ivtff/ZL3b-n.txt"
CONV = dict(
    alt='first',          # [a:b] -> a
    gap_split=True,       # <-> and <~> separate words
    comma_split=True,     # comma separates words
    strict_readable=True, # word must be [a-z]+ (apostrophes, @nnn; and ? make it unreadable)
    nonP_breaks=False,    # a non-P locus does not end a block
    star_starts=False,    # only <%> or locus @ starts a block
    guess_split=True,     # drop a first fragment judged to continue the line above
    zero_vocab_guess=True,# a first word never seen interior counts as a fragment
    next_opener_ok=True,  # next line's opener must be readable
    sd_all_eligible=True, # scale over all eligible lines incl. unreadable first
)
TOK = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
LOCUS = re.compile(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&/!]?)([A-Z]\w?)>\s*(.*)")
HEAD = re.compile(r"<(f\d+[rv]\d?)>\s*<!(.*)>")

def tokenize(t, conv):
    pst, pen = '<%>' in t, '<$>' in t
    if conv['alt'] == 'first':
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", t)
    else:
        t = re.sub(r"\[([^:\]]*):([^\]]*)\]", r"\2", t)
    t = re.sub(r"<!.*?>|<@[^>]*>", "", t)
    t = re.sub(r"\{([^}]*)\}", r"\1", t)
    t = t.replace('<%>', '').replace('<$>', '')
    g = '\x01' if conv['gap_split'] else ''
    t = t.replace('<->', g).replace('<~>', g)
    t = re.sub(r"<[^>]*>", "", t)
    seps = ".\x01" + ("," if conv['comma_split'] else "")
    words, cur = [], ''
    for ch in t + '.':
        if ch in seps:
            if cur: words.append(cur)
            cur = ''
        elif not ch.isspace():
            cur += ch
    if conv['strict_readable']:
        words = [w if re.fullmatch(r"[a-z]+", w) else None for w in words]
    else:
        words = [w if '?' not in w else None for w in words]
    return tuple(words), pst, pen

def read(conv, section='A', data=DATA):
    meta, loci = {}, []
    for raw in open(data, encoding='utf-8'):
        h = HEAD.match(raw)
        if h:
            meta[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2])); continue
        m = LOCUS.match(raw.rstrip('\n'))
        if not m: continue
        words, pst, pen = tokenize(m[5], conv)
        loci.append(dict(page=m[1], num=int(m[2]), mark=m[3], typ=m[4], words=words, pst=pst, pen=pen))
    blocks, vocab, prev = [], collections.Counter(), None
    for L in loci:
        if meta[L['page']].get('L') != section: continue
        if not L['typ'].startswith('P'):
            if conv['nonP_breaks']: prev = None
            continue
        start = L['pst'] or L['mark'] == '@' or (conv['star_starts'] and L['mark'] == '*')
        if prev != L['page'] or start:
            blocks.append((L['page'], []))
        vocab.update(w for w in L['words'][1:-1] if w)
        blocks[-1][1].append(L)
        prev = None if L['pen'] else L['page']
    return blocks, vocab

def role(block, i, vocab, conv):
    w = block[i]['words']
    if i == 0: return True, ''
    if not conv['guess_split'] or not w or not w[0]: return False, ''
    earlier = block[i-1]['words']
    if not earlier or not earlier[-1]: return False, ''
    if vocab[earlier[-1] + w[0]] > vocab[w[0]]: return False, 'guessed'
    if conv['zero_vocab_guess'] and not vocab[w[0]]: return False, 'guessed'
    return False, ''

def records(blocks, vocab, conv):
    """eligible continuing lines: dict(page, start, sizes, readable)"""
    out = []
    for page, block in blocks:
        roles = [role(block, i, vocab, conv) for i in range(len(block))]
        for i in range(len(block) - 1):
            start, split = roles[i]
            words = block[i]['words']
            if split: words = words[1:]
            after = block[i+1]['words']
            if not words or not words[-1] or any(roles[i+1]): continue
            if conv['next_opener_ok'] and (not after or not after[0]): continue
            sizes = tuple(len(TOK.findall(w)) for w in words if w)
            if len(sizes) >= 4:
                out.append(dict(page=page, start=start, sizes=sizes, readable=bool(words[0]), num=block[i]['num']))
    return out

def pstdev(vals):
    a = np.array(vals, float); return float(a.std())

def dvals(recs, sd):
    return np.array([(r['sizes'][0] - np.mean(r['sizes'][1:])) / sd for r in recs])

def leaf(pid, section='A'):
    m = re.fullmatch(r"f(\d+)([rv])(\d*)", pid)
    return (section, int(m[1])) if m else ('UNRES', pid)

def sums(recs, D, key):
    s = collections.OrderedDict()
    for r, d in zip(recs, D):
        a = s.setdefault(key(r), [0.0, 0]); a[0] += d; a[1] += 1
    k = list(s)
    return k, np.array([s[x][0] for x in k]), np.array([s[x][1] for x in k], float)

def boot(sm, ct, draws=2000, rng=None, mode='integers'):
    n = len(sm)
    if mode == 'integers':
        idx = rng.integers(0, n, size=(draws, n))
    else:
        idx = np.stack([rng.choice(n, n) for _ in range(draws)])
    m = sm[idx].sum(1) / ct[idx].sum(1)
    return np.percentile(m, [2.5, 97.5]), m

def cell(conv, section='A', mode='integers'):
    blocks, vocab = read(conv, section)
    recs = records(blocks, vocab, conv)
    if conv['sd_all_eligible']:
        sd = pstdev([x for r in recs for x in r['sizes']])
    else:
        sd = pstdev([x for r in recs if r['readable'] for x in r['sizes']])
    base = [r for r in recs if r['readable']]
    res = {'sd': sd, 'blocks': len(blocks), 'eligible': len(recs)}
    for name, sample in (('i', base), ('ii', [r for r in base if not r['start']])):
        D = dvals(sample, sd)
        out = dict(lines=len(sample), mean=float(D.mean()))
        for u, key in (('page', lambda r: r['page']), ('leaf', lambda r: leaf(r['page'], section))):
            k, sm, ct = sums(sample, D, key)
            ci, _ = boot(sm, ct, rng=np.random.default_rng(663), mode=mode)
            out[u + '_n'] = len(k); out[u + '_lo'], out[u + '_hi'] = float(ci[0]), float(ci[1])
        res[name] = out
    return res, sd

if __name__ == '__main__':
    res, sd = cell(dict(CONV))
    print(res)
