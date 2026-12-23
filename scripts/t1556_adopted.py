"""T1556: recount of T329 under the reviewed code's unstated conventions (read after own_first was saved).
Own code, standard library only.
usage: python3 -B -s t1556_adopted.py ZL3b-n.txt OUTDIR [option=value ...]
options: brace=keep|drop (letters inside {...}), selffix=none|derange, nperm, pseeds, pperm, seedv, pseed0
"""
import re, sys, math, random, json, os
from collections import Counter, defaultdict

OPT = dict(brace='keep', selffix='none', nperm=500, pperm=500, pseeds=40, seedv=5, pseed0=1000, tag='adopted')
for a in sys.argv[3:]:
    k, v = a.split('=')
    OPT[k] = int(v) if v.isdigit() else v

TOK = re.compile(r'cth|ckh|cph|cfh|ch|sh|[a-z]')
HDR = re.compile(r'<(f\d+[rv]\d?)>\s.*\$L=([AB])')
LOC = re.compile(r'<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)')


def rows_of(path):
    lang, out = {}, []
    for raw in open(path, encoding='utf-8'):
        h = HDR.match(raw)
        if h:
            lang[h[1]] = h[2]
            continue
        m = LOC.match(raw)
        if not m:
            continue
        t = re.sub(r'\[([^:\]]*)(:[^\]]*)?\]', r'\1', m[4]).replace('<->', '.')
        start = '<%>' in t or m[3] == '@'
        t = re.sub(r'<[^>]*>', '', t)
        if OPT['brace'] == 'keep':
            t = re.sub(r'\{([^}]*)\}', r'\1', t)
        else:
            t = re.sub(r'\{[^}]*\}', '', t)
        t = t.replace(',', '.')
        w = [tuple(TOK.findall(x)) for x in t.split('.') if re.fullmatch(r'[a-z]+', x)]
        if w:
            out.append((lang.get(m[1]), m[1], w, start))
    return out


def build(rows, lg):
    paras, cur = [], None
    for l, page, words, start in rows:
        if l != lg:
            continue
        if start or cur is None or cur['page'] != page:
            cur = dict(page=page, lines=[])
            paras.append(cur)
        cur['lines'].append(words)
    return paras


def mi(pairs):
    c = Counter(pairs)
    n = len(pairs)
    a = Counter(); b = Counter()
    for (x, y), v in c.items():
        a[x] += v; b[y] += v
    return sum(v / n * math.log2(v * n / (a[x] * b[y])) for (x, y), v in c.items()) if n else 0.0


def vocab(paras):
    return {w for p in paras for l in p['lines'] for w in l[1:]}


def strip_ok(b, voc):
    return len(b) >= 2 and b not in voc and b[1:] in voc


def stripped_pairs(paras, voc):
    out = []
    for pi, p in enumerate(paras):
        L = p['lines']
        for li in range(len(L) - 1):
            b = L[li + 1][0]
            if strip_ok(b, voc):
                out.append((L[li][-1][-1], b, (pi, li + 1 == len(L) - 1)))
    return out


def zscore(X, Y, strata, nperm, rng, derange=False):
    n = len(X)
    g = defaultdict(list)
    for k, s in enumerate(strata):
        g[s].append(k)
    obs = mi(list(zip(X, Y)))
    nul = []
    for _ in range(nperm):
        perm = list(range(n))
        for idx in g.values():
            v = idx[:]
            rng.shuffle(v)
            if derange and len(v) > 1:
                for j in range(len(v)):
                    if v[j] == idx[j]:
                        k2 = (j + 1) % len(v)
                        v[j], v[k2] = v[k2], v[j]
            for k, x in zip(idx, v):
                perm[k] = x
        nul.append(mi([(X[k], Y[perm[k]]) for k in range(n)]))
    mu = sum(nul) / nperm
    sd = math.sqrt(sum((x - mu) ** 2 for x in nul) / nperm)
    return obs, (obs - mu) / (sd or 1e-9)


def planted(paras, voc, n, glyphs, rng, scramble):
    cand = []
    for pi, p in enumerate(paras):
        for li, l in enumerate(p['lines']):
            for k in range(1, len(l) - 1):
                cand.append((pi, li, k))
    pool = defaultdict(list)
    for pi, li, k in cand:
        pool[pi].append(paras[pi]['lines'][li][k + 1])
    out = []
    for pi, li, k in rng.sample(cand, min(len(cand), 3 * n)):
        a = paras[pi]['lines'][li][k]
        b = rng.choice(pool[pi]) if scramble else paras[pi]['lines'][li][k + 1]
        b2 = (rng.choice(glyphs),) + b
        if strip_ok(b2, voc):
            out.append((a[-1], b2, (pi,)))
        if len(out) == n:
            break
    return out


