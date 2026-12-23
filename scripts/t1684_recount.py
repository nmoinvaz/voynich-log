"""T1684: independent recount of T1631 (twin form copied from the line above). Standard library only.

Usage: python3 -I -B t1684_recount.py DL MODE OUT [args]
  twins                      twin list and line statistics
  obs                        observed vertical pairs, four readings, offsets 1 and 2
  null K N [off]             N null draws, seed 1631+K, offset off (1 or 2), writes null_off<off>_<K>.json
  control PART NPARTS        planted and unplanted control copies i with i % NPARTS == PART
  report                     merge null and control parts into tables
"""
import sys, re, json, random, math, os, csv, hashlib
from collections import Counter

DL, MODE, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
ARGS = sys.argv[4:]
SRC = 'IT2a'
CLASSES = ['ch/sh', 'o/qo', 't/k']
MULTI = ('cth', 'ckh', 'cph', 'cfh')
LOC = re.compile(r'<([^>,]+),([^>]+)>\s*(.*)$')


def units(w):
    out = []
    i = 0
    n = len(w)
    while i < n:
        if w[i:i + 3] in MULTI:
            out.append(w[i:i + 3]); i += 3
        elif w[i:i + 2] in ('ch', 'sh'):
            out.append(w[i:i + 2]); i += 2
        else:
            out.append(w[i]); i += 1
    return out


def clean(text):
    t = re.sub(r'<[^>]*>', lambda m: ' ' if m.group(0) in ('<->', '<~>') else '', text)
    t = t.replace('.', ' ').replace(',', ' ')
    return [w for w in t.split() if re.fullmatch('[a-z]+', w)]


def load():
    lines = []
    para = -1
    lastpage = None
    for raw in open(os.path.join(DL, 'ivtff', SRC + '-n.txt'), encoding='utf-8'):
        if raw.startswith('#'):
            continue
        m = LOC.match(raw.rstrip('\n'))
        if not m:
            continue
        loc = m.group(2)
        if len(loc) < 2 or loc[0] not in '@+*=' or loc[1] != 'P':
            continue
        page = m.group(1).split('.')[0]
        text = m.group(3)
        if loc[0] in '@*' or '<%>' in text or page != lastpage:
            para += 1
        lastpage = page
        lines.append({'page': page, 'para': para, 'words': clean(text), 'id': len(lines), 'locus': m.group(1)})
    for k, L in enumerate(lines):
        L['elig'] = len(L['words']) >= 4
    return lines


def mid_types(lines):
    c = Counter()
    for L in lines:
        if L['elig']:
            c.update(L['words'][1:-1])
    return c


def build_twins(lines):
    cnt = mid_types(lines)
    big = sorted(t for t, n in cnt.items() if n >= 30)
    bigset = set(big)
    U = {t: units(t) for t in big}
    pairs = {c: [] for c in CLASSES}
    for t in big:
        u = U[t]
        if u[0] == 'ch':
            b = ''.join(['sh'] + u[1:])
            if b in bigset:
                pairs['ch/sh'].append((t, b))
        if u[0] == 'o':
            b = 'q' + t
            if b in bigset and units(b) == ['q'] + u:
                pairs['o/qo'].append((t, b))
        for j, x in enumerate(u):
            if x == 't':
                b = ''.join(u[:j] + ['k'] + u[j + 1:])
                if b in bigset:
                    pairs['t/k'].append((t, b))
    raw_counts = {c: len(pairs[c]) for c in CLASSES}
    form = {}
    twin = {}
    dropped = {}
    for c in CLASSES:
        As = {a for a, b in pairs[c]}
        Bs = {b for a, b in pairs[c]}
        bad = As & Bs
        dropped[c] = sorted(bad)
        keep = [(a, b) for a, b in pairs[c] if a not in bad and b not in bad]
        pairs[c] = keep
        form[c] = {}
        tw = {}
        for a, b in keep:
            form[c][a] = 0
            form[c][b] = 1
            tw.setdefault(a, []).append(b)
            tw.setdefault(b, []).append(a)
        twin[c] = {t: sorted(v)[0] for t, v in tw.items()}
    return pairs, form, twin, cnt, raw_counts, dropped


def class_toks(words, form):
    """per class: list of (i, d, form) for mid-line tokens in the class; d = n-1."""
    n = len(words)
    d = n - 1
    out = []
    for c in CLASSES:
        f = form[c]
        out.append([(i, d, f[words[i]]) for i in range(1, n - 1) if words[i] in f])
    return out


