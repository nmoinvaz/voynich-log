"""T1710 second pass: recount T693 under the reviewed loader's conventions (read after blind.csv was saved).

usage: python3 -I -B scripts/t1710_recount.py DL [brace=keep|delete]
Run from the worktree root. Standard library only. Writes the report tables to stdout.
"""
import json
import math
import random
import re
import sys
from collections import Counter

DL = sys.argv[1]
BRACE = 'keep'
BSEED = 663
for a in sys.argv[2:]:
    if a.startswith('bseed='):
        BSEED = int(a[6:])
    if a.startswith('brace='):
        BRACE = a[6:]

FILES = [('ZL3b', 'ZL3b-n.txt'), ('IT2a', 'IT2a-n.txt'), ('GC2a', 'GC2a-n.txt')]
HEAD = re.compile(r'<(f\d+[rv]\d?)>\s*<!(.*)>')
LOCUS = re.compile(r'<(f\d+[rv]\d?)\.(\d+),([@+*=~&/!]?)([A-Z]\w?)>\s*(.*)')
UNIT = re.compile(r'@\d{3};|.')
TOK = re.compile(r'cth|ckh|cph|cfh|ch|sh|[a-z]')
GC_TABLE = json.load(open('results/t442/t442b_tables.json'))['GC']


def clean(t):
    t = re.sub(r'\[([^:\]]*)(:[^\]]*)?\]', r'\1', t)
    t = re.sub(r'<!.*?>|<@[^>]*>', '', t)
    if BRACE == 'keep':
        return re.sub(r'\{([^}]*)\}', r'\1', t)
    return re.sub(r'\{[^}]*\}', '', t)


def tokens(t):
    pend = '<$>' in t
    t = clean(t).replace('<%>', '').replace('<$>', '')
    t = t.replace('<->', '\x01').replace('<~>', '\x01')
    t = re.sub(r'<[^>]*>', '', t)
    toks, cur = [], ''
    for ch in t + '.':
        if ch in '.,\x01':
            if cur:
                toks.append(tuple(UNIT.findall(cur)))
            cur = ''
        elif not ch.isspace():
            cur += ch
    return toks, pend


def read(fn, mapping):
    meta, loci = {}, []
    for raw in open(DL + '/ivtff/' + fn, encoding='utf-8'):
        h = HEAD.match(raw)
        if h:
            meta[h[1]] = dict(re.findall(r'\$(\w)=(\w+)', h[2]))
            continue
        m = LOCUS.match(raw.rstrip('\n'))
        if not m:
            continue
        toks, pend = tokens(m[5])
        words = []
        for tk in toks:
            w = ''.join(mapping.get(u, '?') for u in tk) if mapping else ''.join(tk)
            words.append(w if re.fullmatch('[a-z]+', w) else None)
        loci.append(dict(page=m[1], num=int(m[2]), ltype=m[4], words=tuple(words),
                         pstart=('<%>' in m[5]) or m[3] == '@', pend=pend))
    return meta, loci


def blocks_of(meta, loci, sec):
    vocab = Counter()
    blocks = []
    prev = None
    for l in loci:
        if meta[l['page']].get('L') != sec or not l['ltype'].startswith('P'):
            continue
        if prev != l['page'] or l['pstart']:
            blocks.append((l['page'], []))
        ws = l['words']
        vocab.update(w for w in ws[1:-1] if w)
        blocks[-1][1].append(ws)
        prev = None if l['pend'] else l['page']
    return blocks, vocab


def guessed(block, i, vocab):
    if i == 0:
        return False
    w, e = block[i], block[i - 1]
    if not w or not w[0]:
        return False
    if not e or not e[-1]:
        return False
    if vocab[e[-1] + w[0]] > vocab[w[0]]:
        return True
    return not vocab[w[0]]


