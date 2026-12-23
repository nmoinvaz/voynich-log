"""T1682: independent recount of T1667 (line-turn repeats against inner repeats).

usage: python3 -I -B t1682_recount.py DL BIBLE_DIR OUT STAGE [NAME]
  STAGE counts | controls | forecast ; NAME ZL3b or IT2a (all when omitted)
Standard library only. Written from the T1667, T1665 and T404 reports, not from their code.
"""
import sys, re, json, math, random, unicodedata, os, html
from collections import Counter

FILES = {'ZL3b': 'ivtff/ZL3b-n.txt', 'IT2a': 'ivtff/IT2a-n.txt'}
INF = float('inf')
PLAIN = re.compile(r'[a-z]+\Z')


def readable(t):
    return PLAIN.match(t) is not None


def split_tokens(text):
    text = text.replace('<->', '.').replace('<~>', '.')
    text = re.sub(r'<[^>]*>', '', text)
    text = re.sub(r'\[([^\]:]*)(?::[^\]]*)?\]', r'\1', text)
    text = text.replace('{', '').replace('}', '')
    out = []
    for t in re.split(r'[.,]', text.strip()):
        t = t.strip()
        if t:
            out.append(t if readable(t) else None)
    return out


def load(path, brace='keep', mark='at', skip=('fRos',)):
    """Return pages: list of dict(name, lang, flags=[(start,end,seq)], toks=[[...]], loci=[...])."""
    pages, cur, lang, seq = [], None, None, 0
    with open(path, encoding='latin-1') as f:
        for raw in f:
            raw = raw.rstrip('\n')
            if not raw.strip() or raw.startswith('#'):
                continue
            m = re.match(r'<([^>.]+)>\s*<!([^>]*)>', raw)
            if m:
                lm = re.search(r'\$L=(\S)', m.group(2))
                lang = lm.group(1) if lm else None
                cur = None
                if lang in ('A', 'B') and m.group(1) not in skip:
                    cur = dict(name=m.group(1), lang=lang, flags=[], toks=[], loci=[])
                    pages.append(cur)
                continue
            m = re.match(r'<([^>.]+)\.([^,;>]+)[,;]([^>]*)>\s*(.*)$', raw)
            if not m:
                continue
            seq += 1
            if cur is None or m.group(1) != cur['name']:
                continue
            tag, text = m.group(3), m.group(4)
            if len(tag) < 2 or tag[1] != 'P':
                continue
            if brace == 'delete':
                text = re.sub(r'\{[^}]*\}', '', text)
            bare = re.sub(r'<![^>]*>', '', text).strip()
            ts, te_ = bare.startswith('<%>'), bare.endswith('<$>')
            ls, le = tag[0] in '@*', tag[0] == '='
            st, en = {'text': (ts, te_), 'locus': (ls, le), 'union': (ts or ls, te_ or le), 'at': (ts or tag[0] == '@', te_)}[mark]
            cur['flags'].append((st, en, seq))
            cur['toks'].append(split_tokens(text))
            cur['loci'].append(m.group(1) + '.' + m.group(2))
    return pages


def analyze(pages, toks=None, loci=False):
    """Per page: rows of (name, lang, turn pairs, turn O, turn E, turn Var, inner pairs, inner O,
    inner E, inner Var, inner E literal, Var literal) and the turn repeats."""
    rows, reps, gaps = [], [], 0
    for pi, pg in enumerate(pages):
        T = toks[pi] if toks is not None else pg['toks']
        F = pg['flags']
        FW, N = Counter(), 0
        IC, M = Counter(), 0
        for (s, e, q), t in zip(F, T):
            if not s and t and t[0] is not None:
                FW[t[0]] += 1
                N += 1
            for x in t[1:-1]:
                if x is not None:
                    IC[x] += 1
                    M += 1
        tp = to = 0
        te = tv = 0.0
        for i in range(len(T) - 1):
            (s0, e0, q0), (s1, e1, q1) = F[i], F[i + 1]
            if e0 or s1 or not T[i] or not T[i + 1]:
                continue
            w, f = T[i][-1], T[i + 1][0]
            if w is None or f is None:
                continue
            tp += 1
            if q1 - q0 > 1:
                gaps += 1
            hit = 1 if w == f else 0
            to += hit
            if loci and hit:
                reps.append((pg['loci'][i], pg['loci'][i + 1], w))
            if N - 1 <= 0:
                p = float(hit)
            else:
                p = (FW[w] - hit) / (N - 1)
            te += p
            tv += p * (1 - p)
        ip = io = 0
        ie = iv = il = ilv = 0.0
        for t in T:
            n = len(t)
            for j in range(1, n - 2):
                a, b = t[j], t[j + 1]
                if a is None or b is None:
                    continue
                ip += 1
                hit = 1 if a == b else 0
                io += hit
                if M - 2 <= 0:
                    p = float(hit)
                else:
                    p = (IC[a] - 1 - hit) / (M - 2)
                ie += p
                iv += p * (1 - p)
                pl = (IC[a] - hit) / (M - 1)
                il += pl
                ilv += pl * (1 - pl)
        rows.append((pg['name'], pg['lang'], tp, to, te, tv, ip, io, ie, iv, il, ilv))
    return rows, reps, gaps


