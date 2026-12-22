"""T891: independent recount of T881's touching-word order statistic.
usage: t891_recount.py IVTFF_DIR OUT_DIR [draws] [variant,...]   variants: commajoin g2 p2
Not importing or reading any T881 / t806 script."""
import re, sys, json, random, hashlib
import numpy as np
from collections import Counter, defaultdict

ivdir, outdir = (sys.argv[1], sys.argv[2]) if len(sys.argv) > 2 else (None, None)
DRAWS = int(sys.argv[3]) if len(sys.argv) > 3 else 1999
VAR = set(sys.argv[4].split(',')) if len(sys.argv) > 4 and sys.argv[4] else set()
TAG = ('_'.join(sorted(VAR)) or 'primary') + ('' if DRAWS == 1999 else f'_d{DRAWS}')

HDR = re.compile(r'^<([^>.,\s]+)>\s+<!(.*)>\s*$')
LOC = re.compile(r'^<([^>.,\s]+)\.([^,>\s]+),([^>]*)>\s*(.*)$')
ALT = re.compile(r'\[([^\[\]:]*):[^\[\]]*\]')
GL = re.compile(r'@\d+;|c[tkpf]h|ch|sh|.' if 'g3' in VAR else r'@\d+;|ch|sh|.' if 'g2' in VAR else r'@\d+;|.')


def clean_words(txt):
    txt = txt.replace('<->', '.').replace('<~>', '.')
    txt = re.sub(r'<[^>]*>', '', txt)
    txt = txt.replace(',', '' if 'commajoin' in VAR else '.')
    while True:
        t2 = ALT.sub(r'\1', txt)
        if t2 == txt:
            break
        txt = t2
    txt = txt.replace('{', '').replace('}', '').replace("'", '')
    return [w for w in txt.split('.') if w]


def load(path):
    """pages: list of (page, lang, [lines]); line = list of words (after gap splitting)"""
    pages = {}
    order = []
    cur = None
    for raw in open(path, encoding='latin-1'):
        raw = raw.rstrip('\n')
        if raw.startswith('#') or not raw.strip():
            continue
        m = HDR.match(raw)
        if m:
            mm = re.search(r'\$L=(\w)', m.group(2))
            cur = m.group(1)
            pages[cur] = {'lang': mm.group(1) if mm else None, 'lines': []}
            order.append(cur)
            continue
        m = LOC.match(raw)
        if m and m.group(1) in pages:
            if m.group(3)[1:2] == 'P':
                pages[m.group(1)]['lines'].append(clean_words(m.group(4)))
    return [(p, pages[p]['lang'], pages[p]['lines']) for p in order if pages[p]['lang'] in ('A', 'B')]


