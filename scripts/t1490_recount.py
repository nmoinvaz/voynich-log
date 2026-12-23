"""T1490: independent recount of T304 (near vs far relative line height of exact word matches).

Standard library only. Usage:
  python3 -I -B t1490_recount.py DATA_DIR OUT_FILE [key=value ...]
DATA_DIR holds ivtff/ZL3b-n.txt. Options (defaults are the plan.md conventions):
  loader=A|B        A deletes letters inside {...}, B keeps them
  height=mid|edge   (i+0.5)/n or i/(n-1)
  topn=30
  topcount=all|nofirst   which lines count for the commonest words
  pool=token|unit   pooled over tokens, or mean of per-unit means
  seeds=1           number of bootstrap seeds (1490, 1491, ...)
  draws=2000
"""
import re
import random
import sys
from collections import defaultdict, Counter

HDR = re.compile(r'^<(f[0-9a-z]+)>\s+<!\s*(.*)>\s*$')
LOC = re.compile(r'^<(f[0-9a-z]+)\.(\d+),([^>]*)>\s*(.*)$')
TAG = re.compile(r'<[^>]*>')


def clean(text, loader, opt=None):
    opt = opt or {}
    text = text.replace('<->', '.')
    if opt.get('tilde', 'sep') == 'sep':
        text = text.replace('<~>', '.')
    text = TAG.sub('', text)
    # [a:b] -> a, innermost first
    prev = None
    while prev != text:
        prev = text
        text = re.sub(r'\[([^\[\]:]*):[^\[\]]*\]', r'\1', text)
    if loader == 'A':
        text = re.sub(r'\{[^}]*\}', '', text)
    else:
        text = text.replace('{', '').replace('}', '')
    words = []
    for w in re.split(r'[.,]', text):
        w = w.strip()
        if not w:
            continue
        if opt.get('wf', 'any') == 'az':
            if not re.fullmatch(r'[a-z]+', w):
                continue
        elif '?' in w:
            continue
        words.append(w)
    return words


def load(path, loader, opt=None):
    opt = opt or {}
    merge = opt.get('merge', 'no') == 'yes'
    pages = {}
    order = []
    cur = None
    with open(path, encoding='latin-1') as f:
        for raw in f:
            line = raw.rstrip('\n')
            m = HDR.match(line)
            if m:
                kv = dict(x.split('=', 1) for x in m.group(2).split() if '=' in x)
                cur = re.match(r'f\d+[rv]', m.group(1)).group(0) if merge else m.group(1)
                if cur in pages:
                    if pages[cur]['lang'] is None:
                        pages[cur]['lang'] = kv.get('$L')
                    continue
                pages[cur] = {'q': kv.get('$Q'), 'b': kv.get('$B'), 'lang': kv.get('$L'),
                              'hand': kv.get('$H'), 'leaf': kv.get('$F'), 'lines': []}
                order.append(cur)
                continue
            m = LOC.match(line)
            if not m:
                continue
            pid = re.match(r'f\d+[rv]', m.group(1)).group(0) if merge else m.group(1)
            if pid in pages:
                code = m.group(3)
                if len(code) >= 2 and code[1] == 'P':
                    ws = clean(m.group(4), loader, opt)
                    if opt.get('lines', 'all') == 'words' and not ws:
                        continue
                    if opt.get('start', 'marker') == 'pct':
                        first = '<%>' in m.group(4) or code[0] == '@'
                    else:
                        first = code[0] in '@*'
                    pages[pid]['lines'].append((first, ws))
    return pages, order


def heights(n, mode):
    if mode == 'edge':
        return [0.5 if n == 1 else i / (n - 1) for i in range(n)]
    return [(i + 0.5) / n for i in range(n)]