def zpairs(pairs, cut, nperm, rng):
    X = [p[0] for p in pairs]
    Y = [p[1][cut] for p in pairs]
    return zscore(X, Y, [p[2] for p in pairs], nperm, rng, OPT['selffix'] == 'derange')


def main():
    rows = rows_of(sys.argv[1])
    outdir = sys.argv[2]
    os.makedirs(outdir, exist_ok=True)
    out = open(os.path.join(outdir, 'run.txt'), 'w')
    print('options', json.dumps(OPT, sort_keys=True), file=out)
    R = {}
    for lg in 'AB':
        P = build(rows, lg)
        voc = vocab(P)
        nl = sum(len(p['lines']) for p in P)
        nopen = sum(len(p['lines']) - 1 for p in P)
        br = stripped_pairs(P, voc)
        gl = Counter(b[0] for _, b, _ in br)
        glyphs = [b[0] for _, b, _ in br]
        r = {}
        r['paragraphs'] = len(P); r['lines'] = nl; r['openings'] = nopen; r['stripped'] = len(br)
        r['glyphs'] = sorted(gl.items(), key=lambda kv: (-kv[1], kv[0]))
        rng = random.Random(OPT['seedv'])
        r['mi_stripped'], r['z_stripped'] = zpairs(br, 1, OPT['nperm'], rng)
        r['mi_whole'], r['z_whole'] = zpairs(br, 0, OPT['nperm'], rng)
        # exact-ish: reference with many draws
        rng2 = random.Random(77)
        r['z_stripped_many'] = zpairs(br, 1, 10000, rng2)[1]
        r['z_whole_many'] = zpairs(br, 0, 10000, rng2)[1]
        pz, pw, nz, plen = [], [], [], []
        for s in range(OPT['pseeds']):
            rr = random.Random(OPT['pseed0'] + s)
            pos = planted(P, voc, len(br), glyphs, rr, False)
            plen.append(len(pos))
            pz.append(zpairs(pos, 1, OPT['pperm'], rr)[1])
            pw.append(zpairs(pos, 0, OPT['pperm'], rr)[1])
            for ns in range(5):
                r3 = random.Random(OPT['pseed0'] * 7 + s * 5 + ns)
                ng = planted(P, voc, len(br), glyphs, r3, True)
                nz.append(zpairs(ng, 1, OPT['pperm'], r3)[1])
        r['planted'] = pz; r['planted_whole'] = pw; r['neg'] = nz; r['planted_n'] = plen
        R[lg] = r
        mean = sum(pz) / len(pz)
        sd = math.sqrt(sum((x - mean) ** 2 for x in pz) / (len(pz) - 1))
        print(lg, 'paragraphs', r['paragraphs'], 'lines', nl, 'openings', nopen, 'stripped', len(br), file=out)
        print(lg, 'glyphs', r['glyphs'][:8], file=out)
        print(lg, 'MI stripped %.4f z %.2f (10000 draws %.2f); MI whole %.4f z %.2f (10000 draws %.2f)' % (
            r['mi_stripped'], r['z_stripped'], r['z_stripped_many'], r['mi_whole'], r['z_whole'], r['z_whole_many']), file=out)
        print(lg, 'planted n %s; stripped z mean %.2f sd %.2f min %.2f max %.2f; >=3 in %d of %d; whole z mean %.2f' % (
            sorted(set(plen)), mean, sd, min(pz), max(pz), sum(x >= 3 for x in pz), len(pz), sum(pw) / len(pw)), file=out)
        print(lg, 'negatives >=3: %d of %d; mean %.2f sd %.2f' % (
            sum(x >= 3 for x in nz), len(nz), sum(nz) / len(nz),
            math.sqrt(sum((x - sum(nz) / len(nz)) ** 2 for x in nz) / (len(nz) - 1))), file=out)
        out.flush()
    print('combined z %.2f' % ((R['A']['z_stripped'] + R['B']['z_stripped']) / math.sqrt(2)), file=out)
    json.dump(R, open(os.path.join(outdir, 'res.json'), 'w'), indent=1, sort_keys=True)
    out.close()


main()