def ratio(ot, et, oi, ei, zero_zero_inf=True):
    if oi == 0:
        if not zero_zero_inf and ot == 0:
            return 0.0
        return INF
    tt = ot / et if et > 0 else 0.0
    return tt / (oi / ei)


def boot(rows, seed, col='plan', B=1000, zz=True):
    """Bootstrap pages that hold any pair. rows from analyze. Returns (lo, hi)."""
    sel = [(r[3], r[4], r[7], r[8] if col == 'plan' else r[10]) for r in rows if r[2] + r[6] > 0]
    n = len(sel)
    rng = random.Random(seed)
    vals = []
    for _ in range(B):
        s = [sum(x) for x in zip(*rng.choices(sel, k=n))]
        vals.append(ratio(s[0], s[1], s[2], s[3], zz))
    vals.sort()
    return vals[25], vals[974]


def totals(rows, lang=None):
    r = [x for x in rows if lang is None or x[1] == lang]
    z = lambda k: sum(x[k] for x in r)
    return dict(pages=sum(1 for x in r if x[2] + x[6] > 0), tp=z(2), to=z(3), te=z(4), tv=z(5),
                ip=z(6), io=z(7), ie=z(8), iv=z(9), il=z(10), ilv=z(11))


def rpoint(t, lit=False):
    return ratio(t['to'], t['te'], t['io'], t['il'] if lit else t['ie'])


def clean(text):
    t = ''.join(c for c in unicodedata.normalize('NFD', text) if unicodedata.category(c) != 'Mn')
    t = ''.join({'æ': 'ae', 'œ': 'oe', 'ð': 'd', 'þ': 'th', 'ł': 'l', 'ß': 'ss', 'ø': 'o'}.get(c, c) for c in t.lower())
    return ''.join(c for c in t if c.isalpha()).replace('w', 'uu').replace('j', 'i').replace('k', 'c')


def latin_words(bible_dir):
    txt = open(os.path.join(bible_dir, 'Latin.xml'), encoding='utf-8').read()
    out = []
    for seg in re.findall(r"<seg [^>]*>(.*?)</seg>", txt, flags=re.S):
        out.extend(w for w in (clean(x) for x in re.findall(r'[^\W\d_]+', html.unescape(seg).lower())) if w)
    return out


def pour(pages, words, start):
    n = len(words)
    ptr = start
    out = []
    for pg in pages:
        pt = []
        for t in pg['toks']:
            line = []
            for x in t:
                if x is None:
                    line.append(None)
                else:
                    line.append(words[ptr % n])
                    ptr += 1
            pt.append(line)
        out.append(pt)
    return out


def turn_list(pages, toks):
    out = []
    for pi, pg in enumerate(pages):
        F, T = pg['flags'], toks[pi]
        for i in range(len(T) - 1):
            if F[i][1] or F[i + 1][0] or not T[i] or not T[i + 1]:
                continue
            if T[i][-1] is None or T[i + 1][0] is None:
                continue
            out.append((pi, i))
    return out


def plant(pages, toks, seed):
    tl = turn_list(pages, toks)
    k = round(0.01 * len(tl))
    rng = random.Random(seed)
    pick = rng.sample(tl, k)
    new = [[list(t) for t in pt] for pt in toks]
    for pi, i in pick:
        new[pi][i + 1][0] = toks[pi][i][-1]
    return new, len(tl), k


def shuffled(pages, seed):
    rng = random.Random(seed)
    new = [[list(t) for t in pg['toks']] for pg in pages]
    for pi, pg in enumerate(pages):
        F = pg['flags']
        slots = [(i, 0) for i, (s, e, q) in enumerate(F) if not s and new[pi][i] and new[pi][i][0] is not None]
        vals = [new[pi][i][j] for i, j in slots]
        rng.shuffle(vals)
        for (i, j), v in zip(slots, vals):
            new[pi][i][j] = v
        slots = [(i, j) for i, t in enumerate(new[pi]) for j in range(1, len(t) - 1) if t[j] is not None]
        vals = [new[pi][i][j] for i, j in slots]
        rng.shuffle(vals)
        for (i, j), v in zip(slots, vals):
            new[pi][i][j] = v
    return new


def fmt(x):
    return 'inf' if x == INF else repr(round(x, 6))


def copy_result(pages, toks, seed, B=1000):
    rows, _, _ = analyze(pages, toks)
    t = totals(rows)
    lo, hi = boot(rows, seed, 'plan', B)
    lo0, hi0 = boot(rows, seed, 'plan', B, zz=False)
    return dict(to=t['to'], te=t['te'], io=t['io'], ie=t['ie'], R=rpoint(t), lo=lo, hi=hi, lo0=lo0, hi0=hi0)