def build(pages, order, opt):
    topn = int(opt.get('topn', 30))
    hmode = opt.get('height', 'mid')
    topcount = opt.get('topcount', 'all')
    use = [p for p in order if pages[p]['lang'] in ('A', 'B') and pages[p]['lines']]
    freq = {'A': Counter(), 'B': Counter()}
    for p in use:
        for first, ws in pages[p]['lines']:
            if topcount == 'nofirst' and first:
                continue
            freq[pages[p]['lang']].update(ws)
    top = {}
    for L, c in freq.items():
        if opt.get('topties', 'text') == 'insertion':
            top[L] = set(w for w, _ in c.most_common(topn))
        else:
            ranked = sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))
            top[L] = set(w for w, _ in ranked[:topn])
    data = {}
    for p in use:
        pg = pages[p]
        n = len(pg['lines'])
        hs = heights(n, hmode)
        d = defaultdict(list)
        for (first, ws), h in zip(pg['lines'], hs):
            if first:
                continue
            for w in ws:
                if w not in top[pg['lang']]:
                    d[w].append(h)
        data[p] = d
    return use, data, top


def pair_stat(da, db):
    """sum of per-token mean |dh|, matched token count, for tokens on a matched on b"""
    s = 0.0
    c = 0
    for w, ha in da.items():
        hb = db.get(w)
        if not hb:
            continue
        for x in ha:
            s += sum(abs(x - y) for y in hb) / len(hb)
            c += 1
    return s, c


def boot(near, far, draws, seed):
    rng = random.Random(seed)
    ns = [u[0] for u in near]
    nc = [u[1] for u in near]
    fs = [u[0] for u in far]
    fc = [u[1] for u in far]
    ni = range(len(near))
    fi = range(len(far))
    out = []
    for _ in range(draws):
        a = rng.choices(ni, k=len(near))
        b = rng.choices(fi, k=len(far))
        sn = sum(map(ns.__getitem__, a))
        cn = sum(map(nc.__getitem__, a))
        sf = sum(map(fs.__getitem__, b))
        cf = sum(map(fc.__getitem__, b))
        out.append(sn / cn - sf / cf)
    out.sort()
    return out[int(0.025 * draws)], out[int(0.975 * draws) - 1], out


def group(use, data, pages, langs, opt, want_boot=True):
    draws = int(opt.get('draws', 2000))
    nseeds = int(opt.get('seeds', 1))
    pool = opt.get('pool', 'token')
    near = {}
    for a in use:
        for b in use:
            if a == b:
                continue
            pa, pb = pages[a], pages[b]
            if pa['lang'] not in langs or pa['lang'] != pb['lang']:
                continue
            if pa['q'] == pb['q'] and pa['b'] == pb['b']:
                s, c = pair_stat(data[a], data[b])
                u = (pa['q'], pa['b'], pa['lang'])
                t = near.setdefault(u, [0.0, 0])
                t[0] += s
                t[1] += c
    near_units = [tuple(v) for k, v in sorted(near.items()) if v[1] > 0]
    far_units = []
    for i, a in enumerate(use):
        for b in use[i + 1:]:
            pa, pb = pages[a], pages[b]
            if pa['lang'] not in langs or pa['lang'] != pb['lang'] or pa['q'] == pb['q']:
                continue
            s1, c1 = pair_stat(data[a], data[b])
            s2, c2 = pair_stat(data[b], data[a])
            far_units.append((s1 + s2, c1 + c2))
    if pool == 'unit':
        nm = sum(s / c for s, c in near_units) / len(near_units)
        fu = [s / c for s, c in far_units if c > 0]
        fm = sum(fu) / len(fu)
    else:
        nm = sum(u[0] for u in near_units) / sum(u[1] for u in near_units)
        fm = sum(u[0] for u in far_units) / sum(u[1] for u in far_units)
    res = {'sheets': len(near_units), 'tokens': sum(u[1] for u in near_units),
           'near': nm, 'far': fm, 'diff': nm - fm, 'far_pairs': len(far_units),
           'far_tokens': sum(u[1] for u in far_units)}
    if want_boot:
        los, his = [], []
        for k in range(nseeds):
            lo, hi, _ = boot(near_units, far_units, draws, 1490 + k)
            los.append(lo)
            his.append(hi)
        res['lo'] = los
        res['hi'] = his
    return res