def pair_counts(lo, up, exact=True):
    """packed (agree<<20|pairs) per class, summed with 40-bit fields."""
    tot = 0
    for ci in range(3):
        a = p = 0
        U = up[ci]
        if U:
            for (i1, d1, f1) in lo[ci]:
                best = None
                bk = None
                for (i2, d2, f2) in U:
                    if exact:
                        k = abs(i1 * d2 - i2 * d1)
                        if 20 * k > 3 * d1 * d2:
                            continue
                    else:
                        k = abs(i1 / d1 - i2 / d2)
                        if k > 0.15:
                            continue
                    if bk is None or k < bk:
                        bk = k
                        best = f2
                if best is not None:
                    p += 1
                    a += (best == f1)
        tot += ((a << 20) | p) << (40 * ci)
    return tot


def unpack(v):
    return [((v >> (40 * ci + 20)) & 0xFFFFF, (v >> (40 * ci)) & 0xFFFFF) for ci in range(3)]


def structure(lines, off=1, upper_any=False):
    """list of (lower line id, true upper id or None, [candidate ids])."""
    bypage = {}
    for L in lines:
        if L['elig']:
            bypage.setdefault(L['page'], []).append(L['id'])
    struct = []
    for k, L in enumerate(lines):
        if not L['elig'] or k - off < 0:
            continue
        # the line `off` back in the paragraph, in file order, must share the paragraph
        U = lines[k - off]
        if any(lines[k - j]['para'] != L['para'] for j in range(1, off + 1)):
            continue
        if not U['elig'] and not upper_any:
            continue
        cands = [j for j in bypage[L['page']] if j != L['id'] and j != U['id']]
        if not cands:
            continue
        struct.append((L['id'], U['id'], cands))
    return struct


def tabulate(struct, toks, exact=True):
    obs = 0
    tabs = []
    for lid, uid, cands in struct:
        lo = toks[lid]
        obs += pair_counts(lo, toks[uid], exact) if toks[uid] is not None else 0
        tabs.append([pair_counts(lo, toks[j], exact) for j in cands])
    return obs, tabs


def draws(tabs, n, rng):
    """returns list of packed totals per draw."""
    rnd = rng.random
    lens = [len(t) for t in tabs]
    pr = list(zip(tabs, lens))
    res = []
    for _ in range(n):
        tot = 0
        for t, m in pr:
            tot += t[int(rnd() * m)]
        res.append(tot)
    return res


def totals(v):
    u = unpack(v)
    return sum(x[0] for x in u), sum(x[1] for x in u), u


def score(obs, res):
    """pooled and per class: share, null mean share, excess, hits >= obs, p."""
    a0, p0, u0 = totals(obs)
    out = {'pairs': p0, 'agree': a0, 'share': a0 / p0}
    hits = 0
    chits = [0, 0, 0]
    ssum = 0.0
    ss2 = 0.0
    csum = [0.0] * 3
    n = len(res)
    for v in res:
        a, p, u = totals(v)
        ssum += a / p
        ss2 += (a / p) ** 2
        if a * p0 >= a0 * p:
            hits += 1
        for ci in range(3):
            if u[ci][1] and u[ci][0] * u0[ci][1] >= u0[ci][0] * u[ci][1]:
                chits[ci] += 1
            csum[ci] += u[ci][0] / u[ci][1] if u[ci][1] else 0.0
    out.update(n=n, hits=hits, chits=chits, null_sum=ssum, null_ss=ss2, csum=csum)
    return out


def write_json(name, obj):
    with open(os.path.join(OUT, name), 'w') as f:
        json.dump(obj, f, sort_keys=True, indent=1)


def main_twins(lines):
    pairs, form, twin, cnt, raw, dropped = build_twins(lines)
    el = [L for L in lines if L['elig']]
    mid_tok = sum(max(len(L['words']) - 2, 0) for L in el)
    stats = {'p_lines': len(lines), 'eligible_lines': len(el), 'kept_words_eligible': sum(len(L['words']) for L in el),
             'mid_tokens': mid_tok, 'pages': len({L['page'] for L in lines}), 'paragraphs': len({L['para'] for L in lines}),
             'twin_pairs_before_drop': raw, 'twin_pairs': {c: len(pairs[c]) for c in CLASSES}, 'dropped_types': dropped}
    write_json('twins_stats.json', stats)
    with open(os.path.join(OUT, 'twins.csv'), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['source', 'class', 'A', 'B', 'n_mid_A', 'n_mid_B'])
        for c in CLASSES:
            for a, b in pairs[c]:
                w.writerow([SRC, c, a, b, cnt[a], cnt[b]])
    print(json.dumps(stats, sort_keys=True))