def build(pages):
    """interior slots, columns, touching and placebo pairs"""
    S = []  # slot dicts
    idx = {}  # (page, line, col) -> slot id
    resid = Counter()
    for pi, (page, lang, lines) in enumerate(pages):
        for j, ws in enumerate(lines):
            for c, w in enumerate(ws[1:-1] if len(ws) >= 3 else []):
                g = GL.findall(w)
                unread = '?' in w
                for ch in w:
                    if not (ch.isalnum() or ch in '@;?'):
                        resid[ch] += 1
                s = dict(page=pi, lang=lang, line=j, col=c, word=w, unread=unread,
                         first=None if unread else g[0], last=None if unread else g[-1])
                idx[(pi, j, c)] = len(S)
                S.append(s)
    touch = []
    plac = []
    for pi, (page, lang, lines) in enumerate(pages):
        if 'pslots' in VAR:
            seq = [j for j, ws in enumerate(lines) if len(ws) >= 3]
        else:
            seq = list(range(len(lines)))
        L = len(seq)
        spos = {j: i for i, j in enumerate(seq)}
        for j, ws in enumerate(lines):
            n_int = len(ws) - 2 if len(ws) >= 3 else 0
            for c in range(n_int - 1):
                a, b = idx[(pi, j, c)], idx[(pi, j, c + 1)]
                if S[a]['unread'] or S[b]['unread']:
                    continue
                touch.append((a, b))
                j2 = seq[(spos[j] + L // 2) % L] if 'pslots' in VAR else (j + L // 2) % L
                # placebo: right word from same column of the line half a page away
                if 'p2' in VAR:
                    ws2 = lines[j2]
                    c2 = c + 1 + 1  # whole-line column of right slot (offset by dropped first word)
                    if len(ws2) >= 3 and 1 <= c2 - 0 <= len(ws2) - 2:
                        b2 = idx.get((pi, j2, c2 - 1))
                    else:
                        b2 = None
                else:
                    b2 = idx.get((pi, j2, c + 1))
                if b2 is not None and not S[b2]['unread']:
                    plac.append((a, b2))
    return S, touch, plac, resid


def jtable(S, pairs, glyph_ix, nlang):
    """J[lang] matrix [last, first]"""
    G = len(glyph_ix)
    J = {}
    for lang in nlang:
        O = np.zeros((G, G))
        for a, b in pairs:
            if S[a]['lang'] == lang:
                O[glyph_ix[S[a]['last']], glyph_ix[S[b]['first']]] += 1
        N = O.sum()
        E = np.outer(O.sum(1), O.sum(0)) / N
        J[lang] = (O + .5) / (E + .5)
    return J


class Scorer:
    def __init__(self, S, pairs, lang):
        self.S = S
        self.lang = lang
        self.pairs = [(a, b) for a, b in pairs if S[a]['lang'] == lang]
        self.left = np.array([a for a, b in self.pairs])
        self.right = np.array([b for a, b in self.pairs])

    def tstat(self, wid, firsts, lasts, J):
        """wid: word id per slot (global array). returns T, denom, pairs, adjacencies"""
        a = wid[self.left]
        b = wid[self.right]
        W = int(wid.max()) + 2
        keep = a != b
        a, b = a[keep], b[keep]
        lo = np.minimum(a, b)
        hi = np.maximum(a, b)
        ck = lo.astype(np.int64) * W + hi
        uk, inv, cnt = np.unique(ck, return_inverse=True, return_counts=True)
        first_lo = np.bincount(inv, weights=(a == lo).astype(float), minlength=len(uk))
        n = cnt.astype(float)
        sel = n >= 2
        ulo = uk // W
        uhi = uk % W
        k = first_lo
        # p = prob lo first = J(last lo, first hi) / (that + J(last hi, first lo))
        x = J[lasts[ulo], firsts[uhi]]
        y = J[lasts[uhi], firsts[ulo]]
        p = x / (x + y)
        t = ((k - n * p) ** 2 - n * p * (1 - p))
        return t[sel].sum(), (n[sel] * (n[sel] - 1) / 4).sum(), int(sel.sum()), int(n[sel].sum())


def run(S, touch, plac, tag, draws, rng):
    glyphs = sorted({s['first'] for s in S if not s['unread']} | {s['last'] for s in S if not s['unread']})
    gix = {g: i for i, g in enumerate(glyphs)}
    words = sorted({s['word'] for s in S if not s['unread']})
    wix = {w: i for i, w in enumerate(words)}
    n = len(S)
    wid0 = np.array([wix.get(s['word'], -1) if not s['unread'] else -1 for s in S])
    # unreadable slots get unique negative-free ids so they never match: use ids beyond words
    nxt = len(words)
    for i in range(n):
        if S[i]['unread']:
            wid0[i] = nxt
            nxt += 1
    wfirst = np.zeros(nxt + 1, dtype=int)
    wlast = np.zeros(nxt + 1, dtype=int)
    for w, i in wix.items():
        g = GL.findall(w)
        wfirst[i], wlast[i] = gix[g[0]], gix[g[-1]]
    # cells
    cellkey = {}
    cell = np.zeros(n, dtype=np.int64)
    movable = np.array([not s['unread'] for s in S])
    for i, s in enumerate(S):
        if s['unread']:
            cell[i] = -1 - i  # alone
        else:
            cell[i] = cellkey.setdefault((s['page'], s['first'], s['last']), len(cellkey))
    base = np.argsort(cell, kind='stable')
    out = {}
    for name, pairs in (('adjacent', touch), ('placebo', plac)):
        J = jtable(S, pairs, gix, ('A', 'B'))
        scs = {l: Scorer(S, pairs, l) for l in ('A', 'B')}

        def score(wid):
            res = {}
            for l in ('A', 'B'):
                t, d, npairs, adj = scs[l].tstat(wid, wfirst, wlast, J[l]) if False else scs[l].tstat(wid, wfirst, wlast, J[l])
                res[l] = (t, d, npairs, adj)
            return res
        real = score(wid0)
        parts = {'A': 0, 'B': 1}
        sub = {}
        tr = {'all': sum(real[l][0] for l in 'AB'), 'A': real['A'][0], 'B': real['B'][0]}
        dr = {'all': sum(real[l][1] for l in 'AB'), 'A': real['A'][1], 'B': real['B'][1]}
        Td = {k: [] for k in tr}
        Sd = {k: [] for k in tr}
        for d in range(draws):
            perm = np.lexsort((rng.random(n), cell))
            wid = np.empty_like(wid0)
            wid[base] = wid0[perm]
            r = score(wid)
            tt = {'all': r['A'][0] + r['B'][0], 'A': r['A'][0], 'B': r['B'][0]}
            dd = {'all': r['A'][1] + r['B'][1], 'A': r['A'][1], 'B': r['B'][1]}
            for k in tt:
                Td[k].append(tt[k])
                Sd[k].append(tt[k] / dd[k])
        o = {}
        for k in tr:
            Tarr = np.array(Td[k])
            o[k] = dict(
                pairs=(real['A'][2] + real['B'][2]) if k == 'all' else real[k][2],
                adjacencies=(real['A'][3] + real['B'][3]) if k == 'all' else real[k][3],
                T=tr[k], S=tr[k] / dr[k], S_null=float(np.mean(Sd[k])),
                S_null_sd=float(np.std(Sd[k])),
                p=(1 + int((Tarr >= tr[k]).sum())) / (1 + draws),
                p999=(1 + int((Tarr[:999] >= tr[k]).sum())) / 1000)
        out[name] = o
        out[name]['touching'] = len(pairs)
    return out


def invariants(S, touch, rng):
    """exchange keeps page, first, last of every slot; J unchanged"""
    ok = True
    cellmap = defaultdict(list)
    for i, s in enumerate(S):
        if not s['unread']:
            cellmap[(s['page'], s['first'], s['last'])].append(i)
    words0 = [s['word'] for s in S]
    words1 = list(words0)
    for k, ids in cellmap.items():
        ws = [words0[i] for i in ids]
        rng.shuffle(ws)
        for i, w in zip(ids, ws):
            words1[i] = w
    for i, s in enumerate(S):
        if s['unread']:
            ok &= words1[i] == s['word']
        else:
            g = GL.findall(words1[i])
            ok &= (g[0], g[-1]) == (s['first'], s['last'])
    # J from exchanged words
    def cnt(ws):
        c = Counter()
        for a, b in touch:
            c[(S[a]['lang'], GL.findall(ws[a])[-1], GL.findall(ws[b])[0])] += 1
        return c
    ok &= cnt(words0) == cnt(words1)
    ok &= sum(w0 != w1 for w0, w1 in zip(words0, words1)) > 0
    changed = sum(1 for i in range(len(S)) if not S[i]['unread'] and words0[i] != words1[i]) / max(1, sum(1 for s in S if not s['unread']))
    return bool(ok), changed


def plain_python(S, touch):
    """dict-based T and S for the real order, ordered pairs iterated in sorted and reversed order"""
    glyph = lambda w: GL.findall(w)
    res = {}
    for order in ('sorted', 'reversed'):
        Tt = Dd = 0.0
        npairs = nadj = 0
        for lang in 'AB':
            tp = [(a, b) for a, b in touch if S[a]['lang'] == lang]
            O = Counter((glyph(S[a]['word'])[-1], glyph(S[b]['word'])[0]) for a, b in tp)
            R = Counter(); C = Counter()
            for (x, y), c in O.items():
                R[x] += c; C[y] += c
            N = len(tp)
            J = lambda x, y: (O[(x, y)] + .5) / (R[x] * C[y] / N + .5)
            pc = Counter()
            for a, b in tp:
                u, v = S[a]['word'], S[b]['word']
                if u != v:
                    pc[(u, v)] += 1
            seen = set()
            keys = sorted(pc, reverse=(order == 'reversed'))
            for (u, v) in keys:
                lo, hi = min(u, v), max(u, v)
                if (lo, hi) in seen:
                    continue
                seen.add((lo, hi))
                k = pc.get((lo, hi), 0)
                n = k + pc.get((hi, lo), 0)
                if n < 2:
                    continue
                gl, gh = glyph(lo), glyph(hi)
                x = J(gl[-1], gh[0]); y = J(gh[-1], gl[0])
                p = x / (x + y)
                Tt += (k - n * p) ** 2 - n * p * (1 - p)
                Dd += n * (n - 1) / 4
                npairs += 1; nadj += n
        res[order] = (Tt / Dd, npairs, nadj)
    return res


def main():
    summary = {}
    for name, fn in (('ZL', 'ZL3b-n.txt'), ('IT', 'IT2a-n.txt')):
        path = f'{ivdir}/{fn}'
        sha = hashlib.sha256(open(path, 'rb').read()).hexdigest()
        pages = load(path)
        S, touch, plac, resid = build(pages)
        rng = np.random.default_rng(int(hashlib.md5(f'891:{name}'.encode()).hexdigest()[:8], 16))
        r = run(S, touch, plac, name, DRAWS, rng)
        inv = invariants(S, touch, random.Random(f'891:{name}'))
        pp = plain_python(S, touch)
        r['meta'] = dict(sha256=sha, pages=len(pages), interior_words=len(S),
                         readable=sum(1 for s in S if not s['unread']),
                         touching=len(touch), placebo_pairs=len(plac), residual_chars=dict(resid),
                         invariants_ok=inv[0], exchange_changed_share=inv[1], plain_python=pp,
                         draws=DRAWS, variant=TAG)
        summary[name] = r
        print(name, json.dumps({k: (v['all'] if isinstance(v, dict) and 'all' in v else v) for k, v in r.items()}, default=float)[:1500], flush=True)
    json.dump(summary, open(f'{outdir}/recount_{TAG}.json', 'w'), indent=1, default=float)


if __name__ == '__main__':
    main()