def group_rev(use, data, pages, lang, opt):
    """One language, with the sampling conventions option dir=first, far=sample."""
    cap = int(opt.get('farcap', 3000))
    farseed = int(opt.get('farseed', 17))
    letters = 'abcdefuvwxyz'
    sheets = {}
    keys = [p for p in use if pages[p]['lang'] == lang]
    for p in keys:
        pg = pages[p]
        if pg['b'] is None:
            continue
        if opt.get('sheetF', 'no') == 'yes' and pg['leaf'] not in list(letters):
            continue
        sheets.setdefault((pg['q'], pg['b']), []).append(p)
    near = []
    for ks in sheets.values():
        ss = 0.0
        nn = 0
        for i, a in enumerate(ks):
            for b in ks[i + 1:]:
                x, y = pair_stat(data[a], data[b])
                ss += x
                nn += y
                if opt.get('dir', 'first') == 'both':
                    x, y = pair_stat(data[b], data[a])
                    ss += x
                    nn += y
        if nn:
            near.append((ss, nn))
    def key(p):
        m = re.match(r'f(\d+)([rv])', p)
        return (int(m.group(1)), m.group(2))
    fp = [(a, b) for a in keys for b in keys if key(a) < key(b) and pages[a]['q'] != pages[b]['q']]
    if opt.get('far', 'sample') == 'sample':
        fp = random.Random(farseed).sample(fp, min(cap, len(fp)))
    far = [u for u in (pair_stat(data[a], data[b]) for a, b in fp) if u[1]]
    return near, far


def score_rev(near, far, seed, reps):
    def m(us):
        return sum(a for a, _ in us) / sum(b for _, b in us)
    obs = m(near) - m(far)
    rnd = random.Random(seed)
    bs = []
    for _ in range(reps):
        bs.append(m(rnd.choices(near, k=len(near))) - m(rnd.choices(far, k=len(far))))
    bs.sort()
    return obs, bs[int(.025 * reps)], bs[int(.975 * reps) - 1], m(near), m(far), sum(n for _, n in near)


def run_rev(use, data, pages, opt):
    reps = int(opt.get('draws', 2000))
    seeds = int(opt.get('seeds', 1))
    base = int(opt.get('ciseed', 11))
    V = {L: group_rev(use, data, pages, L, opt) for L in 'AB'}
    groups = [('A+B', (V['A'][0] + V['B'][0], V['A'][1] + V['B'][1])), ('A', V['A']), ('B', V['B'])]
    lines = []
    for name, (near, far) in groups:
        for k in range(seeds):
            o, lo, hi, nm, fm, nt = score_rev(near, far, base + k, reps)
            if k == 0:
                lines.append('%s sheets=%d tokens=%d near=%.6f far=%.6f diff=%+.6f far_units=%d far_tokens=%d' % (
                    name, len(near), nt, nm, fm, o, len(far), sum(n for _, n in far)))
            lines.append('%s seed=%d ci=%+.6f..%+.6f' % (name, base + k, lo, hi))
    return lines


def fmt(name, r):
    lines = ['%s sheets=%d tokens=%d near=%.6f far=%.6f diff=%+.6f far_pairs=%d far_tokens=%d' % (
        name, r['sheets'], r['tokens'], r['near'], r['far'], r['diff'], r['far_pairs'], r['far_tokens'])]
    if 'lo' in r:
        for k, (lo, hi) in enumerate(zip(r['lo'], r['hi'])):
            lines.append('%s seed=%d ci=%+.6f..%+.6f' % (name, 1490 + k, lo, hi))
    return lines


def main():
    data_dir, out = sys.argv[1], sys.argv[2]
    opt = dict(a.split('=', 1) for a in sys.argv[3:])
    pages, order = load(data_dir.rstrip('/') + '/ivtff/ZL3b-n.txt', opt.get('loader', 'B'), opt)
    use, data, top = build(pages, order, opt)
    lines = ['options ' + ' '.join('%s=%s' % kv for kv in sorted(opt.items())),
             'pages A=%d B=%d' % (sum(pages[p]['lang'] == 'A' for p in use),
                                  sum(pages[p]['lang'] == 'B' for p in use))]
    for L in 'AB':
        lines.append('top30 %s: %s' % (L, ' '.join(sorted(top[L]))))
    if opt.get('mode', 'all') == 'rev':
        lines += run_rev(use, data, pages, opt)
    else:
        for name, langs in (('A+B', ('A', 'B')), ('A', ('A',)), ('B', ('B',))):
            lines += fmt(name, group(use, data, pages, langs, opt))
    text = '\n'.join(lines) + '\n'
    with open(out, 'w') as f:
        f.write(text)
    print(text, end='')


if __name__ == '__main__':
    main()