def collect(blocks, vocab):
    main, final, c = [], [], Counter()
    for page, block in blocks:
        g = [guessed(block, i, vocab) for i in range(len(block))]
        for i, ws in enumerate(block):
            c['all'] += 1
            if g[i]:
                ws = ws[1:]
            if not ws or not ws[-1]:
                c['empty'] += 1
                continue
            ends = i + 1 == len(block)
            if not ends and g[i + 1]:
                c['split'] += 1
                continue
            if not ends and (not block[i + 1] or not block[i + 1][0]):
                c['unknown'] += 1
                continue
            sizes = tuple(len(TOK.findall(w)) for w in ws if w)
            if len(sizes) < 4:
                c['short'] += 1
                continue
            (final if ends else main).append((page, sizes))
    return main, final, c


def mean(x):
    return sum(x) / len(x)


def D(x, sd):
    k = x[-1]
    return (k - (sum(x) - k) / (len(x) - 1)) / sd


def pct(s, p):
    pos = (len(s) - 1) * p / 100
    lo = int(math.floor(pos))
    hi = min(lo + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (pos - lo)


def page_ci(pages, values):
    ids = {}
    grp = [ids.setdefault(p, len(ids)) for p in pages]
    k = len(ids)
    tot = [0.0] * k
    cnt = [0] * k
    for g_, v in zip(grp, values):
        tot[g_] += v
        cnt[g_] += 1
    rng = random.Random(BSEED)
    r = range(k)
    ms = []
    for _ in range(2000):
        ch = rng.choices(r, k=k)
        ms.append(sum(tot[i] for i in ch) / sum(cnt[i] for i in ch))
    ms.sort()
    return mean(values), pct(ms, 2.5), pct(ms, 97.5)


def pstdev(x):
    m = mean(x)
    return math.sqrt(sum((v - m) ** 2 for v in x) / len(x))


def exact(rows, sd):
    tot = math.fsum((len(w) * sum(v * v for v in w) - sum(w) ** 2) / (len(w) - 1) ** 2 for w in rows)
    brute = 0.0
    for w in rows:
        n = len(w)
        ds = [w[i] - (sum(w) - w[i]) / (n - 1) for i in range(n)]
        m0 = mean(ds)
        brute += sum((d - m0) ** 2 for d in ds) / n
    a = math.sqrt(tot) / len(rows) / sd
    b = math.sqrt(brute) / len(rows) / sd
    assert abs(a - b) < 1e-12 * a, 'exact null SD identity'
    return a


def main():
    zl_meta, _ = read('ZL3b-n.txt', None)
    headers = {p: (m.get('L'), m.get('H')) for p, m in zl_meta.items()}
    print('# T1710 recount, brace=%s\n' % BRACE if BSEED == 663 else '# T1710 recount, brace=%s, bootstrap seed %d\n' % (BRACE, BSEED))
    pooled = {}
    ready = {}
    inv = []
    for rname, fn in FILES:
        meta, loci = read(fn, GC_TABLE if rname == 'GC2a' else None)
        for sec in 'AB':
            blocks, vocab = blocks_of(meta, loci, sec)
            m, f, c = collect(blocks, vocab)
            inv.append((rname, sec, c, len(m), len(f)))
            groups = ('1',) if sec == 'A' else ('2', '3', '5')
            n = k = 0
            for h in groups:
                s = [r for r in m if headers[r[0]] == (sec, h)]
                t = [r for r in f if headers[r[0]] == (sec, h)]
                n += len(s)
                k += len(t)
                ready[(rname + '-' + sec, h)] = (s, t, pstdev([x for r in s for x in r[1]]))
            pooled[rname + '-' + sec] = (len(m), len(f), n, k)
    print('## T667 inventory')
    print('| Text | Physical | No-last | Split | Unknown | Short | Final | Main |')
    print('| --- | --- | --- | --- | --- | --- | --- | --- |')
    for rname, sec, c, nm, nf in inv:
        print('| %s-%s | %d | %d | %d | %d | %d | %d | %d |' % (
            rname, sec, c['all'], c['empty'], c['split'], c['unknown'], c['short'], nf, nm))
    print('\n## Line inventory')
    print('| Reading | Main | Final | Main-assigned | Final-assigned | Main-omitted | Final-omitted |')
    print('| --- | --- | --- | --- | --- | --- | --- |')
    for k, (nm, nf, n, kk) in pooled.items():
        print('| %s | %d | %d | %d | %d | %d | %d |' % (k, nm, nf, n, kk, nm - n, nf - kk))
    cont, para = [], []
    calib, rec = [], []
    allz = []
    worst = 0.0
    gates = {}
    for (key, h), (s, t, sd) in ready.items():
        pages = [r[0] for r in s]
        rows = [sorted(r[1]) for r in s]
        sigma = exact(rows, sd)
        rng = random.Random(663)
        z, hi_list, neg = [], [], 0
        for i in range(200):
            sh = [w[:] for w in rows]
            for w in sh:
                rng.shuffle(w)
            vals = [D(w, sd) for w in sh]
            before = mean(vals)
            z.append(before / sigma)
            if i < 20:
                neg += page_ci(pages, vals)[2] < 0
                pl = []
                for w in sh:
                    x = w[:]
                    x[-1] += -0.12 * sd
                    pl.append(D(x, sd))
                after, _, up = page_ci(pages, pl)
                assert abs(after - before + 0.12) < 1e-9, 'planted shift'
                hi_list.append(up)
        allz += z
        zm = mean(z)
        zv = sum((v - zm) ** 2 for v in z) / len(z)
        score = zm * math.sqrt(len(z))
        worst = max(worst, abs(score))
        hits = sum(u < 0 for u in hi_list)
        gates[(key, h)] = hits
        calib.append('| %s | %s | %d | %d | %d | %.5f | %.7f | %+.6f | %.6f | %+.5f |' % (
            key, h, len(set(pages)), len(s), len(t), sd, sigma, zm, zv, score))
        rec.append('| %s | %s | %d | %d | %+.6f | %+.6f | %d | %s |' % (
            key, h, 20, neg, min(hi_list), max(hi_list), hits, 'testable' if hits >= 16 else 'untestable'))
    for idx, (title, out) in enumerate((('Continuing lines', cont), ('Paragraph ends', para))):
        for (key, h), (s, t, sd) in ready.items():
            smp = (s, t)[idx]
            sg = exact([r[1] for r in smp], sd)
            avg, lo, hi = page_ci([r[0] for r in smp], [D(r[1], sd) for r in smp])
            out.append('| %s | %s | %s | %d | %d | %+.6f | %+.6f | %+.6f | %.7f | %+.4f |' % (
                key, h, 'pass' if gates[(key, h)] >= 16 else 'fail', len(set(r[0] for r in smp)), len(smp),
                avg, lo, hi, sg, avg / sg))
            if idx == 0 and key == 'ZL3b-B' and gates[(key, h)] >= 16:
                gates[('iv', h)] = (lo, hi)
    H = '| Reading | Hand | Main-gate | Pages | Lines | Mean | Low | High | Null-SD | Mean/null-SD |\n| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |'
    print('\n## Continuing lines\n' + H)
    print('\n'.join(cont))
    print('\n## Paragraph ends\n' + H)
    print('\n'.join(para))
    print('\n## Calibration on continuing lines')
    print('| Reading | Hand | Pages | Lines | Final | Word-SD | Null-SD | Mean | Variance | Mean-in-SE |')
    print('| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |')
    print('\n'.join(calib))
    zc = mean(allz)
    zv = sum((v - zc) ** 2 for v in allz) / len(allz)
    print('\n%d draws. Mean %+.6f, variance %.6f, maximum absolute text mean in SE %.5f' % (len(allz), zc, zv, worst))
    print('\n## Frozen recovery list')
    print('| Reading | Hand | Trials | Unplanted-negative | Min-upper | Max-upper | Detections | Status |')
    print('| --- | --- | --- | --- | --- | --- | --- | --- |')
    print('\n'.join(rec))
    iv = [gates[('iv', h)] for h in '235' if ('iv', h) in gates]
    below = sum(hi < 0 for lo, hi in iv)
    if len(iv) < 2:
        call = 'untestable'
    elif below == len(iv):
        call = 'shared'
    elif below == 1 and all(lo <= 0 for lo, hi in iv):
        call = "one hand's"
    else:
        call = 'mixed'
    print('\nDecision for ZL B: %s (%d testable).' % (call, len(iv)))


main()