def stage_counts(DL, out):
    res = {}
    for name, rel in FILES.items():
        pages = load(os.path.join(DL, rel))
        rows, reps, gaps = analyze(pages, loci=True)
        t = totals(rows)
        d = dict(paragraph_lines=sum(len(p['flags']) for p in pages), pages_L=len(pages),
                 turn_pairs=t['tp'], turn_obs=t['to'], turn_E=t['te'], turn_Var=t['tv'],
                 inner_pairs=t['ip'], inner_obs=t['io'], inner_E=t['ie'], inner_Var=t['iv'],
                 inner_E_literal=t['il'], inner_Var_literal=t['ilv'], pages_with_pair=t['pages'],
                 turn_pairs_across_nonP_line=gaps, turn_repeats=reps)
        d['turn_OE'] = t['to'] / t['te']
        d['inner_OE'] = t['io'] / t['ie']
        d['R'] = rpoint(t)
        d['R_literal'] = rpoint(t, True)
        d['turns_at_inner_rate'] = t['te'] * (t['io'] / t['ie'])
        lo, hi = boot(rows, 16671)
        d['R_lo'], d['R_hi'] = lo, hi
        lo, hi = boot(rows, 16671, 'lit')
        d['R_lit_lo'], d['R_lit_hi'] = lo, hi
        los, his = [], []
        for s in range(20):
            a, b = boot(rows, 'boot-seed-%d' % s)
            los.append(a)
            his.append(b)
        sd = lambda v: math.sqrt(sum((x - sum(v) / len(v)) ** 2 for x in v) / (len(v) - 1))
        d['R_lo_sd20'], d['R_hi_sd20'] = sd(los), sd(his)
        d['R_lo_mean20'], d['R_hi_mean20'] = sum(los) / 20, sum(his) / 20
        for L in 'AB':
            tl = totals(rows, L)
            rl = [r for r in rows if r[1] == L]
            a, b = boot(rl, 16671)
            d['lang_' + L] = dict(tp=tl['tp'], to=tl['to'], te=tl['te'], io=tl['io'], ie=tl['ie'],
                                  R=rpoint(tl), lo=a, hi=b)
        # alternative loaders (diagnostics only)
        for label, kw in (('brace_delete', dict(brace='delete')),):
            pg2 = load(os.path.join(DL, rel), **kw)
            r2, _, _ = analyze(pg2)
            t2 = totals(r2)
            d['alt_' + label] = dict(lines=sum(len(p['flags']) for p in pg2), tp=t2['tp'], to=t2['to'],
                                     te=t2['te'], ip=t2['ip'], io=t2['io'], ie=t2['ie'], R=rpoint(t2))
        res[name] = d
    write(out, 'counts.json', res)


def stage_controls(DL, bible, out, names):
    words = latin_words(bible)
    res = dict(latin_words=len(words))
    for name in names:
        pages = load(os.path.join(DL, FILES[name]))
        L = len(words)
        arms = {}
        for arm in ('planted', 'plain'):
            lst = []
            for k in range(20):
                toks = pour(pages, words, k * (L // 20))
                if arm == 'planted':
                    toks, T, kk = plant(pages, toks, '1682-latin-%s-%d' % (name, k))
                r = copy_result(pages, toks, '1682-boot-%s-%s-%d' % (name, arm, k))
                lst.append(r)
            arms[arm] = lst
        res[name] = dict(T=len(turn_list(pages, pour(pages, words, 0))), plant_k=round(0.01 * len(turn_list(pages, pour(pages, words, 0)))),
                         arms=arms)
    write(out, 'controls_%s.json' % ('_'.join(names)), res)


def stage_forecast(DL, bible, out, names):
    words = latin_words(bible)
    L = len(words)
    res = {}
    for name in names:
        pages = load(os.path.join(DL, FILES[name]))
        arms = {}
        for arm in ('planted', 'plain', 'shuf'):
            lst = []
            for c in range(200):
                if arm == 'shuf':
                    toks = shuffled(pages, '1682-shuf-%s-%d' % (name, c))
                else:
                    toks = pour(pages, words, c * (L // 200))
                    if arm == 'planted':
                        toks, T, kk = plant(pages, toks, '1682-forecast-%s-%d' % (name, c))
                r = copy_result(pages, toks, '1682-fboot-%s-%s-%d' % (name, arm, c))
                lst.append(r)
            arms[arm] = lst
        res[name] = arms
    write(out, 'forecast_%s.json' % ('_'.join(names)), res)


def write(out, fn, obj):
    os.makedirs(out, exist_ok=True)

    def conv(o):
        if isinstance(o, float):
            return 'inf' if o == INF else round(o, 6)
        if isinstance(o, dict):
            return {k: conv(v) for k, v in o.items()}
        if isinstance(o, (list, tuple)):
            return [conv(v) for v in o]
        return o
    with open(os.path.join(out, fn), 'w') as f:
        json.dump(conv(obj), f, indent=1, sort_keys=True)
        f.write('\n')


if __name__ == '__main__':
    DL, bible, out, stage = sys.argv[1:5]
    names = [sys.argv[5]] if len(sys.argv) > 5 else list(FILES)
    if stage == 'counts':
        stage_counts(DL, out)
    elif stage == 'controls':
        stage_controls(DL, bible, out, names)
    elif stage == 'forecast':
        stage_forecast(DL, bible, out, names)