def prep(lines):
    pairs, form, twin, cnt, raw, dropped = build_twins(lines)
    toks = {L['id']: (class_toks(L['words'], form) if L['elig'] else None) for L in lines}
    return form, twin, toks


def fmt_obs(v):
    a, p, u = totals(v)
    return {'pairs': p, 'agree': a, 'share': round(a / p, 6), 'by_class': {c: {'pairs': u[i][1], 'agree': u[i][0]} for i, c in enumerate(CLASSES)}}


def main_obs(lines):
    form, twin, toks = prep(lines)
    res = {}
    for off in (1, 2):
        for ua in (False, True):
            for ex in (True, False):
                st = structure(lines, off, ua)
                obs, tabs = tabulate(st, toks, ex)
                res['off%d_upperany%d_exact%d' % (off, ua, ex)] = {'lower_lines': len(st), 'obs': fmt_obs(obs),
                    'mean_candidates': round(sum(len(s[2]) for s in st) / len(st), 3)}
    write_json('obs_hashseed%s.json' % os.environ.get('PYTHONHASHSEED', 'x'), res)
    print(json.dumps(res, sort_keys=True))


def main_null(lines):
    k = int(ARGS[0]); n = int(ARGS[1]); off = int(ARGS[2]) if len(ARGS) > 2 else 1
    form, twin, toks = prep(lines)
    var = len(ARGS) > 3 and ARGS[3] == 'B'
    st = structure(lines, off, var)
    obs, tabs = tabulate(st, toks, True)
    rng = random.Random(1631 + k)
    r = score(obs, draws(tabs, n, rng))
    r['lower_lines'] = len(st)
    write_json(('nullB_off%d_%d.json' if var else 'null_off%d_%d.json') % (off, k), r)
    print(json.dumps(r, sort_keys=True))


def permute_base(lines, rng):
    """within each page, contents of eligible lines permuted among eligible slots."""
    words = {L['id']: list(L['words']) for L in lines}
    bypage = {}
    for L in lines:
        if L['elig']:
            bypage.setdefault(L['page'], []).append(L['id'])
    for page in sorted(bypage):
        ids = bypage[page]
        cont = [words[i] for i in ids]
        rng.shuffle(cont)
        for i, c in zip(ids, cont):
            words[i] = c
    return words


def plant(lines, words, form, twin, rng, prob=0.10):
    for k, L in enumerate(lines):
        if not L['elig'] or k == 0:
            continue
        U = lines[k - 1]
        if U['para'] != L['para'] or not U['elig']:
            continue
        lw = words[L['id']]
        for ci, c in enumerate(CLASSES):
            lo = class_toks(lw, form)[ci]
            up = class_toks(words[U['id']], form)[ci]
            for (i1, d1, f1) in lo:
                best = None; bk = None
                for (i2, d2, f2) in up:
                    kk = abs(i1 * d2 - i2 * d1)
                    if 20 * kk > 3 * d1 * d2:
                        continue
                    if bk is None or kk < bk:
                        bk = kk; best = f2
                if best is None:
                    continue
                if rng.random() < prob and best != f1:
                    lw[i1] = twin[c][lw[i1]]


def main_control(lines):
    part = int(ARGS[0]); nparts = int(ARGS[1])
    form, twin, toks0 = prep(lines)
    st = structure(lines, 1, False)
    seedrng = random.Random(1631)
    seeds = [seedrng.getrandbits(32) for _ in range(40)]
    rows = []
    for i in range(40):
        if i % nparts != part:
            continue
        arm = 'unplanted' if i < 20 else 'planted'
        rng = random.Random(seeds[i])
        words = permute_base(lines, rng)
        if arm == 'planted':
            plant(lines, words, form, twin, rng)
        toks = {L['id']: (class_toks(words[L['id']], form) if L['elig'] else None) for L in lines}
        obs, tabs = tabulate(st, toks, True)
        r = score(obs, draws(tabs, 10000, rng))
        mean = r['null_sum'] / r['n']
        p = (1 + r['hits']) / (r['n'] + 1)
        rows.append({'copy': i, 'arm': arm, 'seed': seeds[i], 'pairs': r['pairs'], 'share': r['share'], 'null_mean': mean,
                     'excess': r['share'] - mean, 'hits': r['hits'], 'p': p, 'pass': int(r['share'] - mean > 0 and p < .01)})
        print(rows[-1], flush=True)
    write_json('control_part%d.json' % part, rows)


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


if MODE == 'report':
    pass
else:
    os.makedirs(OUT, exist_ok=True)
    lines = load()
    {'twins': main_twins, 'obs': main_obs, 'null': main_null, 'control': main_control}[MODE](lines)
